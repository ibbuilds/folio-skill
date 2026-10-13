/* Baseline browser evidence, not a visual-quality certification. */
const fs = require('node:fs/promises');
const path = require('node:path');
function validate(c) {
  const u = new URL(c.url);
  if (!['http:', 'https:'].includes(u.protocol)) throw Error('HTTP(S) preview required');
  if (!c.allowRemote && !['localhost','127.0.0.1','[::1]'].includes(u.hostname)) throw Error('Remote target requires explicit allowRemote authorization');
  if (!c.outDir) throw Error('outDir required');
  if (c.viewports !== undefined && (!Array.isArray(c.viewports) || c.viewports.length === 0)) throw Error('At least one viewport required');
  for (const w of c.viewports || []) if (!Number.isInteger(w) || w < 240 || w > 8000) throw Error('Invalid viewport width');
  for (const a of c.assertions || []) if (!a.selector || !a.property || (a.equals === undefined && a.includes === undefined)) throw Error('CSS assertion needs selector/property/equals or includes');
  for (const s of c.scenarios || []) {
    if (!s.steps?.some(x => ['visible','hidden','text','attribute','url','focused'].includes(x.action))) throw Error('Scenario needs an outcome assertion');
    for (const x of s.steps) if (!['click','fill','press','visible','hidden','text','attribute','url','focused'].includes(x.action)) throw Error('Unsupported scenario action');
  }
  if(c.spacing && (!(c.spacing.base > 0) || !c.spacing.selectors?.length)) throw Error('Spacing needs base and selectors');
}
async function waitForOutcome(check, message, timeout=3000) {
  const deadline=Date.now()+timeout;
  do {
    if(await check()) return;
    await new Promise(resolve=>setTimeout(resolve,50));
  } while(Date.now()<deadline);
  throw Error(message);
}
async function run(c) {
  validate(c);
  const {chromium} = require(c.playwrightModule || process.env.FOLIO_SKILL_PLAYWRIGHT || process.env.DESIGN_KIT_PLAYWRIGHT || 'playwright');
  const out = path.resolve(c.outDir); await fs.mkdir(out,{recursive:true});
  const browser = await chromium.launch({headless:true,channel:c.channel || process.env.FOLIO_SKILL_BROWSER_CHANNEL || process.env.DESIGN_KIT_BROWSER_CHANNEL || undefined});
  const report = {url:c.url,generatedAt:new Date().toISOString(),status:'unverified',findings:[],captures:[],stateCaptures:[],coverage:{viewports:c.viewports || [1440,1024,768,390,320],assertions:c.assertions || [],spacing:c.spacing || null,contrast:c.contrast || [],scenarios:(c.scenarios || []).map(s=>s.name)},unverified:['visual/reference fidelity','full accessibility including keyboard and screen reader','source-wide spacing/token compliance','actual glyph fallback','performance budgets and live backend persistence']};
  if(!c.axePath) report.unverified.push('automated axe accessibility audit (axePath absent)');
  if(!c.requiredFonts?.length) report.unverified.push('exact custom font loading (not configured)');
  if(!c.scenarios?.length) report.unverified.push('interaction outcomes (not configured)');
  if(!c.assertions?.length) report.unverified.push('brand CSS assertions (not configured)');
  const fail=(kind,width,detail)=>report.findings.push({kind,width,detail});
  async function settleAssets(page) {
    await page.evaluate(async timeout=>{
      let timer;
      try {
        await Promise.race([
          Promise.all([document.fonts.ready,...Array.from(document.images).map(i=>i.decode().catch(()=>{}))]),
          new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Asset readiness timed out')),timeout);})
        ]);
      } finally {clearTimeout(timer);}
    },c.timeout || 30000);
  }
  async function inspectLayout(page,width,state) {
    const issues=await page.evaluate(()=>{
      const issues=[];
      const visible=e=>!!(e.getClientRects().length && getComputedStyle(e).visibility!=='hidden' && getComputedStyle(e).display!=='none');
      if(document.documentElement.scrollWidth>innerWidth+1)issues.push({kind:'overflow',detail:{scrollWidth:document.documentElement.scrollWidth,viewport:innerWidth}});
      for(const i of document.images)if(visible(i)&&(!i.complete || i.naturalWidth===0))issues.push({kind:'image',detail:i.currentSrc || i.src});
      return issues;
    });
    for(const i of issues)fail(i.kind,width,{state,evidence:i.detail});
  }
  async function prepare(page,width) {
    const response=await page.goto(c.url,{waitUntil:'load',timeout:c.timeout || 30000});
    if(response && response.status()>=400) throw Error('Preview HTTP '+response.status());
    // Traverse lazy content with a bounded scroll; reset to the top before capture.
    await page.evaluate(async()=>{for(let y=0;y<Math.min(document.documentElement.scrollHeight,24000);y+=800){window.scrollTo(0,y);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));}window.scrollTo(0,0);});
    await settleAssets(page);
  }
  try {
    for(const width of report.coverage.viewports) {
      const ctx=await browser.newContext({viewport:{width,height:c.height || 1000},deviceScaleFactor:1});
      const page=await ctx.newPage();
      page.setDefaultTimeout(3000);
      page.on('pageerror',e=>fail('runtime',width,e.message));
      page.on('console',m=>{if(m.type()==='error')fail('console',width,m.text());});
      page.on('requestfailed',r=>fail('request',width,{url:r.url(),error:r.failure()?.errorText}));
      try {
        await prepare(page,width);
        await inspectLayout(page,width,'baseline');
        const evidence=await page.evaluate((cfg)=>{
          const issues=[];const visible=e=>!!(e.getClientRects().length && getComputedStyle(e).visibility!=='hidden' && getComputedStyle(e).display!=='none');
          for(const a of cfg.assertions || []) {
            const es=Array.from(document.querySelectorAll(a.selector));
            if(!es.length)issues.push({kind:'css',detail:'Missing selector '+a.selector});
            for(const e of es){const actual=getComputedStyle(e).getPropertyValue(a.property).trim();if((a.equals!==undefined && actual!==a.equals)||(a.includes!==undefined && !actual.includes(a.includes)))issues.push({kind:'css',detail:{selector:a.selector,property:a.property,actual,expected:a.equals ?? a.includes}});}
          }
          const rgb=v=>{const m=v.match(/^rgba?\(([^)]+)\)$/);if(!m)return null;const x=m[1].split(',').map(Number);return x.length===3 || x[3]===1 ? x.slice(0,3):null;};
          const lum=c=>c.map(v=>v/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[0.2126,0.7152,0.0722][i],0);
          for(const rule of cfg.contrast || []){const es=Array.from(document.querySelectorAll(rule.selector));if(!es.length)issues.push({kind:'contrast',detail:'Missing selector '+rule.selector});for(const e of es){if(!visible(e))continue;let bg=null,complex=false;for(let a=e;a;a=a.parentElement){const st=getComputedStyle(a);if(st.backgroundImage!=='none'||Number(st.opacity)!==1)complex=true;const color=rgb(st.backgroundColor);if(!bg && color)bg=color;else if(!bg && st.backgroundColor!=='rgba(0, 0, 0, 0)')complex=true;}const fg=rgb(getComputedStyle(e).color);if(complex||!fg){issues.push({kind:'contrast-unverified',detail:{selector:rule.selector,reason:'Layered/image/alpha background or foreground requires manual contrast check'}});continue;}bg=bg || [255,255,255];const a=lum(fg),b=lum(bg),ratio=(Math.max(a,b)+0.05)/(Math.min(a,b)+0.05);if(ratio<(rule.minRatio || 4.5))issues.push({kind:'contrast',detail:{selector:rule.selector,ratio,minimum:rule.minRatio || 4.5}});}}
          const faces=Array.from(document.fonts).map(f=>({family:f.family.replace(/["']/g,''),status:f.status,weight:f.weight}));
          for(const family of cfg.requiredFonts || [])if(!faces.some(f=>f.family===family && f.status==='loaded'))issues.push({kind:'font',detail:{family,faces}});
          if(cfg.spacing)for(const selector of cfg.spacing.selectors){const es=Array.from(document.querySelectorAll(selector));if(!es.length)issues.push({kind:'spacing',detail:'Missing selector '+selector});for(const e of es){if(!visible(e))continue;const cs=getComputedStyle(e);for(const prop of ['padding-top','padding-right','padding-bottom','padding-left','margin-top','margin-right','margin-bottom','margin-left','row-gap','column-gap']){const val=cs.getPropertyValue(prop);if(!/^-?[\d.]+px$/.test(val))continue;const n=parseFloat(val);if(Math.abs(n/cfg.spacing.base-Math.round(n/cfg.spacing.base))>0.01)issues.push({kind:'spacing',detail:{selector,property:prop,value:val,base:cfg.spacing.base}});}}}
          return {issues,faces,title:document.title};
        },c);
        for(const i of evidence.issues)fail(i.kind,width,i.detail);
        const screenshot=path.join(out,`viewport-${width}.png`);await page.screenshot({path:screenshot,fullPage:true});
        report.captures.push({width,path:screenshot,title:evidence.title,fonts:evidence.faces});
        if(c.axePath){await page.addScriptTag({path:path.resolve(c.axePath)});const axe=await page.evaluate(async()=>window.axe.run());await fs.writeFile(path.join(out,`axe-${width}.json`),JSON.stringify(axe,null,2));for(const v of axe.violations)if(['serious','critical'].includes(v.impact))fail('accessibility',width,{id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)});}
        for(const [index,s] of (c.scenarios || []).entries()) {
          if((s.minWidth && width<s.minWidth)||(s.maxWidth && width>s.maxWidth))continue;
          await prepare(page,width);
          try { for(const step of s.steps) {
            const loc=step.selector ? page.locator(step.selector).first() : null;
            if(step.action==='click')await loc.click({timeout:3000});
            if(step.action==='fill')await loc.fill(step.value,{timeout:3000});
            if(step.action==='press')await loc.press(step.key,{timeout:3000});
            if(step.action==='visible')await loc.waitFor({state:'visible',timeout:3000});
            if(step.action==='hidden')await loc.waitFor({state:'hidden',timeout:3000});
            if(step.action==='text')await waitForOutcome(async()=>(await loc.innerText()).includes(step.value),'Text assertion failed: '+step.selector);
            if(step.action==='attribute')await waitForOutcome(async()=>await loc.getAttribute(step.name)===step.value,'Attribute assertion failed: '+step.selector);
            if(step.action==='focused')await waitForOutcome(()=>loc.evaluate(e=>e===document.activeElement),'Focus assertion failed: '+step.selector);
            if(step.action==='url')await waitForOutcome(async()=>page.url().includes(step.value),'URL assertion failed');
          }} catch(e){fail('interaction',width,{scenario:s.name,error:e.message});}
          await settleAssets(page);
          await inspectLayout(page,width,s.name);
          const statePath=path.join(out,`state-${width}-${index}.png`);
          await page.screenshot({path:statePath,fullPage:true});
          report.stateCaptures.push({width,state:s.name,path:statePath});
        }
        await page.emulateMedia({reducedMotion:'reduce'});await prepare(page,width);
        await inspectLayout(page,width,'reduced-motion');
        const motionPath=path.join(out,`reduced-motion-${width}.png`);
        await page.screenshot({path:motionPath,fullPage:true});
        report.stateCaptures.push({width,state:'reduced-motion',path:motionPath});
      } catch(e){fail('audit-error',width,e.message);}
      finally{await ctx.close();}
    }
  } finally {await browser.close();}
  report.status=report.findings.length ? 'fail' : 'pass-scoped-checks';
  await fs.writeFile(path.join(out,'audit.json'),JSON.stringify(report,null,2));
  return report;
}
module.exports={run,validate};
if(require.main===module)(async()=>{try{const c=JSON.parse(await fs.readFile(process.argv[2],'utf8'));const r=await run(c);console.log(JSON.stringify({status:r.status,findings:r.findings.length,report:path.resolve(c.outDir,'audit.json'),unverified:r.unverified}));process.exitCode=r.findings.length?1:0;}catch(e){console.error(e.message);process.exitCode=2;}})();
