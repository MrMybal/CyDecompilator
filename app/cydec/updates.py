"""Application updates delegated to the CyInstaller engine of the current copy."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from cydec.mcp import CyToolError, load_manifest

from . import paths
from .paths import TOOL_ID, read_json, write_json

# Bumped whenever the application stops being loadable by the runtime already installed here.
RUNTIME_ABI = 'python311-cymcp070-imgui192-cydec02'
DEFAULT_REPOSITORY = 'MrMybal/CyDecompilator'


def local_engine(*, graphical=False):
    root = paths.ROOT.resolve()
    engine_dir = root / '_cyinstall'
    name = 'cyinstall-ui' if graphical else 'cyinstall'
    executable = (engine_dir / (name + ('.exe' if os.name == 'nt' else ''))).resolve()
    manifest = read_json(engine_dir / 'cyinstaller.json')
    receipt = read_json(engine_dir / 'app-install.json')
    if executable.parent != engine_dir or not executable.is_file() or manifest.get('app', {}).get('id') != TOOL_ID:
        raise CyToolError('NotFound', 'Install CyDecompilator with CyInstaller or extract its complete managed portable package.')
    if receipt.get('app_id') != TOOL_ID:
        raise CyToolError('InvalidState', 'The CyInstaller installation receipt is missing or belongs to another application.')
    if receipt.get('portable'):
        marker = read_json(engine_dir / 'portable.json')
        if marker != {'app_id': TOOL_ID, 'portable_format': 1} or receipt.get('install_dir') != '.':
            raise CyToolError('InvalidState', 'The CyInstaller portable receipt is invalid.')
    elif Path(receipt.get('install_dir', '')).resolve() != root:
        raise CyToolError('InvalidState', 'The CyInstaller receipt points to a different installation.')
    return executable


def launch_engine(executable, *arguments):
    flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
    try:
        return subprocess.Popen(
            [str(executable), *arguments], cwd=executable.parent,
            creationflags=flags, start_new_session=os.name != 'nt',
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except OSError as exc:
        raise CyToolError('InvalidState', str(exc)) from exc


def open_update_window():
    """Delegate an interactive update to the engine shipped with this copy."""
    return launch_engine(local_engine(graphical=True), 'update', 'ui', '--wait-pid', str(os.getpid()), '--relaunch')


def startup_confirmation_enabled():
    manifest = read_json(paths.ROOT / '_cyinstall/cyinstaller.json')
    return (manifest.get('app', {}).get('id') == TOOL_ID
            and manifest.get('update', {}).get('confirm_startup') is True)


def offer_startup_rollback():
    result = engine_result('startup', accepted=(0, 103))
    if result.get('code') != 103:
        return False
    launch_engine(local_engine(graphical=True), 'startup', '--wait-pid', str(os.getpid()), '--relaunch')
    return True


def engine_result(*arguments, context=None, accepted=(0,)):
    from .process import run
    executable = local_engine()
    code, stdout, stderr = run([executable, '--json', *arguments], context=context, cwd=executable.parent)
    for line in reversed(stdout.splitlines()):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get('type') == 'result':
            if code in accepted:
                return event
            raise CyToolError('UpdateFailed', str(event.get('message') or event.get('status') or code))
    raise CyToolError('UpdateFailed', stderr.strip() or 'CyInstaller produced no result (exit %s).' % code)


def settings_file():
    return paths.SETTINGS / 'updates.json'


def repository(value):
    value = str(value or '').strip()
    value = value.removeprefix('https://github.com/').removesuffix('.git').rstrip('/')
    if not value:
        return ''
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', value) or '..' in value:
        raise CyToolError('InvalidParameters', 'Expected a GitHub repository as owner/name.')
    return value


def settings():
    stored = read_json(settings_file(), {})
    return {'applicationRepository': DEFAULT_REPOSITORY,
            'automaticCheck': bool(stored.get('automaticCheck', False)),
            'runtimeAbi': RUNTIME_ABI}


def configure(application_repository=None, automatic_check=None):
    current = settings()
    if application_repository is not None:
        if repository(application_repository).casefold() != DEFAULT_REPOSITORY.casefold():
            raise CyToolError('InvalidParameters', 'The update repository is fixed by the CyInstaller manifest.')
    if automatic_check is not None:
        engine_result('config', 'set', 'auto_check', str(bool(automatic_check)).lower())
        current['automaticCheck'] = bool(automatic_check)
    write_json(settings_file(), current)
    return settings()


def current_version():
    return load_manifest(paths.APP / 'CyTool.json')['version']


def check(context=None, *, automatic=False):
    arguments = ('check', '--auto') if automatic else ('check',)
    result = engine_result(*arguments, context=context, accepted=(0, 100, 102))
    return {'stream': 'application', 'installed': result.get('current_version', current_version()),
            'repository': DEFAULT_REPOSITORY, 'available': result.get('latest_version', ''),
            'updateAvailable': result.get('status') in ('update_available', 'update_ready'),
            'sizeBytes': result.get('download_size', 0), 'notes': result.get('message', '')}


def verify_application_tree(root):
    candidates = [p for p in Path(root).rglob('CyTool.json') if p.parent.name == 'app'] or list(Path(root).rglob('CyTool.json'))
    if len(candidates) != 1:
        raise CyToolError('InvalidArchive', 'The archive must contain exactly one app/CyTool.json, found %d.' % len(candidates))
    app_root = candidates[0].parent
    document = load_manifest(candidates[0])
    if document['id'] != TOOL_ID:
        raise CyToolError('InvalidArchive', 'This release belongs to another Tool (%s).' % document['id'])
    release = read_json(app_root / 'release.json', {})
    abi = release.get('runtimeAbi', '')
    if abi and abi != RUNTIME_ABI:
        raise CyToolError('IncompatibleRuntime', 'The release targets runtime %s; this installation is %s. Install '
                          'the matching full package instead.' % (abi, RUNTIME_ABI))
    if not (app_root / 'tool.py').is_file() or not (app_root / 'desktop.py').is_file():
        raise CyToolError('InvalidArchive', 'The staged application is missing its entry points.')
    compiled = subprocess.run([sys.executable, '-m', 'compileall', '-q', str(app_root)], capture_output=True, text=True,
                              encoding='utf-8', errors='replace', timeout=300,
                              creationflags=0x08000000 if os.name == 'nt' else 0)
    if compiled.returncode:
        raise CyToolError('InvalidArchive', 'The staged application does not compile:\n' + (compiled.stdout or '')[-1500:])
    return {'path': str(app_root), 'version': document['version'], 'toolId': document['id'],
            'runtimeAbi': abi or 'not declared', 'operations': len(document['operations'])}


def update_asset(assets):
    """Prefer the small application update, independently of GitHub's asset ordering.

    Full portable packages contain a runtime; silently selecting one would stage
    unnecessary files and hide new dependencies from the application-only updater.
    """
    matches = [a for a in assets if re.fullmatch(r'CyDecompilator-\d+(?:\.\d+){1,3}\.zip', str(a.get('name','')))]
    if not matches:
        raise CyToolError('NotFound', 'That release publishes no compatible application-update ZIP. Use its full installer or portable package.')
    return matches[0]


def download(context, version=''):
    arguments = ['update', '--download-only']
    if version:
        arguments.extend(['--version', version.removeprefix('v')])
    result = engine_result(*arguments, context=context, accepted=(0, 102))
    return {'staged': result.get('code') == 102, 'version': result.get('version', result.get('latest_version', '')),
            'report': result}


def busy(runtime, own_job=None):
    if runtime is None:
        return []
    return [job for job in runtime._jobs.values() if job['state'] in ('Queued', 'Running') and job['jobId'] != own_job]


def apply(context, runtime, job_id=None):
    if busy(runtime, job_id):
        raise CyToolError('Busy', 'Wait for running jobs to finish before updating.')
    process = open_update_window()
    return {'applied': False, 'updateWindowOpened': True, 'pid': process.pid}


def rollback(context, runtime, job_id=None):
    if busy(runtime, job_id):
        raise CyToolError('Busy', 'Wait for running jobs to finish before restoring a version.')
    process = launch_engine(local_engine(), 'rollback')
    return {'restored': False, 'rollbackStarted': True, 'pid': process.pid}


def state():
    try:
        local_engine()
        managed = True
    except CyToolError:
        managed = False
    return {'settings': settings(), 'current': current_version(), 'managed': managed,
            'dataUntouched': str(paths.DATA)}
