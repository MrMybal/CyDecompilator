"""Job-owned DbgEng worker for an explicitly launched Windows x64 executable.

DbgEng's event loop stays on the worker main thread. The request thread only
interrupts an active wait. The event file stays separate from debuggee stdout.
"""
import ctypes as C
import json
import queue
import subprocess
import sys
import threading
import traceback
import uuid
from pathlib import Path


U32, U64, PTR = C.c_uint32, C.c_uint64, C.c_void_p
OUT = C.byref
ANY_ID = 0xffffffff
INFINITE = 0xffffffff
ENGINE_STATUS = {'continue': 1, 'next': 4, 'stepIn': 5}
REGISTERS = ('rip', 'rsp', 'rbp', 'rax', 'rbx', 'rcx', 'rdx', 'rsi', 'rdi',
             'r8', 'r9', 'r10', 'r11', 'r12', 'r13', 'r14', 'r15', 'efl')


class StackFrame(C.Structure):
    _fields_ = [('pc', U64), ('return_pc', U64), ('frame', U64), ('stack', U64),
                ('function_table_entry', U64), ('parameters', U64 * 4),
                ('reserved', U64 * 6), ('virtual', U32), ('number', U32)]


class Module(C.Structure):
    _fields_ = [('base', U64), ('size', U32), ('timestamp', U32), ('checksum', U32),
                ('flags', U32), ('symbol_type', U32), ('name_sizes', U32 * 5), ('reserved', U64 * 2)]


class RegisterValue(C.Structure):
    _fields_ = [('value', U64), ('reserved', U64 * 2), ('tail', U32), ('kind', U32)]


class DebugError(RuntimeError):
    pass


def check(hr, action):
    if hr != 0:
        raise DebugError('%s (0x%08x)' % (action, hr & 0xffffffff))


class Interface:
    """The slots below are from the named, versioned interfaces in dbgeng.h."""
    def __init__(self, pointer):
        self.pointer = pointer
        self.vtable = C.cast(pointer, C.POINTER(C.POINTER(PTR))).contents

    def method(self, slot, *args, result=C.c_int32):
        call = C.WINFUNCTYPE(result, PTR, *args)(self.vtable[slot])
        return lambda *values: call(self.pointer, *values)

    def query(self, iid):
        result = PTR()
        guid = (C.c_ubyte * 16).from_buffer_copy(uuid.UUID(iid).bytes_le)
        check(self.method(0, PTR, PTR)(guid, OUT(result)), 'Query DbgEng interface')
        return Interface(result)

    def release(self):
        self.method(2, result=U32)()


class Engine:
    def __init__(self):
        self.client = None
        self.interfaces = []
        self.process = None
        self.launched = False
        self.library = C.WinDLL('dbgeng.dll', winmode=0x800)
        self.kernel = C.WinDLL('kernel32.dll', winmode=0x800)
        self.kernel.OpenProcess.argtypes = [U32, C.c_int, U32]
        self.kernel.OpenProcess.restype = PTR
        self.kernel.WaitForSingleObject.argtypes = [PTR, U32]
        self.kernel.WaitForSingleObject.restype = U32
        self.kernel.GetExitCodeProcess.argtypes = [PTR, PTR]
        self.kernel.CloseHandle.argtypes = [PTR]

    def __enter__(self):
        create = self.library.DebugCreate
        create.argtypes, create.restype = [PTR, PTR], C.c_int32
        client = PTR()
        iid = (C.c_ubyte * 16).from_buffer_copy(uuid.UUID('ca83c3de-5089-4cf8-93c8-d892387f2a5e').bytes_le)
        check(create(iid, OUT(client)), 'Initialize DbgEng')
        self.client = Interface(client)  # IDebugClient4
        try:
            control = self.query('5182e668-105e-416e-ad92-24ef800424ba')  # IDebugControl
            registers = self.query('ce289126-9e84-45a7-937e-67bb18691493')  # IDebugRegisters
            symbols = self.query('f02fbecc-50ac-4f36-9ad9-c975e8f32ff8')  # IDebugSymbols3
            data = self.query('88f7dfab-3ea7-4c3a-aefb-c4e8106173aa')  # IDebugDataSpaces
            system = self.query('6b86fe2c-2c4f-4f0c-9da2-174311acc327')  # IDebugSystemObjects
            self.create_process = self.client.method(58, U64, PTR, U32)
            self.end_session = self.client.method(26, U32)
            self.interrupt = control.method(4, U32)
            self.disassemble = control.method(26, U64, U32, PTR, U32, PTR, PTR)
            self.stack_trace = control.method(31, U64, U64, U64, PTR, U32, PTR)
            self.execution = control.method(50, U32)
            self.options = control.method(54, U32)
            self.add_bp = control.method(72, U32, U32, PTR)
            self.remove_bp = control.method(73, PTR)
            self.wait = control.method(93, U32, U32)
            self.last_event = control.method(94, PTR, PTR, PTR, PTR, U32, PTR, PTR, U32, PTR)
            self.register_index = registers.method(5, C.c_char_p, PTR)
            self.register_value = registers.method(6, U32, PTR)
            self.instruction_offset = registers.method(11, PTR)
            self.module_count = symbols.method(12, PTR, PTR)
            self.module_parameters = symbols.method(17, U32, PTR, U32, PTR)
            self.symbol_path = symbols.method(77, C.c_wchar_p)
            self.module_name = symbols.method(89, U32, U32, U64, PTR, U32, PTR)
            self.read_virtual = data.method(3, U64, PTR, U32, PTR)
            self.current_thread = system.method(17, PTR)
            self.process_id = system.method(27, PTR)
        except BaseException:
            self.__exit__()
            raise
        return self

    def query(self, iid):
        interface = self.client.query(iid)
        self.interfaces.append(interface)
        return interface

    def __exit__(self, *_error):
        if self.launched:
            self.end_session(0 if self.exit_code() is not None else 1)
        if self.process:
            self.kernel.CloseHandle(self.process)
        for interface in reversed(self.interfaces):
            interface.release()
        self.client.release()

    def launch(self, program, arguments, symbols):
        check(self.symbol_path(str(symbols)), 'Set local symbol path')
        check(self.options(0x20), 'Enable initial loader break')
        command = C.create_unicode_buffer(subprocess.list2cmdline([program, *arguments]))
        check(self.create_process(0, command, 0x2), 'Launch debuggee')  # DEBUG_ONLY_THIS_PROCESS
        self.launched = True

    def own_process(self):
        pid = U32()
        check(self.process_id(OUT(pid)), 'Get debuggee process')
        self.process = self.kernel.OpenProcess(0x101000, False, pid.value)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
        if not self.process:
            raise DebugError('Cannot observe the started debuggee process.')
        return pid.value

    def exit_code(self, wait_ms=0):
        if self.process and self.kernel.WaitForSingleObject(self.process, wait_ms) == 0:
            code = U32()
            if self.kernel.GetExitCodeProcess(self.process, OUT(code)):
                return code.value
        return None

    def modules(self):
        loaded, unloaded = U32(), U32()
        check(self.module_count(OUT(loaded), OUT(unloaded)), 'List loaded modules')
        parameters = (Module * min(loaded.value, 512))()
        if not parameters:
            return []
        check(self.module_parameters(len(parameters), None, 0, parameters), 'Read module ranges')
        rows = []
        for index, info in enumerate(parameters):
            name, used = C.create_unicode_buffer(2048), U32()
            self.module_name(0, index, info.base, name, len(name), OUT(used))
            rows.append({'base': hex(info.base), 'size': info.size, 'image': name.value})
        return rows

    def stack(self):
        frames, count = (StackFrame * 48)(), U32()
        hr = self.stack_trace(0, 0, 0, frames, len(frames), OUT(count))
        if hr < 0:
            return []
        return [{'pc': hex(frame.pc), 'stack': hex(frame.stack)} for frame in frames[:count.value]]

    def registers(self):
        result = {}
        for name in REGISTERS:
            index, value = U32(), RegisterValue()
            if self.register_index(name.encode('ascii'), OUT(index)) == 0 and self.register_value(index, OUT(value)) == 0:
                # Mask the integer portion of DEBUG_VALUE for 32-bit EFLAGS.
                result[name] = hex(value.value if name != 'efl' else value.value & 0xffffffff)
        return result

    def instruction(self, pc):
        text, size, end = C.create_string_buffer(1024), U32(), U64()
        self.disassemble(pc, 0, text, len(text), OUT(size), OUT(end))
        return text.value.decode('ascii', 'replace').strip()

    def event(self):
        kind, process, thread, used, text_size = (U32() for _ in range(5))
        extra, text = C.create_string_buffer(256), C.create_string_buffer(1024)
        hr = self.last_event(OUT(kind), OUT(process), OUT(thread), extra, len(extra), OUT(used),
                             text, len(text), OUT(text_size))
        bp = int.from_bytes(extra.raw[:4], 'little') if hr >= 0 and kind.value == 1 and used.value >= 4 else None
        return bp, text.value.decode('utf-8', 'replace').strip()

    def memory(self, address, size):
        buf, count = C.create_string_buffer(size), U32()
        hr = self.read_virtual(address, buf, size, OUT(count))
        if hr < 0 or count.value != size:
            raise DebugError('Cannot read the complete memory range at this stop.')
        return buf.raw.hex()

    def breakpoint(self, address, size=0, access='write'):
        pointer, number = PTR(), U32()
        check(self.add_bp(int(bool(size)), ANY_ID, OUT(pointer)), 'Create breakpoint')
        bp = Interface(pointer)
        try:
            check(bp.method(11, U64)(address), 'Set breakpoint address')
            if size:
                check(bp.method(13, U32, U32)(size, 2 if access == 'write' else 3), 'Set memory watch')
            check(bp.method(3, PTR)(OUT(number)), 'Get breakpoint ID')
            check(bp.method(7, U32)(4), 'Enable breakpoint')
            return number.value, bp
        except BaseException:
            self.remove_bp(pointer)
            raise


class Session:
    def __init__(self, engine, directory, events, config):
        self.engine, self.directory, self.events, self.config = engine, directory, events, config
        self.status, self.stop_id = 'starting', 0
        self.main, self.pid, self.points = None, 0, {}
        self.stop_requested = False
        self.resume_kind = 'entry'
        self.pause_data = {}
        self.requests = queue.Queue()
        self.reader_stop = threading.Event()
        self.event_lock = threading.Lock()

    def emit(self, event, **data):
        with self.event_lock:
            self.events.write(json.dumps({'event': event, **data}, ensure_ascii=True) + '\n')
            self.events.flush()

    def snapshot(self, **data):
        self.emit('state', status=self.status, stopId=self.stop_id, processId=self.pid,
                  mainModule=self.main, breakpoints=[info for _, info in self.points.values()], **data)

    def set_point(self, address, size=0, access='write'):
        for number, (_, info) in self.points.items():
            if (info['address'], info.get('size', 0), info.get('access', 'write')) == (hex(address), size, access):
                return number
        if size and sum('size' in info for _, info in self.points.values()) >= 4:
            raise DebugError('Remove a memory watch before adding another one.')
        if len(self.points) >= 128:
            raise DebugError('Remove a breakpoint before adding another one.')
        initial = self.engine.memory(address, size) if size else None
        number, pointer = self.engine.breakpoint(address, size, access)
        info = {'id': number, 'kind': 'memory' if size else 'code', 'address': hex(address)}
        if size:
            info.update(size=size, access=access, before=initial)
        self.points[number] = pointer, info
        return number

    def resume(self, action):
        for _, info in self.points.values():
            if 'size' in info:
                try:
                    info['before'] = self.engine.memory(int(info['address'], 16), info['size'])
                except DebugError:
                    info['before'] = None
        check(self.engine.execution(ENGINE_STATUS[action]), action)
        self.resume_kind, self.status = action, 'running'
        self.pause_data = {}
        self.snapshot()

    def on_stop(self):
        modules = self.engine.modules()
        if self.main is None:
            self.pid = self.engine.own_process()
            if not modules or modules[0]['size'] != self.config['imageSize']:
                raise DebugError('The loaded executable does not match the analyzed PE image.')
            main = modules[0]
            if Path(main['image']).name.casefold() != Path(self.config['program']).name.casefold():
                raise DebugError('The loaded main module is not the selected executable.')
            self.main = main
            self.set_point(int(main['base'], 16) + self.config['entryRva'])
            self.resume('continue')
            return
        pc, tid = U64(), U32()
        check(self.engine.instruction_offset(OUT(pc)), 'Read paused instruction address')
        check(self.engine.current_thread(OUT(tid)), 'Read paused thread ID')
        number, description = self.engine.event()
        info = self.points.get(number, (None, {}))[1]
        hit = None
        if 'size' in info:
            try:
                after = self.engine.memory(int(info['address'], 16), info['size'])
            except DebugError:
                after = None
            hit = {**info, 'after': after}
        reason = 'memory' if hit else 'breakpoint' if info else self.resume_kind
        if reason == 'continue':
            reason = 'exception'
        self.status = 'paused'
        self.stop_id += 1
        self.pause_data = {'pc': hex(pc.value), 'threadId': tid.value, 'reason': reason,
                           'description': description, 'instruction': self.engine.instruction(pc.value),
                           'frames': self.engine.stack() or [{'pc': hex(pc.value)}], 'registers': self.engine.registers(),
                           'modules': modules}
        if hit:
            self.pause_data['watchHit'] = hit
        self.snapshot(**self.pause_data)

    def command(self, request):
        action = request['action']
        if action == 'stop':
            self.stop_requested = True
            return {}
        if action == 'pause':
            return {}
        if self.status != 'paused' or request['stopId'] != self.stop_id:
            raise DebugError('The native debugger pause changed. Refresh the session.')
        if action in ENGINE_STATUS:
            self.resume(action)
            return {}
        if action == 'readMemory':
            return {'memory': {'address': hex(request['address']), 'size': request['size'],
                               'bytes': self.engine.memory(request['address'], request['size'])}}
        if action == 'watchMemory':
            result = {'breakpointId': self.set_point(request['address'], request['size'], request['access'])}
        elif action == 'breakpoint':
            result = {'breakpointId': self.set_point(int(self.main['base'], 16) + request['rva'])}
        elif action == 'removeBreakpoint':
            number = request['breakpointId']
            if number not in self.points:
                raise DebugError('Choose a breakpoint in the current session.')
            check(self.engine.remove_bp(self.points[number][0].pointer), 'Remove breakpoint')
            del self.points[number]
            result = {}
        else:
            raise DebugError('Unknown native debugger command.')
        self.snapshot(**self.pause_data)
        return result

    def read_requests(self):
        sequence = 1
        while not self.reader_stop.is_set():
            path = self.directory / ('request-%d.json' % sequence)
            try:
                request = json.loads(path.read_text(encoding='utf-8'))
            except FileNotFoundError:
                self.reader_stop.wait(.025)
                continue
            try:
                if request['action'] in ('pause', 'stop') and self.status == 'running':
                    if request['action'] == 'pause':
                        self.resume_kind = 'pause'
                    # SetInterrupt is callable from any thread while the owner waits.
                    check(self.engine.interrupt(0), 'Interrupt debuggee')
                self.requests.put((sequence, request))
            except (DebugError, OSError) as exc:
                self.emit('reply', sequence=sequence, error=str(exc))
            finally:
                path.unlink(missing_ok=True)
            sequence += 1

    def handle_request(self, wait):
        try:
            sequence, command = self.requests.get(timeout=wait)
        except queue.Empty:
            return
        try:
            self.emit('reply', sequence=sequence, result=self.command(command))
        except DebugError as exc:
            self.emit('reply', sequence=sequence, error=str(exc))

    def run(self):
        self.engine.launch(self.config['program'], self.config['arguments'], self.directory)
        reader = threading.Thread(target=self.read_requests, name='DbgEng requests', daemon=True)
        reader.start()
        try:
            self.wait_for_debuggee()
        finally:
            self.reader_stop.set()
            reader.join()

    def wait_for_debuggee(self):
        while not self.stop_requested:
            self.handle_request(wait=.1 if self.status == 'paused' else 0)
            if self.stop_requested:
                break
            exited = self.engine.exit_code()
            if exited is not None:
                self.status = 'terminated'
                self.snapshot(exitCode=exited)
                return
            if self.status == 'paused':
                continue
            hr = self.engine.wait(0, INFINITE)
            if hr == 0:
                self.on_stop()
            else:
                # DbgEng can return E_UNEXPECTED for the last process exit.
                exited = self.engine.exit_code(1000 if hr & 0xffffffff == 0x8000ffff else 0)
                if exited is None:
                    check(hr, 'Wait for native debug event')
                self.status = 'terminated'
                self.snapshot(exitCode=exited)
                return
        self.status = 'terminated'
        self.snapshot(reason='stopped')


def main(path):
    path = Path(path)
    with (path.parent / 'events.jsonl').open('w', encoding='utf-8', newline='\n') as events:
        try:
            with Engine() as engine:
                Session(engine, path.parent, events, json.loads(path.read_text(encoding='utf-8'))).run()
        except (DebugError, OSError, ValueError) as exc:
            traceback.print_exc()
            events.write(json.dumps({'event': 'failed', 'error': str(exc)}) + '\n')
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
