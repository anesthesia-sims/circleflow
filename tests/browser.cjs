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
          if (document.documentElement.lang === 'ja') {
            // 進める・巻き戻す・同時刻で再描画する。再利用した粒に古い座標・色・番号を残さない。
            const ctor = {bellows:BellowsSim, piston:PistonSim, blower:BlowerSim, reflector:ReflectorSim}[type];
            const sim = new ctor(window.SCENE_GEO[name], 7);
            const layer = document.createElementNS('http://www.w3.org/2000/svg','g');
            for (const t of [0, 1.6, 4.9, 12.2, 0.3, 1.6]) {
              sim.seek(t); CircleFlowSim.render(sim, layer);
              const circles = layer._pool.filter(el=>el.style.display!=='none');
              const squares = (layer._sq||[]).filter(el=>el.style.display!=='none');
              let i=0, j=0;
              for (const p of sim.particles) {
                const [x,y] = sim.xy(p), el = p.refl ? squares[j++] : circles[i++];
                const offset = p.refl ? 3.1 : 0;
                check(el.dataset.id===String(p.id) &&
                  el.getAttribute(p.refl?'x':'cx')===(x-offset).toFixed(1) &&
                  el.getAttribute(p.refl?'y':'cy')===(y-offset).toFixed(1) &&
                  (p.refl || el.getAttribute('fill')===(p.co2?CircleFlowSim.C_CO2:CircleFlowSim.C_FRESH)),name+' particle '+t);
              }
              check(i===circles.length && j===squares.length,name+' visible count');
            }
            const obs = new MutationObserver(()=>{});
            obs.observe(layer,{subtree:true,attributes:true,attributeFilter:['cx','cy','x','y','fill','data-id']});
            CircleFlowSim.render(sim, layer);
            check(!obs.takeRecords().length,name+' repeated writes');
            obs.disconnect();
          }
          scenes[name]=[...new Set([...fig.querySelectorAll('text.term')].map(el=>el.dataset.term))].sort();
          check(scenes[name].includes('decouple')===(type==='piston'),name+' decouple');
          check(['inspValve','particles','absorber'].every(k=>scenes[name].includes(k)),name+' missing label');
          if(type==='piston'){
            fig.querySelector('[data-term="decouple"]').dispatchEvent(new MouseEvent('click',{bubbles:true}));
            check(get('cardTxt').textContent===(name.endsWith('Man')?L.manualDecouple:TERMS.decouple.text),'valve text');
            get('cardX').click();
          }
        }
        const compare=()=>get('compare').getAttribute('aria-pressed');
        get('practice').click();get('endExercise').click();
        check(compare()==='false','restore comparison off');
        get('compare').click();get('practice').click();get('practice').click();
        check(compare()==='true','restore comparison on');
        get('practice').click();get('compare').click();
        check(compare()==='false' && get('exercise').hidden,'exit by comparison');
        get('practice').click(); await frame();
        check(!get('fig-piston').hidden && get('tlBar').getAttribute('aria-valuenow')==='1.00','exercise');
        document.querySelector('[data-vent="man"]').click(); await frame();
        check(!get('fig-pistonMan').hidden && get('tlBar').getAttribute('aria-valuenow')==='1.00','same phase');
        get('hint').click();
        check(get('cardTxt').textContent===L.manualDecouple,'hint');
        get('cardX').click();
        document.querySelector('[data-type="blower"]').click();await frame();
        check(get('tlBar').getAttribute('aria-valuenow')==='1.00','compare');
        check(compare()==='false' && get('exercise').hidden,'exit by family');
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
      const sampleUrl=await p.inputValue('#sampleURL');
      assert.equal(new URL(sampleUrl).searchParams.get('view'),'sample');
      await p.locator('#tlBar').press('ArrowRight'); await settle();
      assert(await p.locator('#shareBox').isHidden());
      await p.selectOption('#parts','expValve');
      assert(await p.evaluate(()=>document.getElementById('cardTxt').textContent===LESSON.expOpen));
      await p.locator('#cardX').click();
      assert.equal(new URL(url).searchParams.get('insp'),'1');
      assert.equal(new URL(url).searchParams.get('phase'),'1.6');
      await toggle.uncheck(); await settle();
      assert.deepEqual(await plates(),[0,0,1]);
      await p.evaluate(()=>document.querySelector('#fig-blower text[data-term="expValve"]').dispatchEvent(new MouseEvent('click',{bubbles:true})));
      assert(await p.evaluate(()=>document.getElementById('cardTxt').textContent===TERMS.expValve.text));
      await p.setViewportSize({width:390,height:844});
      await p.goto(sampleUrl); await settle();
      assert(await p.evaluate(()=>document.activeElement.matches('#sampleBox summary') && document.getElementById('sampleBox').open));
      assert(await p.evaluate(()=>{
        const sheet=document.querySelector('.sheet'), r=document.querySelector('#sampleBox summary').getBoundingClientRect();
        return sheet.scrollWidth<=sheet.clientWidth+1 && r.top>=0 && r.bottom<=innerHeight &&
          [...document.querySelectorAll('#sampleBox td')].every(td=>td.scrollWidth<=td.clientWidth+1);
      }),'mobile sample table');
      await p.keyboard.press('Escape');
      assert.equal(await p.evaluate(()=>document.activeElement.id),'sampleLink');
      await p.goto(file+'?type=blowerLow&phase=1.6&insp=1&term=expValve'); await settle();
      assert(await p.evaluate(()=>document.getElementById('cardTxt').textContent===LESSON.expOpen));
      await p.goto(url); await settle();
      assert(await toggle.isChecked());
      assert.equal(await p.locator('#circCount').textContent(),'1');
      await p.locator('#resetScene').click(); await settle();
      assert.equal(await p.locator('#circCount').textContent(),'0');
      assert(await toggle.isChecked());
      await p.goto(file+'?type=blowerMan&phase=1&insp=1'); await settle();
      assert(await toggle.isHidden());
      await p.setViewportSize({width:375,height:812}); await settle();
      await p.locator('#moreBtn').click();await settle();
      assert(await p.evaluate(()=>{
        const sheet=document.querySelector('.sheet'),table=document.querySelector('.typeTable');
        return sheet.scrollWidth<=sheet.clientWidth+1 && table.scrollWidth>table.clientWidth;
      }),'only type table scrolls');
      await p.keyboard.press('Escape');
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
      assert.deepEqual(await p.locator('#sampleBox td:last-child').allTextContents(),['+8.13','+8.15','+12','+3.60','+3.59','+2']);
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
    await p.goto(file+'?type=piston&phase=3.6');await settle();
    const slider=p.locator('#tlBar');
    await slider.press('ArrowLeft');await settle();
    assert.match(await p.textContent('#cardTtl'),/呼気①/);
    await slider.press('ArrowRight');await settle();
    assert.match(await p.textContent('#cardTtl'),/呼気②/);
    assert.match(await slider.getAttribute('aria-valuetext'),/呼気②/);
    await p.locator('#sceneLink').click();
    assert.equal(new URL(await p.inputValue('#shareURL')).searchParams.get('phase'),'3.6');
    await slider.press('End');await settle();assert(await p.locator('#shareBox').isHidden());
    await p.locator('#sceneLink').click();await p.locator('#tlBar').click();
    assert(await p.locator('#shareBox').isHidden());
    await p.goto(file+'?type=blowerLow&phase=1.6&insp=1');await settle();
    await p.locator('#sampleLink').click(); await p.keyboard.press('Escape');
    assert(await p.evaluate(()=>document.getElementById('play').getAttribute('aria-label')===L.play));
    await p.locator('#sceneLink').click();await p.locator('#play').click();
    assert(await p.locator('#shareBox').isHidden());
    await p.locator('[data-speed="16"]').click();await p.locator('#moreBtn').click();
    const read=()=>p.evaluate(()=>['absEl','absPct','circCount','tout'].map(id=>document.getElementById(id).textContent));
    await settle();const paused=await read();await p.waitForTimeout(550);
    assert.deepEqual(await read(),paused);
    await p.locator('#moreX').click();
    await p.waitForFunction(x=>document.getElementById('absEl').textContent!==x,paused[0]);
    await p.locator('#play').click();await p.locator('#absMeter').click();
    const totals=await p.textContent('.routeCount');
    await p.locator('#absSwap').click();await settle();
    assert.equal(await p.textContent('#absPct'),'0%');
    assert.equal(await p.textContent('.routeCount'),totals);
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
// 引数でエンジンを選べる（node tests/browser.cjs chromium）。省くと両方を同時に動かす
const engines={chromium,webkit}, names=process.argv.length>2?process.argv.slice(2):Object.keys(engines);
Promise.allSettled(names.map(n=>run(engines[n]))).then(rs=>rs.forEach((r,i)=>{ if(r.status==='rejected'){console.error(names[i],r.reason);process.exitCode=1;} }));
