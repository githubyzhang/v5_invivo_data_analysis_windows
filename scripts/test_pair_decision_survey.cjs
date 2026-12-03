// Isolated JavaScript/DOM-contract tests. No browser, network, or user storage.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'..'),folder=path.join(root,'results/extra4/pair-decisions01');
const html=fs.readFileSync(path.join(folder,'index.html'),'utf8');
const script=html.match(/<script>([\s\S]*)<\/script>/)[1];
function harness(storage=new Map(),denyStorage=false){
 const elements=new Map(),listeners={},alerts=[],downloads=[];let payload;
 const el=id=>{if(!elements.has(id))elements.set(id,{id,value:'',checked:false,innerHTML:'',textContent:'',dataset:{},classList:{toggle(){}},addEventListener(type,fn){this[type]=fn;},click(){}});return elements.get(id);};
 const ctx={console,Blob,setTimeout:fn=>fn(),Date,confirm:()=>true,alert:x=>alerts.push(x),location:{hash:''},localStorage:{getItem:k=>{if(denyStorage)throw Error('disabled');return storage.get(k)||null;},setItem:(k,v)=>{if(denyStorage)throw Error('disabled');storage.set(k,v);}},URL:{createObjectURL:b=>{payload=b;return 'blob:test';},revokeObjectURL(){}},document:{getElementById:el,querySelector:el,addEventListener:(type,fn)=>{(listeners[type]??=[]).push(fn);},createElement:()=>({click(){downloads.push(this.download);}})},window:{addEventListener(){}}};
 vm.createContext(ctx);vm.runInContext(script,ctx);
 return {api:ctx.window.SurveyTest,el,alerts,storage,downloads,blob:()=>payload,emit(type,target){for(const fn of listeners[type]||[])fn({target});}};
}
(async()=>{
 const h=harness(),a=h.api,d=a.DATA;assert.equal(d.pairs.length,113);assert.equal(d.units.length,133);
 assert.equal((h.el('pairs').innerHTML.match(/class="card pair"/g)||[]).length,113);
 assert.equal((h.el('unitList').innerHTML.match(/class="card unit"/g)||[]).length,133);
 assert.ok(Object.values(a.payload().pairs).every(r=>r.decision==='pending'));
 assert.ok(Object.values(a.payload().units).every(r=>r.decision==='pending'));
 const first=d.pairs[0];h.emit('click',{dataset:{agree:first.id}});assert.equal(a.payload().pairs[first.id].decision,first.category);
 const u=d.units.find(x=>x.current==='hold_deferred');h.emit('change',{dataset:{group:'units',id:u.id,field:'decision'},value:'accept_putative'});
 assert.ok(a.payload().warnings.some(x=>x.includes('New acceptance')));
 const note='Quotes " and <script> & Unicode 🐟';h.emit('input',{dataset:{group:'pairs',id:first.id,field:'notes'},value:note});
 h.el('export').onclick();assert.equal(h.downloads.length,1);const downloaded=JSON.parse(await h.blob().text());
 assert.equal(downloaded.pairs[first.id].notes,note);assert.equal(downloaded.adoption_status,'not_applied_requires_reconciliation');
 assert.equal(a.validate(downloaded).pairs[first.id].notes,note);
 const restored=harness(h.storage);assert.equal(restored.api.payload().pairs[first.id].notes,note);
 assert.ok(restored.el('pairs').innerHTML.includes('&lt;script&gt;'));
 const load=harness();await load.el('importFile').onchange({target:{files:[{text:async()=>JSON.stringify(downloaded)}],value:'file'}});
 assert.equal(load.api.payload().pairs[first.id].notes,note);
 for(const mutate of [x=>x.report_id='wrong',x=>delete x.pairs[first.id],x=>x.pairs[first.id].decision='merge_immediately',x=>x.units[u.id].notes=12,x=>x.units.unknown={decision:'pending',notes:''}]){
  const bad=JSON.parse(JSON.stringify(downloaded));mutate(bad);assert.throws(()=>a.validate(bad));
 }
 const before=JSON.stringify(load.api.payload().pairs);
 await load.el('importFile').onchange({target:{files:[{text:async()=>'{bad json'}],value:'file'}});
 assert.equal(load.alerts.length,1);assert.equal(JSON.stringify(load.api.payload().pairs),before);
 const s=a.blank();for(const key of ['0:0/1','0:1/2'])s.pairs[d.pairs.find(p=>p.key===key).id].decision='merge_preference';
 s.pairs[d.pairs.find(p=>p.key==='0:0/2').id].decision='separate';assert.ok(a.conflicts(s).some(x=>x.startsWith('Conflict:')));
 const noStorage=harness(new Map(),true);noStorage.emit('click',{dataset:{agree:first.id}});assert.ok(noStorage.el('storage').textContent.includes('unavailable'));noStorage.el('export').onclick();assert.equal(noStorage.downloads.length,1);
 console.log(JSON.stringify({status:'passed',rendered_pairs:113,rendered_units:133,tests:['blank defaults','explicit recommendation button','unit decision independence','new acceptance warning','JSON export/import round trip','browser draft restore','invalid report/identity/enum/type rejection','malformed import preserves draft','merge-chain conflict','HTML escaping','storage-denied export fallback'],scope:'isolated JavaScript and DOM-contract tests; no browser rendering/download integration claim'},null,2));
})().catch(e=>{console.error(e);process.exitCode=1;});
