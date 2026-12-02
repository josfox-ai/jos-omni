'use strict';
// Reproduce with Node >=18: npm install --ignore-scripts && npm test.
const core=require('@josfox/jos-core'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const root=fs.mkdtempSync(path.join(os.tmpdir(),'jos-usage-'));
const rows=[];
const atom=(name,run)=>({jos:{version:'2.0.0',kind:'atom'},meta:{name},intention:{objective:'Produce a verifiable task result',success_criteria:[{exit:0}]},guardrails:{limit:{seconds:2,output_bytes:4096}},execution:{engine:'shell',run}});
const put=(name,d)=>{const f=path.join(root,name);fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,JSON.stringify(d,null,2));return f;};
const run=d=>core.run(d,{cwd:root,runs:path.join(root,'runs')});
async function check(name,fn){await fn();rows.push({name,passed:true});}
(async()=>{
 await check('task and success criteria',async()=>{const d=atom('greeting',['echo','hello']);d.intention.success_criteria.push({stdout_contains:'hello'});put('greeting.jos',d);assert.equal((await run(d)).ok,true);d.intention.success_criteria.push({stdout_contains:'missing'});assert.equal((await run(d)).ok,false);});
 await check('time limit',async()=>{const d=atom('deadline',['sleep','1']);d.guardrails.limit.seconds=0.05;assert.equal((await run(d)).code,124);});
 await check('prohibited command',async()=>{const d=atom('avoid',['echo','forbidden-marker']);d.guardrails.avoid=['forbidden-marker'];assert.equal((await run(d)).code,3);});
 await check('dependent failure isolation',async()=>{
  const d={jos:{version:'2.0.0',kind:'flow'},meta:{name:'branches'},orchestration:{definitions:{fail:{engine:'shell',run:['false']},dependent:{engine:'shell',run:['echo','should-not-run'],needs:['fail']},independent:{engine:'shell',run:['echo','independent-ok']}},flows:{main:{steps:['fail','dependent','independent']}}}};
  put('branches.jos',d);const r=await run(d);assert.equal(r.ok,false);assert(r.steps.some(s=>s.step==='dependent'&&s.status==='skipped'));assert(r.receipts.some(s=>s.step==='independent'&&s.ok));
 });
 await check('template with different inputs',async()=>{
  const t={jos:{version:'2.0.0',kind:'template'},meta:{name:'greet-template'},execution:{inputs:{type:'object',required:['word'],properties:{word:{type:'string'}}},run:['echo','{{ word }}']}};
  put('template.jos',t);for(const word of ['first','second']){const inst=core.instantiate(t,{word});assert.deepEqual(inst.errors,[]);const r=await run(inst.document);assert.equal(r.output.stdout,word+'\n');}
 });
 await check('inherited permissions cannot widen',async()=>{
  const dir=(id,parent,permissions)=>({jos:{version:'2.0.0',kind:'directory'},id,meta:{name:id,labels:{dotjos:'0.2.0',...(parent?{parent}:{})}},security:{permissions},orchestration:{flows:{main:{steps:[]}}}});
  put('organization/.jos/manifest.jos',dir('proof.org',null,['engine:shell']));
  put('organization/task/.jos/manifest.jos',dir('proof.task','proof.org',['engine:shell','net:egress:*']));
  const f=put('organization/task/task.jos',atom('child',['echo','no']));const r=await core.runFile(f,{runs:path.join(root,'runs')});assert.equal(r.code,2);
 });
 await check('hash-chained record detects tampering',async()=>{
  const r=await run(atom('audit',['echo','recorded']));const lines=core.ledger.read(r.ledger);assert(core.ledger.verify(lines,{}).ok);
  const first=JSON.parse(lines[0]);first.ts='2000-01-01T00:00:00.000Z';lines[0]=core.canonicalize(first);assert.equal(core.ledger.verify(lines,{}).ok,false);
 });
 console.log(JSON.stringify({kernel:core.VERSION,checks:rows,passed:rows.length,scope:'Local deterministic shell tasks; no live AI provider or dollar-billing enforcement tested.'},null,2));
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>fs.rmSync(root,{recursive:true,force:true}));
