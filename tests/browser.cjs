// SPDX-License-Identifier: MIT
// ビルド後 node tests/browser.cjs （要 Playwright と Chromium / WebKit）
'use strict';
const {chromium, webkit} = require('playwright');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const root = path.resolve(__dirname,'..');

async function run(engine) {
  const browser = await engine.launch({headless:true});
  try {
    const p = await browser.newPage({locale:'ja-JP', hasTouch:true, viewport:{width:1100,height:800}});
    const errors = [];
    p.on('pageerror', e => errors.push(e.message));
    p.setDefaultTimeout(5000);
    const settle = () => p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
    let ids;
    for (const lang of ['','en','zh','zh-tw']) {
      const file = pathToFileURL(path.join(root,lang,'index.html')).href;
      await p.setViewportSize({width:1100,height:800});
      await p.goto(file+'?phase=1&type=piston');
      await settle();
      const result=await p.evaluate(async()=>{
        const get=id=>document.getElementById(id);
        const check=(ok,why)=>{if(!ok) throw new Error(why);};
        const frame=()=>new Promise(requestAnimationFrame);
        check(get('topics').length===11,'10 topics');
        const scenes={};
        for(const name of Object.keys(window.SCENE_GEO)){
          const type=name.match(/^[a-z]+/)[0];
          for(const [attr,val] of [['type',type],['vent',name.endsWith('Man')?'man':'auto'],['flow',name.includes('Short')?'short':name.includes('Low')?'low':'high']]){
            document.querySelector('[data-'+attr+'="'+val+'"]').click();
          }
          await frame();
          const fig=get('fig-'+name);
          check(!fig.hidden && fig.querySelector('g[id^="particles"] circle'),name+' render');
          scenes[name]=[...new Set([...fig.querySelectorAll('text.term')].map(el=>el.dataset.term))].sort();
          check(scenes[name].includes('decouple')===(type==='piston'),name+' decouple');
          check(['inspValve','particles','absorber'].every(k=>scenes[name].includes(k)),name+' missing label');
          if(type==='piston'){
            fig.querySelector('[data-term="decouple"]').dispatchEvent(new MouseEvent('click',{bubbles:true}));
            check(get('cardTxt').textContent===(name.endsWith('Man')?L.manualDecouple:TERMS.decouple.text),'valve text');
            get('cardX').click();
          }
        }
        get('practice').click(); await frame();
        check(!get('fig-piston').hidden && get('tlBar').getAttribute('aria-valuenow')==='1.00','exercise');
        document.querySelector('[data-vent="man"]').click(); await frame();
        check(!get('fig-pistonMan').hidden && get('tlBar').getAttribute('aria-valuenow')==='1.00','same phase');
        get('hint').click();
        check(get('cardTxt').textContent===L.manualDecouple,'hint');
        get('cardX').click();
        document.querySelector('[data-type="blower"]').click();await frame();
        check(get('tlBar').getAttribute('aria-valuenow')==='1.00','compare');
        document.querySelector('[data-type="piston"]').click();await frame();
        check(get('fig-pistonMan').querySelector('svg').lastElementChild.getAttribute('fill-opacity')==='0','dim');
        get('sceneLink').click();
        check(new URL(get('shareURL').value).searchParams.get('type')==='pistonMan','share');
        get('closeShare').click();get('resetScene').click();await frame();
        check(get('tlBar').getAttribute('aria-valuenow')==='0.00' && get('absPct').textContent==='0%','reset');
        return scenes;
      });
      assert.equal(Object.keys(result).length,17);
      ids ??= result; assert.deepEqual(result,ids);
      await p.setViewportSize({width:844,height:390});
      await p.evaluate(()=>document.getElementById('hlBtn').click());
      await p.evaluate(async()=>{
        const next=document.getElementById('tourNext');
        for(let i=0;i<32;i++){
          await new Promise(requestAnimationFrame);
          const box=document.getElementById('bubble');
          for(const a of box.getAnimations()) a.finish();
          const r=next.getBoundingClientRect();
          if(!r.width || r.bottom>innerHeight || r.right>innerWidth || r.top<0) throw new Error('tour step '+(i+1));
          next.click();
        }
      });
      await p.selectOption('#topics','20');
      await p.waitForTimeout(850);
      const button=await p.locator('#tourNext').boundingBox();
      assert(button && button.y + button.height<=390);
      await p.locator('#tourNext').tap();
      await p.keyboard.press('Escape');
      await p.goto(file+'?type=blower&phase=1.6'); await settle();
      const toggle=p.locator('#circToggle');
      const plates=()=>p.locator('#fig-blower .cf-exp-path animateTransform').evaluateAll(list=>list.map(a=>{
        const t=a.parentNode.transform.animVal.getItem(0);
        return a.getAttribute('type')==='scale'?t.matrix.d:t.matrix.f;
      }));
      assert.deepEqual(await plates(),[0,0,1]);
      await toggle.check(); await settle();
      assert.equal(await p.locator('#circCount').textContent(),'1');
      const open=await plates();
      assert(open[0]===-9 && open[1]===-9 && open[2]<0.5,JSON.stringify(open));
      await p.locator('#sceneLink').click();
      const url=await p.locator('#shareURL').inputValue();
      assert.equal(new URL(url).searchParams.get('insp'),'1');
      assert.equal(new URL(url).searchParams.get('phase'),'1.6');
      await toggle.uncheck(); await settle();
      assert.deepEqual(await plates(),[0,0,1]);
      await p.goto(url); await settle();
      assert(await toggle.isChecked());
      assert.equal(await p.locator('#circCount').textContent(),'1');
      await p.locator('#resetScene').click(); await settle();
      assert.equal(await p.locator('#circCount').textContent(),'0');
      assert(await toggle.isChecked());
      await p.goto(file+'?type=blowerMan&phase=1&insp=1'); await settle();
      assert(await toggle.isHidden());
      await p.setViewportSize({width:375,height:812}); await settle();
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      await p.goto(file+'?type=blower&phase=5');
      await settle();
      await p.locator('#absMeter').click();
      const counts=p.locator('#cardTxt .routeCount');
      assert.deepEqual((await counts.textContent()).match(/\d+/g),['2','3','0']);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      await p.setViewportSize({width:844,height:390});
      await p.waitForTimeout(550);
      assert(await p.evaluate(()=>{
        const box=document.querySelector('.routeCount').getBoundingClientRect();
        return box.left>=0 && box.right<=innerWidth && box.top>=0 && box.bottom<=innerHeight;
      }),'landscape route counts');
      await p.goto(file+'?type=blowerLow&phase=5&term=absorber'); await settle();
      assert.deepEqual((await counts.textContent()).match(/\d+/g),['6','1','0']);
      await p.goto(file+'?type=blowerMan&phase=5&term=absorber'); await settle();
      assert.equal(await counts.count(),0);
      await p.locator('#moreBtn').click();
      await p.locator('#sampleBox summary').click();
      assert.deepEqual(await p.locator('#sampleBox td:last-child').allTextContents(),['+12','+8.15','+2','+3.59']);
      assert(await p.locator('#sampleBox').evaluate(b=>b.scrollWidth<=b.clientWidth+1));
      await p.locator('#sampleBox summary').click();
      await p.locator('#outBox summary').click();
      assert.equal(await p.locator('#outVol').textContent(),'5');
      await p.locator('#outAt').press('Home');
      assert.equal(await p.locator('#outVol').textContent(),'0');
      assert.deepEqual(await p.locator('#outBox .out-row b').allTextContents(),
        ['78.13','58.76','-1.89','135.25','0.00','-0.25',
         '82.29','54.78','-2.07','135.23','0.00','-0.23']);
      await p.locator('#outBox summary').click();
      await p.locator('#mixBox summary').click();
      assert.equal(await p.locator('#mxLoad').textContent(),'97.604');
      await p.selectOption('#mxWarm','60');
      assert.equal(await p.locator('#mxRange').textContent(),'0.005');
      await p.selectOption('#mxMode','0');
      await p.locator('#mxMode').focus();
      await p.keyboard.press('Tab');
      assert.equal(await p.evaluate(()=>document.activeElement.id),'mxCap');
      await p.keyboard.press('ArrowLeft');
      assert.equal(await p.locator('#mxVolume').textContent(),'11.875');
      await p.selectOption('#mxFlow','blowerLow');
      assert.equal(await p.locator('#mxTime').textContent(),'1.98 s');
      await p.locator('#mixBox summary').click();
      await p.locator('#rfBox summary').click();
      assert.equal(await p.locator('#rfValue').textContent(),'92.65%');
      assert.match(await p.locator('#rfFine span').textContent(),/92\.37–92\.87%/);
      await p.selectOption('#rfDiv','1');
      assert.equal(await p.locator('#rfPulse span').textContent(),await p.locator('#rfFine span').textContent());
      await p.selectOption('#rfFlow','blower');
      assert.equal(await p.locator('#rfValue').textContent(),'67.24%');
      await p.locator('#rfDiv').focus();
      await p.keyboard.press('Tab');
      assert.equal(await p.evaluate(()=>document.activeElement.id),'moreX');
      await p.keyboard.press('Escape');
      assert.equal(await p.evaluate(()=>document.activeElement.id),'moreBtn');
      console.log(engine.name(),lang||'ja','17 scenes, 32 steps, exercise, comparison, reset, link OK');
    }
    const file=pathToFileURL(path.join(root,'index.html')).href;
    await p.setViewportSize({width:1200,height:850});
    await p.goto(file+'?type=bellowsLow&phase=1.9');
    await p.locator('#tlBar').press('ArrowRight'); await settle();
    assert.match(await p.locator('#cardTtl').textContent(),/呼気/);
    await p.keyboard.press('Escape');
    await p.evaluate(()=>{for(let i=0;i<1310;i++)document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));});
    await settle();
    await p.locator('#absMeter').click();
    assert.match(await p.locator('#cardTxt').textContent(),/オレンジの粒は 0 個/);
    await p.locator('#absSwap').click();
    assert(await p.locator('#card').evaluate(c=>c.inert));
    await p.waitForTimeout(750);
    const mutations=await p.evaluate(async()=>{
      let n=0;const o=new MutationObserver(records=>n+=records.length);
      o.observe(document.querySelector('#stage'),{attributes:true,subtree:true});
      await new Promise(r=>setTimeout(r,1000));o.disconnect();return n;
    });
    assert.equal(mutations,0,'paused mutations');
    await p.locator('#moreBtn').click();await p.keyboard.press('Tab');
    assert(await p.evaluate(()=>!!document.activeElement.closest('#more')));
    await p.keyboard.press('Escape');
    await p.goto(file+'?type=blower&term=decouple');
    assert(await p.locator('#card').evaluate(c=>c.inert));
    await p.goto(file+'?type=pistonMan&t=4.5');
    assert.equal(await p.locator('#fig-pistonMan .aplPlate').getAttribute('transform'),'translate(0 6)');
    await p.goto(file+'?type=pistonMan&t=1');
    assert.equal(await p.locator('#fig-pistonMan .aplPlate').getAttribute('transform'),'translate(0 0)');
    assert.deepEqual(errors,[]);
    console.log(engine.name(),'phase, absorbent, paused DOM, modal, capture OK');
  } finally { await browser.close(); }
}
(async()=>{for(const engine of [chromium,webkit])await run(engine);})().catch(e=>{console.error(e);process.exitCode=1});
