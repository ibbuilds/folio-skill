const {test}=require('node:test');const assert=require('node:assert/strict');const http=require('node:http');const fs=require('node:fs/promises');const os=require('node:os');const path=require('node:path');
const {run,validate}=require('../scripts/browser_audit.cjs');
test('reject remote audit and outcome-free scenarios',()=>{assert.throws(()=>validate({url:'https://example.com',outDir:'qa'}),/Remote/);assert.throws(()=>validate({url:'http://localhost',outDir:'qa',scenarios:[{steps:[{action:'click',selector:'button'}]}]}),/outcome/);});
test('browser detects seeded defects and passes healthy page',{timeout:120000},async()=>{
 const fontPath=process.env.FOLIO_SKILL_TEST_FONT || process.env.DESIGN_KIT_TEST_FONT;const font=fontPath?await fs.readFile(fontPath):null;
 const html=(bad)=>`<!doctype html><html lang="en"><head><title>Audit fixture</title><style>${font?'@font-face{font-family:FixtureFont;src:url(/fixture-font)}':''}body{margin:0;font-family:Arial}main{padding:${bad?13:16}px}button{padding:8px 16px;background:rgb(0,101,182);color:${bad?'rgb(0,102,183)':'white'}}h1{font-family:${font?'FixtureFont':'Arial'}} .wide{width:${bad?1800:100}px}</style></head><body><main><h1>Fixture</h1><div class="wide">Content</div><button onclick="${bad?'':'document.querySelector(\'#result\').hidden=false'}">Open</button><p id="result" hidden>Ready</p>${bad?'<img src="/missing.png" alt="Missing asset">':''}</main></body></html>`;
 const server=http.createServer((req,res)=>{if(req.url==='/fixture-font' && font){res.setHeader('Content-Type','font/ttf');res.end(font);return;}if(req.url==='/missing.png'){res.writeHead(404);res.end();return;}res.setHeader('Content-Type','text/html');res.end(html(req.url.startsWith('/bad')));});await new Promise(r=>server.listen(0,'127.0.0.1',r));const folder=await fs.mkdtemp(path.join(os.tmpdir(),'folio-skill-eval-'));
 try{const base={url:`http://127.0.0.1:${server.address().port}/good`,outDir:path.join(folder,'good'),viewports:[390,1440],requiredFonts:font?['FixtureFont']:[],spacing:{base:4,selectors:['main','button']},contrast:[{selector:'button',minRatio:4.5}],assertions:[{selector:'h1',property:'font-family',includes:font?'FixtureFont':'Arial'},{selector:'button',property:'background-color',equals:'rgb(0, 101, 182)'}],scenarios:[{name:'keyboard',steps:[{action:'press',selector:'body',key:'Tab'},{action:'focused',selector:'button'}]},{name:'open',steps:[{action:'click',selector:'button'},{action:'visible',selector:'#result'}]}]};
 const good=await run(base);assert.equal(good.status,'pass-scoped-checks',JSON.stringify(good.findings));assert.equal(good.captures.length,2);assert.ok(good.unverified.includes('visual/reference fidelity'));await fs.access(path.join(folder,'good','viewport-390.png'));await fs.access(path.join(folder,'good','reduced-motion-390.png'));assert.equal(good.unverified.some(x=>x.includes('axePath absent')),true);
 const bad=await run({...base,url:base.url.replace('/good','/bad'),outDir:path.join(folder,'bad'),requiredFonts:['Missing Brand Font'],assertions:[{selector:'button',property:'background-color',equals:'rgb(255, 0, 0)'},{selector:'.absent',property:'color',includes:'rgb'}]});
 for(const kind of ['overflow','spacing','font','css','image','interaction','contrast'])assert.ok(bad.findings.some(f=>f.kind===kind),`Did not detect ${kind}`);assert.equal(bad.status,'fail');
 console.log('Browser fixture evidence:',folder);
 }finally{await new Promise(r=>server.close(r));}
});

test('reject empty viewport coverage rather than reporting a vacuous pass',()=>{for(const viewports of [[],{},null])assert.throws(()=>validate({url:'http://localhost',outDir:'qa',viewports}),/viewport/);});


test('delayed text, attribute, focus and URL outcomes settle before evaluation',{timeout:30000},async()=>{
 const html=`<!doctype html><html lang="en"><title>Async fixture</title><body>
 <button id="start" onclick="setTimeout(()=>document.querySelector('#result').textContent='Ready',300);setTimeout(()=>document.querySelector('#result').setAttribute('data-state','done'),600);setTimeout(()=>document.querySelector('#target').focus(),900);setTimeout(()=>history.pushState({},'', '#complete'),1200)">Start</button>
 <p id="result">Waiting</p><button id="target">Target</button></body></html>`;
 const server=http.createServer((req,res)=>{res.setHeader('Content-Type','text/html');res.end(html);});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const outDir=await fs.mkdtemp(path.join(os.tmpdir(),'folio-skill-async-'));
 try {
  const result=await run({url:`http://127.0.0.1:${server.address().port}`,outDir,viewports:[390],scenarios:[{name:'async outcomes',steps:[
   {action:'click',selector:'#start'},{action:'text',selector:'#result',value:'Ready'},
   {action:'attribute',selector:'#result',name:'data-state',value:'done'},
   {action:'focused',selector:'#target'},{action:'url',value:'#complete'}
  ]}]});
  assert.equal(result.status,'pass-scoped-checks',JSON.stringify(result.findings));
 }finally{await new Promise(r=>server.close(r));}
});


test('checks layout and assets after interaction and in reduced motion',{timeout:30000},async()=>{
 const html=`<!doctype html><html lang="en"><title>State fixture</title><style>
 body{margin:0}img{width:32px;height:32px}@media(prefers-reduced-motion:reduce){.motion{width:1600px}}
 </style><body><button id="open" onclick="document.querySelector('#panel').hidden=false">Open</button>
 <div class="motion">Motion</div><div id="panel" hidden style="width:1600px"><img src="/missing.png" alt="Broken state image"></div></body></html>`;
 const server=http.createServer((req,res)=>{if(req.url==='/missing.png'){res.writeHead(404);res.end();return;}res.setHeader('Content-Type','text/html');res.end(html);});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const outDir=await fs.mkdtemp(path.join(os.tmpdir(),'folio-skill-states-'));
 try {
  const result=await run({url:`http://127.0.0.1:${server.address().port}`,outDir,viewports:[390],scenarios:[{name:'open panel',steps:[{action:'click',selector:'#open'},{action:'visible',selector:'#panel'}]}]});
  assert.equal(result.findings.some(f=>f.kind==='overflow' && f.detail.state==='baseline'),false);
  assert.ok(result.findings.some(f=>f.kind==='overflow' && f.detail.state==='open panel'));
  assert.ok(result.findings.some(f=>f.kind==='image' && f.detail.state==='open panel'));
  assert.ok(result.findings.some(f=>f.kind==='overflow' && f.detail.state==='reduced-motion'));
  assert.equal(result.status,'fail');
  assert.deepEqual(result.stateCaptures.map(c=>c.state),['open panel','reduced-motion']);
  for(const capture of result.stateCaptures)await fs.access(capture.path);
 }finally{await new Promise(r=>server.close(r));}
});
