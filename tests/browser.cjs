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
      await p.setViewportSize({width:375,height:812}); await settle();
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      await p.goto(file+'?type=blower&phase=5');
      await settle();
      await p.locator('#absMeter').click();
      const counts=p.locator('#cardTxt .routeCount');
      assert.deepEqual((await counts.textContent()).match(/\d+/g),['3','3','1']);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      await p.setViewportSize({width:844,height:390});
      await p.waitForTimeout(550);
      assert(await p.evaluate(()=>{
        const box=document.querySelector('.routeCount').getBoundingClientRect();
        return box.left>=0 && box.right<=innerWidth && box.top>=0 && box.bottom<=innerHeight;
      }),'landscape route counts');
      await p.goto(file+'?type=blowerLow&phase=5&term=absorber'); await settle();
      assert.deepEqual((await counts.textContent()).match(/\d+/g),['6','0','0']);
      await p.goto(file+'?type=blowerMan&phase=5&term=absorber'); await settle();
      assert.equal(await counts.count(),0);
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
