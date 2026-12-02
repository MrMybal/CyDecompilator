"""Native debugger controls and analysis links on the Investigation page."""
import time
from pathlib import Path

import cyui
from cydec.native_debugger import ENGINES, eligible
from cydec.workspace import parse_arguments
from ui_common import imgui, label, tr
from ui_views import LogView, SourceView


STATUS = {'idle': 'Ready', 'starting': 'Starting...', 'running': 'Running', 'paused': 'Paused',
          'terminated': 'Terminated', 'failed': 'Failed', 'cancelled': 'Cancelled'}
REASONS = {'breakpoint': 'Breakpoint', 'memory': 'Memory watch', 'stepIn': 'Step into',
           'next': 'Step over', 'pause': 'Pause', 'exception': 'Exception'}


class NativeDebugUI:
    def __init__(self, app):
        self.app = app
        self.sessions = {}

    def available(self):
        return bool(self.app.project and eligible(self.app.project['format']))

    def state(self, pid):
        if pid not in self.sessions:
            self.sessions[pid] = {'snapshot': {'status': 'idle', 'sessionId': ''}, 'poll': 0,
                                  'previous': '', 'error': '', 'target': self.app.project.get('sourcePath', ''),
                                  'args': '', 'address': '', 'relative': False, 'size': 4,
                                  'location': {}, 'memory': {}, 'frame': -1,
                                  'code': SourceView('c'), 'console': LogView()}
        return self.sessions[pid]

    def accept(self, pid, state, result):
        current = state['snapshot']
        if self.app.jobs.busy('native-debug-launch-' + pid) and result['sessionId'] in ('', state['previous']):
            return
        if current['sessionId'] == result['sessionId'] and result.get('revision', 0) < current.get('revision', 0):
            return
        if (result['sessionId'], result.get('stopId')) != (current['sessionId'], current.get('stopId')) or result['status'] != 'paused':
            state.update(location={}, memory={}, frame=-1)
        state['snapshot'] = result
        state['console'].set_text(result.get('output', ''))
        if result.get('memory') and result['status'] == 'paused':
            state['memory'] = result['memory']

    def poll(self, pid, state):
        now = time.monotonic()
        tag = 'native-debug-status-' + pid
        if state['poll'] <= now and not self.app.jobs.busy(tag):
            active = (self.app.jobs.busy('native-debug-launch-' + pid)
                      or state['snapshot']['status'] in ('starting', 'running', 'paused'))
            state['poll'] = now + (.35 if active else 2)
            self.app.jobs.submit('native_debug_status', {'projectId': pid}, tag=tag, timeout=30,
                                 done=lambda out: self.accept(pid, state, out),
                                 failed=lambda error: state.update(error=error))

    def start(self, pid, state, selected):
        try:
            arguments = parse_arguments(state['args'])
        except ValueError as exc:
            state['error'] = str(exc)
            return
        state.update(previous=state['snapshot']['sessionId'], error='', poll=0, frame=-1,
                     snapshot={'status': 'starting', 'sessionId': ''}, location={}, memory={})
        state['console'].set_text('')

        def failed(error):
            state.update(error=error, snapshot={**state['snapshot'], 'status': 'failed'})

        self.app.jobs.submit('native_debug_start', {'projectId': pid, 'engine': self.app.engine,
            'function': selected['id'] if selected else '', 'executable': state['target'].strip().strip('"'),
            'arguments': arguments}, tag='native-debug-launch-' + pid,
            done=lambda result: self.accept(pid, state, result), failed=failed, timeout=None)

    def command(self, pid, state, action, **parameters):
        snapshot = state['snapshot']
        if not snapshot['sessionId'] and action == 'stop':
            self.app.jobs.cancel('native-debug-launch-' + pid)
            return
        state['error'] = ''
        self.app.jobs.submit('native_debug_control', {'projectId': pid, 'sessionId': snapshot['sessionId'],
            'stopId': snapshot.get('stopId', 0), 'action': action, **parameters}, tag='native-debug-control-' + pid,
            done=lambda result: self.accept(pid, state, result), failed=lambda error: state.update(error=error), timeout=30)

    def inspect(self, pid, state, index):
        snapshot = state['snapshot']
        state.update(frame=index, error='', location={})

        def loaded(result):
            current = state['snapshot']
            if (current['sessionId'], current.get('stopId'), current['status'], state['frame']) != (
                    result['sessionId'], result['stopId'], 'paused', index):
                return
            state['location'] = result
            state['code'].set_text(result.get('code', ''))
            lines = result.get('instructionLines', [])
            if len(lines) == 1:
                state['code'].focus_line(lines[0] - 1)

        self.app.jobs.submit('native_debug_location', {'projectId': pid, 'sessionId': snapshot['sessionId'],
            'stopId': snapshot['stopId'], 'frame': index}, tag='native-debug-locate-' + pid,
            done=loaded, failed=lambda error: state.update(error=error), timeout=120)

    def draw(self, pid, _investigation):
        state = self.state(pid)
        self.poll(pid, state)
        snapshot = state['snapshot']
        status = snapshot['status']
        paused = status == 'paused'
        active = (status in ('starting', 'running', 'paused') or self.app.jobs.busy('native-debug-launch-' + pid))
        selected = self.app.selected if self.app.engine in ENGINES else None
        if not active:
            _, state['target'] = imgui.input_text(label('Target executable'), state['target'])
            _, state['args'] = imgui.input_text(label('Arguments'), state['args'])
            if selected:
                imgui.text_wrapped(tr('First breakpoint') + '  ' + selected.get('displayName', selected['id']))
            imgui.begin_disabled(self.app.engine not in ENGINES)
            if cyui.primary_button(label('Launch native debugger')):
                self.start(pid, state, selected)
            imgui.end_disabled()
        imgui.text(tr(STATUS.get(status, status)))
        if snapshot.get('exitCode') is not None:
            imgui.same_line()
            imgui.text(tr('Exit code') + '  ' + str(snapshot['exitCode']))
        if state['error'] or snapshot.get('error'):
            imgui.text_wrapped(tr(state['error'] or snapshot['error']))
        busy = self.app.jobs.busy('native-debug-control-' + pid)
        if active:
            for index, (caption, action, enabled) in enumerate((
                    ('Continue', 'continue', paused), ('Pause', 'pause', status == 'running'),
                    ('Step into', 'stepIn', paused), ('Step over', 'next', paused),
                    ('Stop', 'stop', True))):
                if index:
                    imgui.same_line()
                imgui.begin_disabled(busy or not enabled)
                if imgui.button(label(caption)):
                    self.command(pid, state, action)
                imgui.end_disabled()
        if paused:
            imgui.text_wrapped(snapshot.get('instruction', '') or snapshot.get('pc', ''))
            if snapshot.get('watchHit'):
                hit = snapshot['watchHit']
                imgui.text_wrapped(tr('Memory watch') + '  ' + hit['address'] + '   '
                                  + self.values(hit.get('before'), hit.get('beforeValues', {}))
                                  + '  →  ' + self.values(hit.get('after'), hit.get('afterValues', {})))
        if not snapshot['sessionId']:
            return
        if imgui.begin_tab_bar('###native-debug-details'):
            for caption, draw in (('Stack and code', self.stack), ('Memory', self.memory),
                                  ('Registers', self.registers), ('Modules', self.modules),
                                  ('Pause history', self.history), ('Console', self.console)):
                opened, _ = imgui.begin_tab_item(label(caption))
                if opened:
                    draw(pid, state)
                    imgui.end_tab_item()
            imgui.end_tab_bar()

    @staticmethod
    def values(raw, views):
        if raw is None:
            return tr('Unavailable')
        return ' '.join(raw[index:index + 2] for index in range(0, len(raw), 2)) + (
            '  (%s)' % views['unsigned'] if 'unsigned' in views else '')

    def stack(self, pid, state):
        snapshot = state['snapshot']
        rows = snapshot.get('frames', [])
        if not rows:
            imgui.text_wrapped(tr('Pause execution to inspect the native stack.'))
            return
        imgui.text(tr('Thread') + '  ' + str(snapshot['threadId']))
        locate_busy = self.app.jobs.busy('native-debug-locate-' + pid)
        if imgui.begin_child('###native-stack', imgui.ImVec2(0, cyui.dp(132)), True):
            for index, frame in enumerate(rows):
                name = frame.get('functionName') or (frame['module'] + '+' + frame['rva'] if frame.get('module') else frame['pc'])
                imgui.begin_disabled(locate_busy or not frame.get('staticAddress'))
                if imgui.selectable(f'{name}   {frame["pc"]}###native-frame-{index}', index == state['frame'])[0]:
                    self.inspect(pid, state, index)
                imgui.end_disabled()
        imgui.end_child()
        self.app.jobs.progress_widget('native-debug-locate-' + pid)
        result = state['location']
        if not result:
            return
        if result.get('functionName'):
            imgui.text(result['functionName'])
        if result.get('instruction'):
            instruction = result['instruction']
            imgui.text_wrapped(instruction['address'] + '  ' + instruction['text'])
        if result.get('accessCandidate'):
            candidate = result['accessCandidate']
            imgui.text_wrapped(tr('Possible access instruction') + '  ' + candidate['address'] + '  ' + candidate['text'])
        if result.get('staticType'):
            type_info = result['staticType']
            imgui.text(tr('Static data type') + '  ' + type_info['name'])
        function = next((f for f in self.app.functions if f['id'] == result.get('functionId')), None)
        if function and self.app.engine == snapshot['engine'] and imgui.button(label('Open decompiled function')):
            self.app.open_function(function, view='decompiled')
            self.app.force_tab = 'workspace'
        if result.get('code'):
            self.line_links(state, 'Instruction lines', result.get('instructionLines', []))
            self.line_links(state, 'References to watched memory', result.get('memoryReferenceLines', []))
            state['code'].render('###native-linked-code', (0, cyui.dp(250)))
        if result.get('codeLimited'):
            imgui.text(tr('Code preview truncated.'))

    @staticmethod
    def line_links(state, caption, rows):
        if rows:
            imgui.text(tr(caption))
            for line in rows[:12]:
                imgui.same_line()
                if imgui.small_button(f'{line}###{caption}-{line}'):
                    state['code'].focus_line(line - 1)

    def memory(self, pid, state):
        snapshot = state['snapshot']
        imgui.begin_disabled(snapshot['status'] != 'paused' or self.app.jobs.busy('native-debug-control-' + pid))
        _, state['address'] = imgui.input_text(label('Hexadecimal address'), state['address'])
        _, state['relative'] = imgui.checkbox(label('Main module RVA'), state['relative'])
        _, state['size'] = imgui.input_int(label('Bytes'), state['size'])
        params = dict(address=state['address'].strip(), size=state['size'], relative=state['relative'])
        for index, (caption, action, access) in enumerate((('Read memory', 'readMemory', 'write'),
                ('Watch writes', 'watchMemory', 'write'), ('Watch reads or writes', 'watchMemory', 'access'))):
            if index:
                imgui.same_line()
            if imgui.button(label(caption)):
                self.command(pid, state, action, access=access, **params)
        if self.app.selected and self.app.engine == snapshot.get('engine'):
            if imgui.button(label('Break at selected function')):
                self.command(pid, state, 'breakpoint', function=self.app.selected['id'])
        for point in snapshot.get('breakpoints', []):
            imgui.text(tr('Memory watch' if point['kind'] == 'memory' else 'Breakpoint') + '  ' + point['address'])
            imgui.same_line()
            if imgui.small_button(label('Remove###native-remove-' + str(point['id']))):
                self.command(pid, state, 'removeBreakpoint', breakpointId=point['id'])
        imgui.end_disabled()
        value = state['memory']
        if value:
            imgui.text_wrapped(value['address'] + '  ' + self.values(value['bytes'], {}))
            for key, caption in (('unsigned', 'Unsigned integer'), ('signed', 'Signed integer'), ('float', 'Floating point')):
                if key in value['values']:
                    imgui.text(tr(caption) + '  ' + value['values'][key])

    @staticmethod
    def registers(_pid, state):
        for name, value in state['snapshot'].get('registers', {}).items():
            imgui.text(f'{name:>4}   {value}')

    @staticmethod
    def modules(_pid, state):
        for module in state['snapshot'].get('modules', []):
            imgui.text_wrapped(f'{module["base"]}  {module["size"]:#x}  {Path(module["image"]).name}')

    def history(self, _pid, state):
        for item in reversed(state['snapshot'].get('history', [])):
            address = item['module'] + '+' + item['rva'] if item.get('module') else item['pc']
            imgui.text(f'{item["stopId"]:>3}  {tr(REASONS.get(item["reason"], item["reason"]))}  {address}')
            hit = item.get('watchHit')
            if hit:
                imgui.text_wrapped(hit['address'] + '  ' + self.values(hit['before'], hit['beforeValues'])
                                  + '  →  ' + self.values(hit['after'], hit['afterValues']))

    @staticmethod
    def console(_pid, state):
        state['console'].render('###native-console', (0, cyui.dp(200)))
