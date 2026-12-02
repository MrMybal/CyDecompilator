"""CyDecompilator runtime: every operation of CyTool.json bound to its handler.

The desktop window, the CLI, HTTP and MCP all go through this Runtime, so they share one
scheduler, one set of jobs and exactly the same behaviour. Handlers are thin: the work is
in cydec.service (projects/engines), cydec.components (downloads) and cydec.ai.
"""
import sys
from pathlib import Path

from installation_ui import configure as configure_storage

configure_storage()

from cydec.mcp import CyToolError, Runtime, load_manifest  # noqa: E402
from cydec.mcp.cli import run_cli  # noqa: E402

APP = Path(__file__).resolve().parent
ROOT = APP.parent
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

from cydec import components, service  # noqa: E402
from cydec.engines.base import EngineContext  # noqa: E402
from cydec.paths import DATA, ensure_tree  # noqa: E402


def engine_context(context, options=None):
    workdir = context.path('work/.keep').parent

    def progress(percent, step=''):
        context.progress(round(float(percent), 2), currentStep=str(step)[:200] or 'Working')

    return EngineContext(cancellation=context.cancellation, progress=progress, log=context.log,
                         workdir=workdir, options=options, emit=context.emit)


def job_owner(context):
    return context.runtime._jobs[context.job_id]['clientId']


def ai_options(parameters):
    return {key: parameters[key] for key in ('provider', 'model') if parameters.get(key)}


# Operations declare their real effects (network, spawning engines, writing outside data/).
# The host gates them on the caller's identity. When no identity is configured it
# mints a local client holding exactly the permissions its manifest declares and passes
# its token through CYMCP_TOKEN (CYTOOLS_TOKEN remains a compatibility alias). Set CYMCP_TOKEN
# to a client created with `create-client --permission ...` to use a restricted identity.
EVENT_LIMIT = 20000


def declared_permissions(runtime):
    declared = set()
    for operation in runtime.descriptor['operations']:
        declared.update(operation.get('permissions', []))
    return sorted(declared)


def ensure_standalone_identity(runtime):
    import os
    if os.environ.get('CYMCP_TOKEN') or os.environ.get('CYTOOLS_TOKEN'):
        return ''
    token = runtime.create_client('standalone', declared_permissions(runtime))['token']
    os.environ['CYMCP_TOKEN'] = token
    return token


def create_runtime(data_dir, **options):
    ensure_tree()
    options.setdefault('event_limit', EVENT_LIMIT)
    runtime = Runtime(load_manifest(APP / 'CyTool.json'), data_dir, **options)
    runtime.configure_inputs(DATA / 'inputs', max_bytes=1024**4,
                             fields={'open_file': ['path'], 'porting_open': ['file'], 'xbox_open':['file']})

    def handler(function):
        def run(context, parameters):
            context.cancellation.check()
            result = function(context, parameters)
            if not isinstance(result, dict):
                result = {'result': result}
            return result
        return run

    # ------------------------------------------------------------------ projects

    def open_file(context, p):
        from cydec.inputs import original_path
        ctx = engine_context(context, p.get('options'))
        ctx.progress(1, 'Hashing and detecting')
        summary = service.open_file(p['path'], ctx, source_path=original_path(context))
        if p.get('analyze', True):
            summary = service.analyze(summary['projectId'], p.get('engine', ''), ctx, force=p.get('force', False))
        return summary

    def analyze(context, p):
        return service.analyze(p['projectId'], p.get('engine', ''), engine_context(context, p.get('options')),
                               force=p.get('force', False))

    def export_sources(context, p):
        ctx = engine_context(context)
        destination = p.get('destination') or ''
        if destination:
            target = Path(destination)
            if not target.is_absolute():
                raise CyToolError('InvalidParameters', 'destination must be an absolute folder path.')
        else:
            target = context.path('export/.keep').parent
        result = service.export_sources(p['projectId'], target, p.get('engine', ''), ctx,
                                        p.get('decompileMissing', False), p.get('maxUnits', 0))
        if p.get('csharpProject'):
            project = service.project_for(p['projectId'])
            from cydec.engines import get as get_engine
            get_engine('ilspy').export_project(project, target / 'csharp-project', ctx)
            result['csharpProject'] = str(target / 'csharp-project')
        return result

    def c_module(context, p):
        destination = p.get('destination') or ''
        if destination and not Path(destination).is_absolute():
            raise CyToolError('InvalidParameters', 'destination must be an absolute file path.')
        return service.c_module(p['projectId'], p.get('functions') or [], destination,
                                p.get('includeCallees', True), engine_context(context))

    def porting_open(context, p):
        from cydec import porting
        from cydec.inputs import original_path
        file, directory = p.get('file',''), p.get('directory','')
        if bool(file) == bool(directory):
            raise CyToolError('InvalidParameters', 'Choose one application file or directory.')
        original = original_path(context, 'porting_open', 'file') if file else str(Path(directory).resolve())
        return porting.open_input(service.store, file or directory, engine_context(context),
                                  p.get('entry',''), original, p.get('maxBytes',porting.DEFAULT_LIMIT))

    def xbox_open(context,p):
        from cydec import xbox
        from cydec.inputs import original_path
        file,directory=p.get('file',''),p.get('directory','')
        if bool(file)==bool(directory):
            raise CyToolError('InvalidParameters','Choose one Xbox game file or directory.')
        original=original_path(context,'xbox_open','file') if file else str(Path(directory).resolve())
        return xbox.open_input(service.store,file or directory,engine_context(context),
                               p.get('entry',''),original,p.get('maxBytes',xbox.DEFAULT_LIMIT))

    from cydec import porting,porting_analysis,xbox,unreal
    registrations = {
        'unreal_rules':lambda c,p:unreal.rules(p.get('profile','halo-cea-x360'),p.get('category',''),p.get('language','en')),
        'unreal_guide':lambda c,p:unreal.guide(p.get('profile','halo-cea-x360'),p.get('category',''),p.get('language','en')),
        'xbox_open':xbox_open,
        'xbox_info':lambda c,p:xbox.input_info(service.project_for(p['projectId']),p.get('importId','')),
        'xbox_tools':lambda c,p:xbox.tools(p.get('settings')),
        'xbox_install':lambda c,p:xbox.install(engine_context(c)),
        'xbox_attach':lambda c,p:xbox.attach(service.store,p['directory'],engine_context(c)),
        'xbox_create':lambda c,p:xbox.create(service.project_for(p['projectId']),engine_context(c),p.get('importId',''),p.get('name','')),
        'xbox_build':lambda c,p:xbox.build(service.project_for(p['projectId']),engine_context(c),p.get('buildId',''),p.get('jobs',4)),
        'xbox_run':lambda c,p:xbox.run(service.project_for(p['projectId']),engine_context(c),p.get('buildId',''),
                                     p.get('coop',False),p.get('fullscreen',False),p.get('timeout',14400)),
        'xbox_guide':lambda c,p:xbox.guide(p.get('language','en')),
        'porting_open': porting_open,
        'porting_info': lambda c,p: porting.info(service.project_for(p['projectId']),p.get('importId','')),
        'porting_tools': lambda c,p: porting.tools(p.get('settings')),
        'porting_install': lambda c,p: (porting.install_ultrapack(engine_context(c),p.get('buildPkgHelper',True))
            if p.get('backend','anyps5')=='ultrapack' else porting.install_anyps5(p.get('target','windows'),engine_context(c))),
        'porting_plan': lambda c,p: porting.plan(service.project_for(p['projectId']),p.get('target','windows'),p.get('importId','')),
        'porting_convert': lambda c,p: porting.convert(service.project_for(p['projectId']),p.get('target','windows'),
                                    engine_context(c),p.get('importId',''),p.get('toIntel',False),p.get('standalone',False),
                                    p.get('diagnostics',False),p.get('traceImports',False),p.get('analyzeOnFailure',True)),
        'porting_conversion': lambda c,p: porting.conversion(service.project_for(p['projectId']),p.get('conversionId','')),
        'porting_run': lambda c,p: porting.run(service.project_for(p['projectId']),engine_context(c),
                                    p.get('conversionId',''),p.get('scenarios'),p.get('timeout',60),p.get('traceLibraries','')),
        'porting_diagnose': lambda c,p: porting_analysis.diagnose(
            service.project_for(p['projectId']),engine_context(c),p.get('engine','cdec'),p.get('importId',''),
            p.get('attemptId',''),p.get('conversionId',''),p.get('module',''),p.get('maxFunctions',128)),
        'application_open': lambda c, p: service.application_open(p['path'], engine_context(c)),
        'investigation_native': lambda c, p: service.investigation_native(p['projectId'], p['function'], engine_context(c), p.get('refresh', False)),
        'investigation_query': lambda c, p: service.investigation_query(p['projectId'], p.get('query', ''), p.get('depth', 2), p.get('limit', 200)),
        'investigation_source': lambda c, p: service.investigation_source(p['projectId'], p['path']),
        'investigation_har': lambda c, p: service.investigation_har(p['projectId'], p['path'], engine_context(c)),
        'behavior_capture': lambda c, p: service.behavior_capture(p['projectId'], engine_context(c), p['executable'], p.get('arguments', []),
            p.get('stdin', ''), p.get('assetsDirectory', ''), p.get('seedFiles'), p.get('timeout', 60),p.get('observation')),
        'behavior_evidence':lambda c,p:service.behavior_evidence(p['projectId'],p['captureId']),
        'behavior_captures': lambda c, p: service.behavior_captures(p['projectId']),
        'behavior_compare': lambda c, p: service.behavior_compare(p['projectId'], p['left'], p['right']),
        'open_file': open_file,
        'analyze': analyze,
        'list_projects': lambda c, p: {'projects': service.store.list()},
        'project_info': lambda c, p: service.program_info(p['projectId'], p.get('engine', '')),
        'delete_project': lambda c, p: service.store.delete(p['projectId']),
        'list_functions': lambda c, p: service.list_functions(p['projectId'], p.get('engine', ''), p.get('query', ''),
                                                              p.get('offset', 0), p.get('limit', 500), p.get('kind', '')),
        'function_info': lambda c, p: service.function_info(p['projectId'], p['function'], p.get('engine', '')),
        'decompile': lambda c, p: service.decompile(p['projectId'], p['function'], p.get('engine', ''),
                                                    engine_context(c), p.get('refresh', False),
                                                    p.get('view', 'decompiled'), p.get('annotate', True)),
        'xrefs': lambda c, p: service.xrefs(p['projectId'], p['function'], p.get('engine', '')),
        'strings': lambda c, p: service.strings(p['projectId'], p.get('engine', ''), p.get('query', ''),
                                                p.get('offset', 0), p.get('limit', 500)),
        'search': lambda c, p: service.search(p['projectId'], p['query'], p.get('engine', ''),
                                              p.get('inCode', True), p.get('limit', 200)),
        'rename': lambda c, p: service.rename(p['projectId'], p['old'], p['new'], p.get('function', ''),
                                              p.get('engine', '')),
        'set_comment': lambda c, p: service.set_comment(p['projectId'], p['function'], p['text'], p.get('engine', '')),
        'set_notes': lambda c, p: service.set_notes(p['projectId'], p['text']),
        'export_sources': export_sources,
        'c_module': c_module,
        'workspace_info': lambda c, p: service.workspace_info(p['projectId']),
        'workspace_history': lambda c, p: service.workspace_history(p['projectId'], p['action'], engine_context(c),
                    p.get('message', ''), p.get('commit', ''), p.get('revision', '')),
        'workspace_evaluate': lambda c, p: service.workspace_evaluate(p['projectId'], engine_context(c), p.get('configuration', 'Debug')),
        'workspace_refactor_check': lambda c, p: service.workspace_refactor_check(p['projectId'], p['revision']),
        'debug_status': lambda c, p: service.debug_status(p['projectId']),
        'debug_breakpoints': lambda c, p: service.debug_breakpoints(p['projectId'], p.get('breakpoints')),
        'debug_start': lambda c, p: service.debug_start(p['projectId'], engine_context(c), p.get('targetProject', ''),
                    p.get('executable', ''), p.get('arguments', []), p.get('breakpoints'),
                    p.get('stopAtEntry', False), p.get('timeout', 1800), p.get('receiptId', '')),
        'debug_control': lambda c, p: service.debug_control(p['projectId'], p['sessionId'], p['action'], engine_context(c),
                    p.get('stopId', 0), p.get('frameId', 0), p.get('threadId', 0),
                    p.get('variablesReference', 0), p.get('breakpoints')),
        'native_debug_start': lambda c, p: service.native_debug_start(p['projectId'], engine_context(c), p.get('engine', ''),
                    p.get('function', ''), p.get('executable', ''), p.get('arguments', []), p.get('timeout', 1800), job_owner(c)),
        'native_debug_status': lambda c, p: service.native_debug_status(p['projectId'], job_owner(c)),
        'native_debug_control': lambda c, p: service.native_debug_control(p['projectId'], p['sessionId'],
                    p['action'], engine_context(c), p.get('stopId', 0), p.get('function', ''), p.get('address', ''),
                    p.get('size', 4), p.get('access', 'write'), p.get('breakpointId', -1), p.get('relative', False),
                    job_owner(c)),
        'native_debug_location': lambda c, p: service.native_debug_location(p['projectId'], p['sessionId'],
                    p['stopId'], p.get('frame', 0), engine_context(c), job_owner(c)),
        'workspace_create': lambda c, p: service.workspace_create(p['projectId'], p.get('destination', ''),
                                                                p.get('functions', []), engine_context(c),p.get('nativeTarget','library'),p.get('entryFunction','')),
        'workspace_dependencies':lambda c,p:service.workspace_dependencies(p['projectId'],engine_context(c)),
        'reconstruction_status':lambda c,p:service.reconstruction_status(p['projectId']),
        'reconstruction_run':lambda c,p:service.reconstruction_run(p['projectId'],engine_context(c),
            {k:v for k,v in p.items() if k!='projectId'}),
        'workspace_open': lambda c, p: service.workspace_open(p['projectId'], p['directory']),
        'workspace_read': lambda c, p: service.workspace_read(p['projectId'], p['path']),
        'workspace_save': lambda c, p: service.workspace_save(p['projectId'], p['path'], p['text'], p['revision']),
        'workspace_search': lambda c, p: service.workspace_search(p['projectId'], p['query'], engine_context(c),
                                            p.get('caseSensitive', False), p.get('wholeWord', False), p.get('limit', 100)),
        'workspace_csharp': lambda c, p: service.workspace_csharp(p['projectId'], p['path'], p['action'], engine_context(c),
                                  p.get('line', 1), p.get('column', 1), p.get('buffers', []),
                                  p.get('targetProject', ''), p.get('configuration', 'Debug'), p.get('limit', 60), p.get('newName', '')),
        'workspace_execute': lambda c, p: service.workspace_execute(p['projectId'], p['action'], engine_context(c),
                                                                   p.get('configuration', 'Debug'),
                                                                   p.get('executable', ''), p.get('arguments', []), p.get('targetProject', '')),
        'patch_prepare': lambda c, p: service.patch_prepare(p['projectId'], p['function'], p['source'], p['symbol'],
                                                           engine_context(c), p.get('engine', ''), p.get('extended', False), p.get('bindings', {})),
        'patch_apply': lambda c, p: service.patch_apply(p['projectId'], p['planId'], p.get('destination', ''),
                                                       engine_context(c)),
        'patch_outputs': lambda c, p: service.patch_outputs(p['projectId']),
        'patch_run': lambda c, p: service.patch_run(p['projectId'], p['receiptId'], engine_context(c),
                                                  p.get('arguments', []), p.get('timeout', 60)),
        'managed_methods': lambda c, p: service.managed_methods(p['projectId'], engine_context(c), p.get('type', '')),
        'managed_patch_prepare': lambda c, p: service.managed_patch_prepare(p['projectId'], p['methodId'], engine_context(c),
                                p.get('donor', ''), p.get('configuration', 'Debug'), p.get('build', True),
                                p.get('removeStrongName', False), p.get('targetProject', ''), p.get('allowNewMembers', False), p.get('symbols', False)),
        'extract_embedded': lambda c, p: service.extract_embedded(p['projectId'], p.get('kind', ''), engine_context(c)),
        'extracted_files': lambda c, p: service.extracted_files(p['projectId'], p['kind']),
        'load_symbols': lambda c, p: service.load_symbols(p['projectId'], engine_context(c), p.get('force', True)),
        'symbols_configure': lambda c, p: __import__('cydec.symbols', fromlist=['configure']).configure(
            p.get('enabled'), p.get('server'), p.get('localFolders')),
        # -------------------------------------------------------------- engines
        'list_engines': lambda c, p: {'engines': service.engines_status()},
        'list_components': lambda c, p: {'components': components.status(refresh=p.get('refresh', False))},
        'install_component': lambda c, p: components.install(p['component'], engine_context(c),
                                                             p.get('includeRequirements', True)),
        'remove_component': lambda c, p: components.remove(p['component'], p.get('version', '')),
        'set_component_path': lambda c, p: {'installed': components.set_override(p['component'], p.get('path', ''))['installed']},
    }

    # ------------------------------------------------------------------ AI (imported lazily)

    def ai(name):
        def run(context, p):
            from cydec.ai import assistant
            ctx = engine_context(context)
            if name == 'ai_status':
                return assistant.providers_status(p.get('refresh', True))
            if name == 'ai_configure':
                return {'settings': assistant.save_settings({k: v for k, v in p.items()})}
            if name == 'ai_explain':
                return assistant.explain(p['projectId'], p['function'], p.get('engine', ''), p.get('language', 'en'),
                                         ctx, ai_options(p))
            if name == 'ai_rename':
                return assistant.rename(p['projectId'], p['function'], p.get('engine', ''), p.get('apply', False),
                                        ctx, ai_options(p))
            if name == 'ai_convert':
                return assistant.convert(p['projectId'], p['function'], p.get('target', 'same'), p.get('engine', ''),
                                         p.get('verify', True), p.get('instructions', ''), p.get('language', 'en'),
                                         ctx, ai_options(p))
            if name == 'ai_ask':
                return runtime.assistant.send(context,p['question'],p.get('conversationId',''),
                    p.get('provider',''),p.get('model',''),p['projectId'],
                    p.get('allowEdits',assistant.settings()['allowEdits']))
            if name == 'ai_batch_rename':
                return assistant.batch_rename(p['projectId'], p.get('engine', ''), p.get('limit', 20),
                                              p.get('onlyUnnamed', True), ctx, ai_options(p))
            if name == 'ai_conversations':
                saved=[s for s in runtime.assistant.list(runtime.assistant._actor(context))['conversations'] if s.get('projectId')==p['projectId']]
                return {'conversations':saved+assistant.conversations(p['projectId'])}
            if name == 'ai_conversation':
                try:
                    out=runtime.assistant.history(runtime.assistant._actor(context),p['conversationId'])
                    if out['projectId']!=p['projectId']:raise CyToolError('AccessDenied','Conversation belongs to another project.')
                    out['turns']=out['history'];return out
                except CyToolError as exc:
                    if exc.code!='NotFound':raise
                    return assistant.conversation(p['projectId'], p['conversationId'])
            raise CyToolError('NotFound', name)
        return run

    for name in ('ai_status', 'ai_configure', 'ai_explain', 'ai_rename', 'ai_convert', 'ai_ask',
                 'ai_batch_rename', 'ai_conversations', 'ai_conversation'):
        registrations[name] = ai(name)

    from cydec import updates
    from cydec.ai import agent
    registrations['ai_agent'] = agent.run
    registrations['ai_agent_status'] = lambda c, p: agent.status(p['projectId'], p.get('runId', ''))
    registrations.update({
        'assistant_send':lambda c,p:runtime.assistant.send(c,p['text'],p.get('conversationId',''),p.get('provider',''),p.get('model',''),p.get('projectId',''),p.get('allowEdits',True),p.get('attachments',[])),
        'assistant_history':lambda c,p:runtime.assistant.history(runtime.assistant._actor(c),p['conversationId']) if p.get('conversationId') else runtime.assistant.list(runtime.assistant._actor(c)),
        'assistant_connections':lambda c,p:runtime.assistant.providers(c,p.get('refresh',False)),
        'remote_tools':lambda c,p:runtime.assistant.remote_tools(c,p['server'],p.get('refresh',False)),
        'remote_call':lambda c,p:runtime.assistant.remote_call(c,p['server'],p['tool'],p['arguments']),
        'remote_resources':lambda c,p:runtime.assistant.resources(c,p['server'],p.get('action','list'),p.get('uri','')),
        'workspace_grep_native':lambda c,p:runtime.native.call('fileGrep',arguments=p,principal=runtime.assistant._actor(c).client_id,requestId=c.job_id),
        'workspace_read_native':lambda c,p:runtime.native.call('fileRead',arguments=p,principal=runtime.assistant._actor(c).client_id,requestId=c.job_id),
    })
    registrations.update({
        'update_state': lambda c, p: updates.state(),
        'update_configure': lambda c, p: updates.configure(p.get('repository'), p.get('automaticCheck')),
        'update_check': lambda c, p: updates.check(engine_context(c)),
        'update_download': lambda c, p: updates.download(engine_context(c), p.get('version', '')),
        'update_apply': lambda c, p: updates.apply(engine_context(c), runtime, c.job_id),
        'update_rollback': lambda c, p: updates.rollback(engine_context(c), runtime, c.job_id),
    })

    declared = {operation['id'] for operation in runtime.descriptor['operations']}
    for operation_id, function in registrations.items():
        if operation_id in declared:
            runtime.register(operation_id, handler(function))
    missing = declared - set(registrations)
    if missing:
        raise RuntimeError('Operations without handler: %s' % ', '.join(sorted(missing)))
    from cydec.mcp.shared_installation import register_operations
    register_operations(runtime, ROOT)
    ensure_standalone_identity(runtime)
    return runtime


if __name__ == '__main__':
    argv = sys.argv[1:]
    if not any(a=='--data-dir' or a.startswith('--data-dir=') for a in argv):
        argv = ['--data-dir', str(DATA / 'jobs'), *argv]
    raise SystemExit(run_cli(create_runtime, argv))
