"""Real SDK gateways, application policies, jobs and retained results."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import threading
import uuid
import pytest

APP=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(APP))
from tool import create_runtime,declared_permissions
from cydec import service
from cydec.project import ProjectStore
from cydec.mcp import Native,CyToolError
from cydec.mcp.discovery import gateway_name

def test_application_defaults_enable_code_and_lazy_documentation(tmp_path,monkeypatch):
    from cydec.mcp.configuration import validate_options
    defaults=validate_options({})
    assert defaults['codeMode'] and defaults['documentation']
    explicit=validate_options({'codeMode':False,'documentation':False})
    assert not explicit['codeMode'] and not explicit['documentation']
    monkeypatch.setattr(service,'store',ProjectStore(tmp_path/'projects'))
    with create_runtime(tmp_path/'jobs') as runtime:
        actor=runtime.authenticate(runtime.create_client('defaults',[])['token'])
        initialize(runtime,actor)
        assert len(rpc(runtime,actor,'tools/list',{})['result']['tools'])==6
        assert len(call(runtime,actor,'cy_tools_search',{'view':'documentation'})['documentation'])==3
        result=call(runtime,actor,'cy_tools_execute',{'code':"return tools.search({view:'categories'}).total_functions;"})
        assert result['result']>0 and result['calls']==0

@pytest.fixture(params=[False,True],ids=['discovery','code-mode'])
def gateway(request,tmp_path,monkeypatch):
    settings=tmp_path/'settings/mcp.json';settings.parent.mkdir()
    settings.write_text(json.dumps({'accessProfile':'protected_access','codeMode':request.param,'documentation':True}),'utf-8')
    monkeypatch.setattr(service,'store',ProjectStore(tmp_path/'projects'))
    runtime=create_runtime(tmp_path/'jobs').start()
    client=runtime.create_client('gateway-test',declared_permissions(runtime));actor=runtime.authenticate(client['token'])
    initialize(runtime,actor)
    yield runtime,actor,request.param
    runtime.close(30)

def rpc(runtime,actor,method,params,identifier=None):
    return runtime.native.call('mcp',compact=True,principal=actor.client_id,scope='gateway-test',request={'jsonrpc':'2.0','id':identifier or uuid.uuid4().hex,'method':method,'params':params})

def initialize(runtime,actor):
    assert 'result' in rpc(runtime,actor,'initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'gateway-test','version':'1'}})

def call(runtime,actor,name,args):
    response=rpc(runtime,actor,'tools/call',{'name':name,'arguments':args})
    assert 'error' not in response,response
    result=response['result'];assert not result.get('isError'),result
    return result.get('structuredContent') or json.loads(result['content'][0]['text'])

def test_catalogue_categories_schemas_and_simple_call(gateway):
    runtime,actor,code=gateway
    bootstrap=rpc(runtime,actor,'tools/list',{})['result']['tools']
    assert len(bootstrap)==(6 if code else 5) and 'open_file' not in json.dumps(bootstrap)
    before=len(runtime.list_jobs(actor))
    groups=call(runtime,actor,'cy_tools_search',{'view':'categories'})
    original=runtime.native.call('describe')
    assert groups['total_functions']==len(original)
    assert 'project' in {g['name'] for g in groups['categories']}
    all_names=[];query={}
    while True:
        page=call(runtime,actor,'cy_tools_search',query)
        all_names.extend(t['name'] for t in page['tools'])
        assert all('inputSchema' not in t and '.' in t['name'] for t in page['tools'])
        if 'nextCursor' not in page:break
        query['cursor']=page['nextCursor']
    assert set(all_names)=={gateway_name(o['name']) for o in original}
    selected=call(runtime,actor,'cy_tools_search',{'category':'workspace','query':'read'})
    assert selected['tools'] and all(t['name'].startswith('workspace.') for t in selected['tools'])
    schema=call(runtime,actor,'cy_tools_describe',{'name':'project.open_file'})
    assert schema['inputSchema']==runtime.native.call('describe',name='open_file')['inputSchema']
    assert len(runtime.list_jobs(actor))==before
    assert call(runtime,actor,'cy_tools_call',{'name':'project.list_projects','arguments':{}})
    assert len(runtime.list_jobs(actor))==before+1
    assert runtime.native.call('invoke',name='list_projects',principal=actor.client_id)

def test_native_grep_pages_retained_result_once_and_owner(gateway):
    runtime,actor,_=gateway;count=[]
    def handler(context,args):
        count.append(1)
        return {'rows':[{'message':f'error-{i}','detail':'context'} for i in range(7)]}
    runtime._handlers['list_projects']=handler
    options={'text':'error-','ignore_case':True,'limit':2,'context_lines':1}
    page=call(runtime,actor,'cy_tools_call',{'name':'project.list_projects','arguments':{},'grep':options})
    uri=page['resource']['uri'];matches=list(page['matches'])
    assert matches and matches[0]['before'] and matches[0]['after']
    while not page['complete']:
        page=call(runtime,actor,'cy_resources_grep',{**options,'uri':uri,'cursor':page['nextCursor']})
        matches.extend(page['matches'])
    assert len(matches)==7 and len(count)==1
    other=runtime.authenticate(runtime.create_client('other',[])['token'])
    initialize(runtime,other)
    denied=rpc(runtime,other,'tools/call',{'name':'cy_resources_grep','arguments':{**options,'uri':uri}})
    assert 'error' in denied or denied['result'].get('isError')
    invalid=rpc(runtime,actor,'tools/call',{'name':'cy_tools_call','arguments':{'name':'project.list_projects','arguments':{},'grep':{'text':''}}})
    assert 'error' in invalid or invalid['result'].get('isError')
    assert len(count)==1

def test_documentation_is_lazy_and_readable(gateway,tmp_path):
    runtime,actor,_=gateway
    indexed={d['id']:d for d in call(runtime,actor,'cy_tools_search',{'view':'documentation'})['documentation']}
    assert indexed['ai-guide']['readable'] and indexed['manual-text']['readable']
    assert not indexed['manual']['readable'] and indexed['manual']['format']=='cydoc'
    filtered=call(runtime,actor,'cy_tools_search',{'view':'documentation','kind':'ai'})
    assert [d['id'] for d in filtered['documentation']]==['ai-guide']
    assert call(runtime,actor,'cy_resources_read',{'uri':indexed['ai-guide']['uri']})
    file=tmp_path/'lazy.md';file.write_text('Loaded on demand','utf-8')
    runtime.native.call('resourceFile',uri='cydec://documentation/lazy',path=str(file),mimeType='text/markdown')
    file.unlink()
    assert call(runtime,actor,'cy_tools_search',{'view':'documentation'})['documentation']
    with pytest.raises(CyToolError):runtime.native.call('read',uri='cydec://documentation/lazy',principal=actor.client_id)

def test_code_chain_reuses_application_policies_and_cancellation(gateway):
    runtime,actor,code=gateway
    if not code:
        opened=call(runtime,actor,'cy_tools_call',{'name':'project.open_file','arguments':{'path':str(APP/'tests/fixtures/shaders/lit_frag.spv')}})
        project_id=opened['projectId']
        assert call(runtime,actor,'cy_tools_call',{'name':'project.project_info','arguments':{'projectId':project_id}})
        call(runtime,actor,'cy_tools_call',{'name':'project.set_notes','arguments':{'projectId':project_id,'text':'Sequential chain verified'}})
        assert service.project_for(project_id).annotations()['notes']=='Sequential chain verified'
        result=rpc(runtime,actor,'tools/call',{'name':'cy_tools_execute','arguments':{'code':'return 1;'}})
        assert 'error' in result or result['result'].get('isError')
        return
    script="""
      const p=await tools.call('project.open_file',{path:input.path});
      const info=await tools.call('project.project_info',{projectId:p.projectId});
      await tools.call('project.set_notes',{projectId:p.projectId,text:'Code Mode verified'});
      return {id:p.projectId,name:info.name};
    """
    out=call(runtime,actor,'cy_tools_execute',{'code':script,'input':{'path':str(APP/'tests/fixtures/shaders/lit_frag.spv')}})
    assert out['calls']==3 and service.project_for(out['result']['id']).annotations()['notes']=='Code Mode verified'
    failed=rpc(runtime,actor,'tools/call',{'name':'cy_tools_execute','arguments':{'code':"await tools.call('project.set_notes',{projectId:input.id,text:'Completed before error'});throw new Error('later script failure');",'input':{'id':out['result']['id']}}})
    assert 'error' in failed or failed['result'].get('isError')
    assert service.project_for(out['result']['id']).annotations()['notes']=='Completed before error'
    assert sum(j['operationId']=='set_notes' for j in runtime.list_jobs(actor))==2
    restricted=runtime.authenticate(runtime.create_client('restricted',[])['token'])
    initialize(runtime,restricted)
    denied=rpc(runtime,restricted,'tools/call',{'name':'cy_tools_execute','arguments':{'code':script,'input':{'path':str(APP/'tests/fixtures/shaders/lit_frag.spv')}}})
    assert 'error' in denied or denied['result'].get('isError')
    assert call(runtime,actor,'cy_tools_execute',{'code':"return [typeof process,typeof require,typeof fetch];"})['result']==['undefined']*3
    entered=threading.Event()
    def slow(context,args):entered.set();context.cancellation.sleep(10);return {}
    runtime._handlers['list_projects']=slow
    with ThreadPoolExecutor(1) as pool:
        running=pool.submit(rpc,runtime,actor,'tools/call',{'name':'cy_tools_execute','arguments':{'code':"return await tools.call('project.list_projects',{});"}},'cancel-code')
        assert entered.wait(3)
        runtime.native.call('mcp',compact=True,principal=actor.client_id,scope='gateway-test',request={'jsonrpc':'2.0','method':'notifications/cancelled','params':{'requestId':'cancel-code'}})
        assert 'Cancelled' in json.dumps(running.result(5))

def test_parallel_vms_and_grep(gateway):
    runtime,actor,code=gateway
    def execute(i):
        return call(runtime,actor,'cy_tools_execute',{'code':"await tools.call('project.list_projects',{});return input;",'input':{'id':i}}) if code else call(runtime,actor,'cy_tools_call',{'name':'project.list_projects','arguments':{},'grep':{'text':'projects','limit':1}})
    with ThreadPoolExecutor(4) as pool:outputs=list(pool.map(execute,range(8)))
    if code:assert sorted(o['result']['id'] for o in outputs)==list(range(8))
    else:assert len({o['resource']['uri'] for o in outputs})==8

def test_gateway_through_real_api_provider(gateway,tmp_path,monkeypatch):
    from test_cymcp_integration import provider,configure_provider
    runtime,actor,code=gateway
    opened=call(runtime,actor,'cy_tools_call',{'name':'project.open_file','arguments':{'path':str(APP/'tests/fixtures/shaders/lit_frag.spv')}})
    project_id=opened['projectId']
    with provider(project_id) as (url,_,__,requests):
        configure_provider(monkeypatch,tmp_path,url)
        session=runtime.create_session(actor,temporary=False)['sessionId']
        submitted=runtime.submit(actor,session,'assistant_send',{'text':'change-notes code-chain','projectId':project_id})
        job=runtime.wait(actor,submitted['jobId'],30)
        assert job['state']=='Completed',job.get('error')
        assert service.project_for(project_id).annotations()['notes']=='SDK business mutation verified'
        names={t['function']['name'] for t in requests[0]['tools']}
        assert len(names)==(6 if code else 5) and ('cy_tools_execute' in names)==code

def test_documentation_formats_pagination_and_opt_out(tmp_path):
    formats=['cydoc','markdown','html','pdf','openapi','custom']
    entries=[{'id':f'guide-{i:02}','title':'Guide '+str(i),'uri':'https://example.com/manual/'+str(i),'format':formats[i%6]} for i in range(25)]
    n=Native(lambda r:{'allowed':True},directory=tmp_path/'configured',options={'documentation':True,'documentationEntries':entries})
    def request(method,params):
        return n.call('mcp',compact=True,request={'jsonrpc':'2.0','id':uuid.uuid4().hex,'method':method,'params':params})
    try:
        request('initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'documentation-test','version':'1'}})
        def search(args):
            result=request('tools/call',{'name':'cy_tools_search','arguments':args})['result']
            assert not result.get('isError'),result
            return result.get('structuredContent') or json.loads(result['content'][0]['text'])
        first=search({'view':'documentation'});second=search({'view':'documentation','cursor':first['nextCursor']})
        assert first['total_documents']==25 and len(first['documentation'])==20 and len(second['documentation'])==5
        assert {d['format'] for d in first['documentation']}==set(formats)
        assert all(not d['readable'] for d in first['documentation'])
    finally:n.close()
    n=Native(directory=tmp_path/'disabled')
    try:
        request('initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'disabled-test','version':'1'}})
        tools=request('tools/list',{})['result']['tools']
        assert 'documentation' not in json.dumps(next(t for t in tools if t['name']=='cy_tools_search')['inputSchema'])
    finally:n.close()

def test_optional_build_capabilities(tmp_path):
    n=Native(directory=tmp_path/'probe')
    try:info=n.call('info')
    finally:n.close()
    if 'CodeMode' not in info['modules']:
        with pytest.raises(CyToolError,match='CYMCP_BUILD_CODE_MODE'):
            Native(directory=tmp_path/'disabled-code',options={'codeMode':True})
    if not info['insight']:
        with pytest.raises(CyToolError,match='CYMCP_ENABLE_INSIGHT'):
            Native(directory=tmp_path/'disabled-insight',options={'insightTrace':str(tmp_path/'trace.cytrace')})

def test_trace_session_is_shared_and_private(tmp_path):
    probe=Native(directory=tmp_path/'probe')
    try:enabled=probe.call('info')['insight']
    finally:probe.close()
    if not enabled:pytest.skip('Requires the instrumented build')
    path=tmp_path/'shared.cytrace';canary='private-canary-080'
    options={'insightTrace':str(path),'codeMode':True,'documentation':True,'documentationEntries':[{'id':'private','title':'Guide','uri':'https://example.com/'+canary}]}
    a=Native(lambda r:{'allowed':True} if r['type']=='authorize' else {'value':canary},directory=tmp_path/'a',options=options)
    b=Native(directory=tmp_path/'b',options=options)
    try:
        with pytest.raises(CyToolError,match='different trace'):
            Native(directory=tmp_path/'conflict',options={**options,'insightTrace':str(tmp_path/'other.cytrace')})
        a.call('register',operation={'name':'trace_fixture','description':'Fixture','inputSchema':{'type':'object'},'outputSchema':{'type':'object'}})
        request={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'trace-test','version':'1'}}}
        a.call('mcp',compact=True,request=request)
        script="return await tools.call('project.trace_fixture',{text:input});"
        executed=a.call('mcp',compact=True,request={'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':'cy_tools_execute','arguments':{'code':script,'input':canary}}})
        assert not executed['result'].get('isError'),executed
        a.close()
        assert b.call('info')['version']=='0.8.0' # Session must survive another handle closing.
    finally:a.close();b.close()
    capture=path.read_bytes()
    assert capture and canary.encode() not in capture
    assert script.encode() not in capture and b'trace_fixture' not in capture
    assert b'CyDecompilator/Dispatch' in capture
