"""Start a real receiver process, exchange A2A requests, save redacted evidence."""
import asyncio,base64,json,os,pathlib,secrets,socket,subprocess,sys,time,uuid
import httpx
from a2a.client import A2AClient,A2ACardResolver
from a2a.types import SendMessageRequest,GetTaskRequest
from jos_core import ledger
BASE=pathlib.Path(__file__).resolve().parent

async def verify(out):
    out.mkdir(parents=True,exist_ok=True)
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    token=secrets.token_urlsafe(32);env=dict(os.environ,JOS_DEMO_TOKEN=token)
    log=(out/'server.log').open('w')
    proc=subprocess.Popen([sys.executable,str(BASE/'server.py'),'--port',str(port),'--runs',str(out/'runs')],env=env,stdout=log,stderr=log)
    url=f'http://127.0.0.1:{port}'
    try:
        async with httpx.AsyncClient(timeout=15,trust_env=False) as http:
            for _ in range(100):
                try:
                    r=await http.get(url+'/.well-known/agent-card.json')
                    if r.status_code==200:break
                except httpx.TransportError:pass
                if proc.poll() is not None:raise RuntimeError('Receiver exited: '+(out/'server.log').read_text())
                await asyncio.sleep(.1)
            else:raise RuntimeError('Receiver did not start')
            card=await A2ACardResolver(httpx_client=http,base_url=url).get_agent_card()
            assert card.protocol_version=='0.3.0'
            client=A2AClient(httpx_client=http,agent_card=card)
            raw=(BASE/'hello.jos').read_bytes()
            body={'jsonrpc':'2.0','id':'send-1','method':'message/send','params':{'message':{'kind':'message','role':'user','messageId':str(uuid.uuid4()),'parts':[{'kind':'file','file':{'name':'hello.jos','mimeType':'application/vnd.jos+json','bytes':base64.b64encode(raw).decode()}}]},'configuration':{'blocking':True}}}
            unauthorized=await http.post(url+'/',json=body);assert unauthorized.status_code==401
            http.headers['authorization']='Bearer '+token
            before=time.perf_counter()
            sent=await client.send_message(SendMessageRequest.model_validate(body))
            response=sent.model_dump(mode='json',by_alias=True,exclude_none=True)
            assert 'result' in response,response
            task=response['result'];assert task['status']['state']=='completed',task
            receipt=task['artifacts'][0]['parts'][0]['data']
            assert receipt['result']['output']['stdout']=='JOS_A2A_OK\n'
            assert receipt['result']['ok'] and ledger.verify(receipt['ledger'])['ok']
            fetched=await client.get_task(GetTaskRequest.model_validate({'jsonrpc':'2.0','id':'get-1','method':'tasks/get','params':{'id':task['id']}}))
            got=fetched.model_dump(mode='json',by_alias=True,exclude_none=True)
            assert got['result']['id']==task['id']
            negatives=[]
            for name,mime,content in [('wrong-mime','text/plain',raw),('invalid-document','application/vnd.jos+json',b'{"no":"jos"}'),('unauthorized-document','application/vnd.jos+json',raw.replace(b'JOS_A2A_OK',b'OTHER'))]:
                bad=json.loads(json.dumps(body));bad['id']=name;bad['params']['message']['messageId']=str(uuid.uuid4());f=bad['params']['message']['parts'][0]['file'];f['mimeType']=mime;f['bytes']=base64.b64encode(content).decode()
                r=await http.post(url+'/',json=bad);payload=r.json();assert 'error' in payload,payload
                negatives.append({'test':name,'response':payload})
            evidence={'passed':True,'protocol':'A2A 0.3.0 JSON-RPC','a2a_sdk':'0.3.26','jos_core':'2.1.1','scope':'real loopback HTTP between separate client and receiver processes; not a production hub deployment','agent_card':card.model_dump(mode='json',by_alias=True,exclude_none=True),'request':body,'response':response,'retrieved':got,'unauthenticated_status':unauthorized.status_code,'negative_cases':negatives,'exchange_and_negative_checks_ms':round((time.perf_counter()-before)*1000,2)}
            (out/'a2a-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
            print(json.dumps({'passed':True,'task_id':task['id'],'run_id':receipt['result']['run_id'],'output':receipt['result']['output']['stdout'],'kernel_duration_ms':receipt['result']['duration_ms'],'evidence':str(out/'a2a-evidence.json')}))
    finally:
        proc.terminate()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        log.close()

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args()
    asyncio.run(verify(a.out.resolve()))
