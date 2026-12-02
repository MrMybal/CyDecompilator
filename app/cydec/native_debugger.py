"""Job-owned native debugging and address mapping for analyzed Windows PE images."""
import copy
import json
import os
import platform
import re
import struct
import sys
import threading
import time
import uuid
from pathlib import Path

from cydec.mcp import CyToolError

from . import process
from .paths import write_json
from .project import sha256_file


ENGINES = ('ghidra', 'cdec', 'native')
TERMINAL = ('terminated', 'failed', 'cancelled')
WORKER = Path(__file__).with_name('native_debug_worker.py')
ADDRESS = re.compile(r'(?:0x)?[0-9a-f]{1,16}\Z', re.IGNORECASE)
_sessions = {}
_lock = threading.Lock()


def supported():
    return os.name == 'nt' and platform.machine().lower() in ('amd64', 'x86_64') and sys.maxsize > 2**32


def eligible(detect):
    return (supported() and detect.get('format') == 'pe' and detect.get('arch') == 'x86_64'
            and detect.get('details', {}).get('kind') == 'exe')


def parse_address(value):
    if not isinstance(value, str) or not ADDRESS.fullmatch(value):
        raise CyToolError('InvalidParameters', 'Enter a hexadecimal address.')
    return int(value, 16)


def interpretation(data):
    raw = bytes.fromhex(data)
    if len(raw) not in (1, 2, 4, 8):
        return {}
    types = {'unsigned': str(int.from_bytes(raw, 'little')),
             'signed': str(int.from_bytes(raw, 'little', signed=True))}
    if len(raw) in (4, 8):
        types['float'] = repr(struct.unpack('<f' if len(raw) == 4 else '<d', raw)[0])
    return types


def _key(project):
    return project.dir.resolve()


def _session(project, session_id, owner):
    with _lock:
        session = _sessions.get(_key(project))
    if session is None or session.id != session_id or session.owner != owner:
        raise CyToolError('Conflict', 'The native debugger session changed. Refresh the session.')
    return session


class Session:
    def __init__(self, project, program, engine, analysis, image_size, entry, executable_ranges, context, owner):
        self.id = uuid.uuid4().hex
        self.owner = owner
        self.project, self.program, self.engine, self.analysis = project, program, engine, analysis
        self.image_size, self.entry, self.executable_ranges = image_size, entry, executable_ranges
        self.static_base = int((analysis.get('program') or analysis).get('imageBase', '0'), 16)
        self.functions = {int(row['address'], 16): row for row in analysis['functions'] if row.get('address')}
        self.directory = Path(context.workdir) / ('native-debug-' + self.id)
        self.log = self.directory / 'events.jsonl'
        self.offset = self.sequence = self.revision = 0
        self.state, self.reply = {'status': 'starting', 'stopId': 0}, {}
        self.history, self.output = [], ''
        self.condition = threading.Condition()
        self.commands = threading.Lock()
        self.closed = False

    def locate_address(self, address, state):
        value = int(address, 16)
        main = state.get('mainModule')
        modules = state.get('modules', [])
        for module in modules:
            base = int(module['base'], 16)
            if base <= value < base + module['size']:
                rva = value - base
                location = {'module': Path(module['image']).name, 'rva': hex(rva)}
                if main and module['base'] == main['base']:
                    location['staticAddress'] = hex(self.static_base + rva)
                    function = self.functions.get(self.static_base + rva)
                    if function:
                        location.update(functionId=function['id'], functionName=function['name'])
                return location
        return {}

    def snapshot(self):
        with self.condition:
            return copy.deepcopy({**self.state, 'projectId': self.project.id, 'sessionId': self.id,
                                  'revision': self.revision, 'engine': self.engine, 'program': str(self.program),
                                  'history': self.history, 'output': self.output, 'eventLog': str(self.log)})

    def update(self, _process=None):
        try:
            with self.log.open('rb') as stream:
                stream.seek(self.offset)
                chunk = stream.read(1024 * 1024)
        except FileNotFoundError:
            return
        end = chunk.rfind(b'\n') + 1
        if end == 0:
            if len(chunk) == 1024 * 1024:
                raise CyToolError('EngineFailed', 'The native debugger sent an oversized event.')
            return
        self.offset += end
        with self.condition:
            for line in chunk[:end].splitlines():
                event = json.loads(line)
                kind = event.pop('event')
                if kind == 'reply':
                    self.reply = event
                if kind == 'failed':
                    self.state = {'status': 'failed', 'stopId': self.state['stopId'], 'error': event['error']}
                if kind == 'state':
                    self.accept(event)
                self.revision += 1
            self.condition.notify_all()

    def accept(self, state):
        if state['status'] == 'paused':
            for frame in state.get('frames', []):
                frame.update(self.locate_address(frame['pc'], state))
            hit = state.get('watchHit')
            if hit:
                hit.update(self.locate_address(hit['address'], state))
                hit['beforeValues'] = interpretation(hit['before']) if hit['before'] is not None else {}
                hit['afterValues'] = interpretation(hit['after']) if hit['after'] is not None else {}
            if state['stopId'] != self.state['stopId']:
                self.history.append({'stopId': state['stopId'], 'reason': state['reason'], 'pc': state['pc'],
                                     'threadId': state['threadId'], 'watchHit': hit,
                                     **self.locate_address(state['pc'], state)})
                self.history = self.history[-200:]
        self.state = state

    def console(self, _stream, text):
        with self.condition:
            self.output = (self.output + text)[-100000:]
            self.revision += 1

    def finish(self, status=None, error=''):
        with self.condition:
            if status:
                self.state = {'status': status, 'stopId': self.state['stopId'], 'error': error}
                self.revision += 1
            self.closed = True
            self.condition.notify_all()

    def paused(self, stop_id):
        with self.condition:
            if self.closed or self.state['status'] != 'paused' or self.state['stopId'] != stop_id:
                raise CyToolError('Conflict', 'The native debugger pause changed. Refresh the session.')
            return copy.deepcopy(self.state)

    def code_rva(self, function):
        if function:
            entry = self.project.find_function(self.engine, function)
            rva = int(entry['address'], 16) - self.static_base
        else:
            rva = self.entry
        if not any(start <= rva < end for start, end in self.executable_ranges):
            raise CyToolError('InvalidParameters', 'Choose a function in an executable section of the analyzed PE.')
        return rva

    def request(self, action, stop_id, parameters, context):
        while not self.commands.acquire(timeout=.1):
            context.check()
        try:
            deadline = time.monotonic() + 15
            with self.condition:
                context.check()
                if self.closed or self.state['status'] in TERMINAL:
                    if action == 'stop':
                        return {}
                    raise CyToolError('Conflict', 'The native debugger session has ended.')
                if action not in ('pause', 'stop'):
                    self.paused(stop_id)
                self.directory.mkdir(parents=True, exist_ok=True)
                sequence = self.sequence + 1
                write_json(self.directory / ('request-%d.json' % sequence),
                           {'action': action, 'stopId': stop_id, **parameters})
                self.sequence = sequence
                while self.reply.get('sequence') != sequence:
                    context.check()
                    if self.closed:
                        if action == 'stop':
                            return {}
                        raise CyToolError('Conflict', 'The native debugger session has ended.')
                    if time.monotonic() >= deadline:
                        raise CyToolError('Timeout', 'The native debugger did not answer the command.', recoverable=True)
                    self.condition.wait(.1)
                if self.reply.get('error'):
                    raise CyToolError('EngineFailed', self.reply['error'])
                return dict(self.reply['result'])
        finally:
            self.commands.release()


def status(project, owner=None):
    with _lock:
        session = _sessions.get(_key(project))
    if session and session.owner == owner:
        return session.snapshot()
    return {'projectId': project.id, 'sessionId': '', 'status': 'idle'}


def launch(project, context, engine='', function='', executable='', arguments=(), timeout=1800, owner=None):
    if not eligible(project.meta()['detect']):
        raise CyToolError('Unsupported', 'Native debugging requires an analyzed Windows x64 executable.')
    engine = project.resolve_engine(engine)
    if engine not in ENGINES:
        raise CyToolError('Unsupported', 'Choose a native analysis engine for this executable.')
    if type(timeout) is not int or not 30 <= timeout <= 86400:
        raise CyToolError('InvalidParameters', 'Debugger timeout must be 30–86400 seconds.')
    if (not isinstance(arguments, (list, tuple)) or len(arguments) > 100 or
            any(not isinstance(arg, str) or '\0' in arg or len(arg) > 8192 for arg in arguments)
            or sum(map(len, arguments)) > 24000):
        raise CyToolError('InvalidParameters', 'Debugger arguments must be a bounded string array.')
    path = Path(executable or project.meta().get('sourcePath', ''))
    if not path.is_absolute() or path.suffix.lower() != '.exe' or not path.is_file():
        raise CyToolError('InvalidParameters', 'Choose the absolute path of the analyzed executable.')
    path = path.resolve()
    from . import detect
    import pefile
    import win32file
    import pywintypes
    key = _key(project)
    # Hold a read lock on the image used for launch so the hash cannot change before binding.
    try:
        handle = win32file.CreateFile(str(path), 0x80000000, 1, None, 3, 0x80, None)
    except (OSError, pywintypes.error) as exc:
        raise CyToolError('Conflict', 'Cannot open the selected executable for debugging.') from exc
    try:
        expected = project.meta()['sha256']
        if sha256_file(path, context.cancellation) != expected:
            raise CyToolError('Conflict', 'The selected executable differs from the analyzed binary.')
        if path != project.binary.resolve() and sha256_file(project.binary, context.cancellation) != expected:
            raise CyToolError('IntegrityFailure', 'The project binary changed after analysis.')
        if not eligible(detect.detect(path)):
            raise CyToolError('Unsupported', 'Native debugging requires an analyzed Windows x64 executable.')
        with pefile.PE(str(path), fast_load=True) as pe:
            header = pe.OPTIONAL_HEADER
            ranges = [(section.VirtualAddress, min(header.SizeOfImage, section.VirtualAddress +
                        max(section.Misc_VirtualSize, section.SizeOfRawData))) for section in pe.sections
                      if section.Characteristics & 0x20000000]
            session = Session(project, path, engine, project.analysis(engine), header.SizeOfImage,
                              header.AddressOfEntryPoint, ranges, context, owner)
        entry = session.code_rva(function)
        with _lock:
            previous = _sessions.get(key)
            if previous and not previous.closed:
                raise CyToolError('Busy', 'A native debugger session is already active for this project.')
            _sessions[key] = session
        try:
            context.check()
            config = write_json(session.directory / 'launch.json', {'program': str(path), 'arguments': list(arguments),
                                'imageSize': session.image_size, 'entryRva': entry})
            context.progress(5, 'Starting native debugger')
            code, out, err = process.run([sys.executable, '-I', WORKER, config], context=context, cwd=path.parent,
                timeout=timeout, log_name='native-debugger', own_children=True, preserve_output=True,
                output_limit=4 * 1024 * 1024, on_output=session.console, on_tick=session.update,
                env={'_NT_SYMBOL_PATH': None, '_NT_ALT_SYMBOL_PATH': None})
            session.update()
            if code or session.state['status'] != 'terminated':
                message = session.state.get('error') or process.tail(err or out, 8)
                raise CyToolError('EngineFailed', 'Native debugger failed. ' + message)
            return session.snapshot()
        except BaseException as exc:
            cancelled = context.cancellation and context.cancellation.event.is_set()
            session.finish('cancelled' if cancelled else 'failed', str(exc))
            raise
        finally:
            session.finish()
    finally:
        handle.Close()


def control(project, session_id, action, context, stop_id=0, function='', address='', size=4,
            access='write', breakpoint_id=-1, relative=False, owner=None):
    session = _session(project, session_id, owner)
    parameters = {}
    if action in ('watchMemory', 'readMemory'):
        value = parse_address(address)
        if type(size) is not int or not 1 <= size <= 256 or value + size > 1 << 64:
            raise CyToolError('InvalidParameters', 'Read between 1 and 256 bytes.')
        if relative:
            main = session.paused(stop_id).get('mainModule')
            if not main or value + size > main['size']:
                raise CyToolError('InvalidParameters', 'Choose an address inside the main module for an RVA.')
            value += int(main['base'], 16)
        if action == 'watchMemory' and (size not in (1, 2, 4, 8) or value % size or access not in ('write', 'access')):
            raise CyToolError('InvalidParameters', 'Choose an aligned 1, 2, 4 or 8 byte memory watch.')
        parameters = {'address': value, 'size': size, 'access': access}
    elif action == 'breakpoint':
        parameters['rva'] = session.code_rva(function)
    elif action == 'removeBreakpoint':
        parameters['breakpointId'] = breakpoint_id
    elif action not in ('continue', 'stepIn', 'next', 'pause', 'stop'):
        raise CyToolError('InvalidParameters', 'Unknown native debugger command.')
    reply = session.request(action, stop_id, parameters, context)
    if 'memory' in reply:
        reply['memory']['values'] = interpretation(reply['memory']['bytes'])
    return {**session.snapshot(), **reply}


def location(project, session_id, stop_id, frame, context, owner=None):
    from .native_debug_location import resolve
    session = _session(project, session_id, owner)
    snapshot = session.paused(stop_id)
    frames = snapshot.get('frames', [])
    if type(frame) is not int or not 0 <= frame < len(frames):
        raise CyToolError('InvalidParameters', 'Choose a frame from the current native debugger pause.')
    record = frames[frame]
    watch = snapshot.get('watchHit') if frame == 0 else None
    detail = resolve(session, record, watch, context) if record.get('staticAddress') else {}
    session.paused(stop_id)
    return {'projectId': project.id, 'sessionId': session_id, 'stopId': stop_id, 'frame': frame,
            'location': record, **detail}
