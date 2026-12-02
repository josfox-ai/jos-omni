"""Loopback-only A2A 0.3 reference: authenticated execution of one allowed .jos.

This is a demonstration, not a multi-tenant hub or arbitrary code runner.
"""
import asyncio, base64, hmac, os, pathlib
import jos_core
from a2a.server.apps import A2AStarletteApplication
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import (AgentCard, AgentCapabilities, AgentSkill, DataPart, Part,
                      FilePart, FileWithBytes, HTTPAuthSecurityScheme, SecurityScheme,
                      InvalidParamsError, TaskNotCancelableError)
from a2a.utils import new_task
from a2a.utils.errors import ServerError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

BASE=pathlib.Path(__file__).resolve().parent
MIME='application/vnd.jos+json'
ALLOWED=jos_core.artifact_id(jos_core.load_file(str(BASE/'hello.jos')))

class Executor(AgentExecutor):
    def __init__(self, runs): self.runs=runs
    async def execute(self, context:RequestContext, event_queue:EventQueue):
        parts=context.message.parts
        if len(parts)!=1 or not isinstance(parts[0].root,FilePart):
            raise ServerError(error=InvalidParamsError(message='Exactly one inline .jos file is required'))
        file=parts[0].root.file
        if not isinstance(file,FileWithBytes) or file.mime_type!=MIME:
            raise ServerError(error=InvalidParamsError(message='Expected inline application/vnd.jos+json'))
        try:
            raw=base64.b64decode(file.bytes,validate=True)
            if len(raw)>65536: raise ValueError('Document too large')
            doc=jos_core.parse_text(raw)
            validation=jos_core.validate(doc)
            if not validation['valid']: raise ValueError('Invalid JOS document')
            if jos_core.artifact_id(doc)!=ALLOWED: raise ValueError('Document is not authorized by this demo')
        except Exception as e:
            raise ServerError(error=InvalidParamsError(message=str(e))) from e
        task=context.current_task or new_task(context.message)
        if context.current_task is None: await event_queue.enqueue_event(task)
        updater=TaskUpdater(event_queue,task.id,task.context_id)
        await updater.start_work()
        result=await asyncio.to_thread(jos_core.run,doc,cwd=str(BASE),runs=str(self.runs))
        from jos_core import ledger
        # Return verifiable records, but not the server's filesystem paths.
        lines=pathlib.Path(result['ledger']).read_text().splitlines()
        verification=ledger.verify(lines)
        public={k:result[k] for k in ['ok','code','run_id','artifact','receipts','output','duration_ms']}
        await updater.add_artifact([Part(root=DataPart(data={'result':public,'ledger':lines,'ledger_verification':verification}))],name='jos-execution-receipt')
        if result['ok']: await updater.complete()
        else: await updater.failed()
    async def cancel(self,context:RequestContext,event_queue:EventQueue):
        raise ServerError(error=TaskNotCancelableError())

def build(port,token,runs):
    card=AgentCard(name='JOS A2A reference receiver',description='Execute the explicitly allowed .jos demonstration and return its receipt.',url=f'http://127.0.0.1:{port}/',version='0.1.0',protocol_version='0.3.0',capabilities=AgentCapabilities(streaming=False,push_notifications=False),default_input_modes=[MIME],default_output_modes=['application/json'],skills=[AgentSkill(id='jos-hello',name='JOS task handoff',description='Run the allowed hello.jos task.',tags=['jos','task-contract'],input_modes=[MIME],output_modes=['application/json'])],security_schemes={'demoBearer':SecurityScheme(root=HTTPAuthSecurityScheme(scheme='bearer'))},security=[{'demoBearer':[]}])
    handler=DefaultRequestHandler(agent_executor=Executor(runs),task_store=InMemoryTaskStore())
    app=A2AStarletteApplication(agent_card=card,http_handler=handler,max_content_length=100000).build()
    class Auth(BaseHTTPMiddleware):
        async def dispatch(self,request,call_next):
            if request.url.path not in ['/.well-known/agent-card.json','/.well-known/agent.json']:
                if not hmac.compare_digest(request.headers.get('authorization',''),'Bearer '+token):
                    return JSONResponse({'error':'unauthorized'},status_code=401)
            return await call_next(request)
    app.add_middleware(Auth)
    return app

if __name__=='__main__':
    import argparse,uvicorn
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--runs',type=pathlib.Path,required=True);a=p.parse_args()
    token=os.environ.get('JOS_DEMO_TOKEN')
    if not token or len(token)<32:raise SystemExit('Set JOS_DEMO_TOKEN to a random value of at least 32 characters')
    a.runs.mkdir(parents=True,exist_ok=True)
    uvicorn.run(build(a.port,token,a.runs),host='127.0.0.1',port=a.port,log_level='warning')
