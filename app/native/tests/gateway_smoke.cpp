// Portable SDK contract check, with fixture handlers (not desktop/engine coverage).
#include <cymcp/resources.hpp>
#ifdef CYMCP_HAS_CODE_MODE
#include <cymcp/code_mode.hpp>
#endif
#include <atomic>
#include <future>
#include <iostream>

using namespace cymcp;
static void check(bool value){if(!value)throw std::runtime_error("Gateway contract failed");}
int main() {
    try {
        std::atomic<int> calls=0,reads=0;
        auto registry=std::make_shared<Registry>(Policy([](const CallContext& c,const std::string&,const Json&){return c.principal=="denied"?Decision::deny:Decision::allow;}));
        Operation list;list.name="project.list_projects";list.description="List retained application projects";
        list.handler=[](const Json&,const CallContext& c){c.cancellation.check();return Json{{"projects",{"fixture"}}};};registry->add(list);
        Operation logs;logs.name="workspace.logs";logs.description="Read workspace diagnostics";
        logs.handler=[&](const Json&,const CallContext& c){c.cancellation.check();++calls;return Json("before\nerror-one\nafter\nerror-two\ntail\nerror-three\n");};registry->add(logs);
        auto resources=std::make_shared<ResourceRegistry>(Policy::allow_all());
        Resource doc;doc.uri="cydec://documentation/ai";doc.name="Agent guide";doc.size=12;
        doc.read=[&](std::size_t off,std::size_t len,const CallContext&){++reads;return std::string("Guide sample").substr(off,len);};resources->add(doc);
        ToolGatewayOptions options;
        DocumentationLink ai;ai.id="ai-guide";ai.title="Guide";ai.uri=doc.uri;ai.kind="ai";ai.format="markdown";options.documentation={ai};
        auto tools=ToolGateway(registry,options,resources).tools();
        CallContext c;c.principal="portable-test";
        auto groups=tools->invoke("cy_tools_search",{{"view","categories"}},c);
        check(groups.at("total_functions")==2 && groups.at("total_categories")==2);
        check(tools->invoke("cy_tools_search",{{"category","workspace"}},c).at("tools").size()==1);
        check(tools->invoke("cy_tools_describe",{{"name",list.name}},c).at("inputSchema")==list.input_schema);
        check(tools->invoke("cy_tools_call",{{"name",list.name},{"arguments",Json::object()}},c).contains("projects"));
        auto index=tools->invoke("cy_tools_search",{{"view","documentation"}},c);
        check(index.at("documentation")[0].at("readable")==true && reads==0);
        tools->invoke("cy_resources_read",{{"uri",doc.uri}},c);check(reads>0);
        Json grep={{"text","error"},{"limit",1},{"context_lines",1}};
        auto page=tools->invoke("cy_tools_call",{{"name",logs.name},{"arguments",Json::object()},{"grep",grep}},c);
        auto uri=page.at("resource").at("uri");std::size_t count=page.at("matches").size();
        check(!page.at("matches")[0].at("before").empty());
        while(!page.at("complete").get<bool>()) {
            auto query=grep;query["uri"]=uri;query["cursor"]=page.at("nextCursor");
            page=tools->invoke("cy_resources_grep",query,c);count+=page.at("matches").size();
        }
        check(count==3 && calls==1);
        CallContext other;other.principal="another";
        bool denied=false;try{tools->invoke("cy_resources_read",{{"uri",uri}},other);}catch(const Error&){denied=true;}check(denied);
#ifdef CYMCP_HAS_CODE_MODE
        CodeModeOptions co;co.gateway=options;
        auto code=CodeModeGateway(registry,co,resources);
        auto result=code.execute("const a=await tools.call('project.list_projects',{});const b=await tools.call('workspace.logs',{}, {grep:{text:'error',limit:1}});return {projects:a.projects,matches:b.matches.length};",Json::object(),c);
        check(result.at("calls")==2 && result.at("result").at("matches")==1);
        CallContext blocked;blocked.principal="denied";denied=false;
        try{code.execute("return await tools.call('project.list_projects',{});",Json::object(),blocked);}catch(const Error&){denied=true;}check(denied);
        std::vector<std::future<Json>> concurrent;
        for(int i=0;i<4;++i)concurrent.push_back(std::async(std::launch::async,[&,i]{return code.execute("await tools.call('project.list_projects',{});return input;",i,c);}));
        for(int i=0;i<4;++i)check(concurrent[i].get().at("result")==i);
#endif
        std::cout<<"Gateway contract passed ("<<version<<")\n";return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
