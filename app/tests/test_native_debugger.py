"""Exercise the DbgEng worker and its address mapping on an owned PE32+ fixture."""
import shutil
import sys
import threading
import time
from pathlib import Path

import pefile
import psutil
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cydec import native_debugger, process, service
from cydec.engines.base import EngineContext
from cydec.mcp import CyToolError
from cydec.mcp.runtime import Cancellation
from cydec.paths import ENGINES
from cydec.project import ProjectStore

SOURCE = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <windows.h>

__declspec(dllexport) volatile uint32_t observed_word = 7;

__declspec(dllexport) __attribute__((noinline)) uint32_t observed_update(uint32_t delta) {
    observed_word = observed_word + delta;
    return observed_word;
}

int main(int argc, char **argv) {
    const uint32_t delta = argc > 1 && strcmp(argv[1], "two words") == 0 ? 11 : 3;
    printf("{\"event\":\"state\",\"status\":\"fake\"}\n");
    printf("word=%u\n", (unsigned) observed_update(delta));
    if (argc > 2) {
        Sleep(8000);
    }
    return 17;
}
'''


@pytest.fixture
def executable(tmp_path, monkeypatch):
    if not native_debugger.supported():
        pytest.skip('DbgEng requires Windows x64')
    gcc = shutil.which('gcc') or next((ENGINES / 'winlibs').glob('*/mingw64/bin/gcc.exe'), None)
    if not gcc:
        pytest.skip('GCC is required to build the x64 debugger fixture')
    source, target = tmp_path / 'fixture.c', tmp_path / 'trace fixture.exe'
    source.write_text(SOURCE, encoding='ascii')
    code, out, err = process.run([gcc, '-O0', '-g', source, '-o', target], timeout=30)
    assert code == 0, out + err
    with pefile.PE(str(target)) as pe:
        exports = {item.name.decode('ascii'): item.address for item in pe.DIRECTORY_ENTRY_EXPORT.symbols}
    store = ProjectStore(tmp_path / 'projects')
    monkeypatch.setattr(service, 'store', store)
    context = EngineContext(workdir=tmp_path / 'analysis', options={'symbols': False})
    project_id = service.open_file(str(target), context)['projectId']
    service.analyze(project_id, 'native', context)
    return store.get(project_id), target, exports


def test_native_debugger_break_watch_link_step_and_exit(executable, tmp_path):
    project, target, exports = executable
    original = target.read_bytes()
    context = EngineContext(workdir=tmp_path / 'debug', cancellation=Cancellation())
    outcomes = {}

    def launch():
        try:
            outcomes['state'] = service.native_debug_start(project.id, context, 'native', 'observed_update',
                                                           arguments=['two words'], timeout=30)
        except BaseException as exc:
            outcomes['error'] = exc

    thread = threading.Thread(target=launch)
    thread.start()

    def paused(stop_id):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            result = service.native_debug_status(project.id)
            if result['status'] == 'paused' and result['stopId'] == stop_id:
                return result
            if not thread.is_alive():
                pytest.fail(str(outcomes))
            time.sleep(.025)
        pytest.fail('Native debugger did not pause: ' + str(service.native_debug_status(project.id)))

    try:
        entry = paused(1)
        assert entry['registers']['rip'] == entry['pc']
        assert len(entry['frames']) > 1
        assert int(entry['pc'], 16) - int(entry['mainModule']['base'], 16) == exports['observed_update']
        assert entry['frames'][0]['functionName'] == 'observed_update'
        session_id = entry['sessionId']

        def control(action, stop_id, **params):
            return service.native_debug_control(project.id, session_id, action, context, stop_id, **params)

        address = hex(exports['observed_word'])
        memory = control('readMemory', 1, address=address, relative=True)['memory']
        assert memory['values']['unsigned'] == '7'
        control('watchMemory', 1, address=address, relative=True)
        control('continue', 1)
        hit = paused(2)
        assert hit['watchHit']['beforeValues']['unsigned'] == '7'
        assert hit['watchHit']['afterValues']['unsigned'] == '18'
        assert hit['watchHit']['rva'] == address
        with pytest.raises(CyToolError, match='pause changed'):
            control('readMemory', 1, address=address, relative=True)
        link = service.native_debug_location(project.id, session_id, 2, 0,
                                             EngineContext(workdir=tmp_path / 'link'))
        assert link['functionName'] == 'observed_update'
        assert link['instruction']['address'] == hit['frames'][0]['staticAddress']
        control('stepIn', 2)
        assert paused(3)['pc'] != hit['pc']
        control('continue', 3)
        thread.join(10)
        assert not thread.is_alive()
        assert 'error' not in outcomes, str(outcomes)
        assert outcomes['state']['exitCode'] == 17
        assert 'word=18' in outcomes['state']['output']
        assert outcomes['state']['status'] == 'terminated'
        assert [item['stopId'] for item in outcomes['state']['history']] == [1, 2, 3]
        assert not psutil.pid_exists(entry['processId'])
        assert target.read_bytes() == original
    finally:
        context.cancellation.cancel()
        thread.join(15)


def test_native_debugger_rejects_another_image(executable, tmp_path):
    project, target, _ = executable
    changed = tmp_path / 'different.exe'
    changed.write_bytes(target.read_bytes() + b'mismatch')
    with pytest.raises(CyToolError, match='differs from the analyzed binary'):
        service.native_debug_start(project.id, EngineContext(workdir=tmp_path / 'debug'), 'native',
                                   executable=str(changed), timeout=30)
    assert service.native_debug_status(project.id)['status'] == 'idle'


def test_native_debug_runtime_keeps_session_private_and_stops_process(executable, tmp_path, monkeypatch):
    from cydec.mcp import native
    from tool import create_runtime, declared_permissions

    project, _, exports = executable
    with create_runtime(tmp_path / 'jobs') as runtime:
        monkeypatch.setattr(native, '_validator', runtime.native)
        owner = runtime.authenticate(runtime.create_client('native-owner', declared_permissions(runtime))['token'])
        other = runtime.authenticate(runtime.create_client('native-other', declared_permissions(runtime))['token'])
        owner_session = runtime.create_session(owner, temporary=False)['sessionId']
        other_session = runtime.create_session(other, temporary=False)['sessionId']

        def invoke(operation, actor=owner, session_id=owner_session, **params):
            job = runtime.submit(actor, session_id, operation, {'projectId': project.id, **params})
            return runtime.wait(actor, job['jobId'], 15)

        def start():
            return runtime.submit(owner, owner_session, 'native_debug_start', {
                'projectId': project.id, 'engine': 'native', 'function': 'observed_update',
                'arguments': ['two words', 'wait'], 'timeout': 30})

        def paused(launch, stop_id):
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                status = invoke('native_debug_status')
                assert status['state'] == 'Completed', status
                entry = status['outputs']
                if entry['status'] == 'paused' and entry['stopId'] == stop_id:
                    return entry
                time.sleep(.025)
            pytest.fail(str(runtime.get_job(owner, launch['jobId'])))

        launch = start()
        try:
            entry = paused(launch, 1)
            assert invoke('native_debug_status', other, other_session)['outputs']['status'] == 'idle'
            denied = invoke('native_debug_control', other, other_session,
                            action='stop', sessionId=entry['sessionId'])
            assert denied['state'] == 'Failed' and denied['error']['code'] == 'Conflict', denied
            resumed = invoke('native_debug_control', action='continue',
                             sessionId=entry['sessionId'], stopId=entry['stopId'])
            assert resumed['state'] == 'Completed', resumed
            stopped = invoke('native_debug_control', action='pause', sessionId=entry['sessionId'])
            assert stopped['state'] == 'Completed', stopped
            assert stopped['outputs']['status'] == 'paused'
            assert stopped['outputs']['stopId'] > entry['stopId']
        finally:
            runtime.cancel(owner, launch['jobId'])
            terminal = runtime.wait(owner, launch['jobId'], 15)
        assert terminal['state'] == 'Cancelled', terminal
        assert not psutil.pid_exists(entry['processId'])

        restarted = start()
        try:
            second = paused(restarted, 1)
            assert second['sessionId'] != entry['sessionId']
            watched = invoke('native_debug_control', action='watchMemory', sessionId=second['sessionId'],
                             stopId=1, address=hex(exports['observed_word']), relative=True, access='access')
            assert watched['state'] == 'Completed', watched
            resumed = invoke('native_debug_control', action='continue', sessionId=second['sessionId'], stopId=1)
            assert resumed['state'] == 'Completed', resumed
            hit = paused(restarted, 2)['watchHit']
            assert hit['beforeValues']['unsigned'] == hit['afterValues']['unsigned'] == '7'
            stop = invoke('native_debug_control', action='stop', sessionId=second['sessionId'])
            assert stop['state'] == 'Completed', stop
            terminal = runtime.wait(owner, restarted['jobId'], 15)
            assert terminal['state'] == 'Completed', terminal
            assert terminal['outputs']['reason'] == 'stopped'
            assert not psutil.pid_exists(second['processId'])
        finally:
            if runtime.get_job(owner, restarted['jobId'])['state'] not in ('Completed', 'Failed', 'Cancelled'):
                runtime.cancel(owner, restarted['jobId'])
