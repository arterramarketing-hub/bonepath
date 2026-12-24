#!/usr/bin/env node
/* BONEPATH checks. There is no unit-test suite: the game is one file and the
   only honest test is to load it and play it. This does that, headless, and
   fails loudly on any page error.

     cd tools/check && npm install && node run.js            # everything
     node run.js parse boot                                  # a subset
     node run.js --file=/some/other/index.html codex

   Checks: parse (every inline script compiles), boot (field, path, ravine
   and Mire each start with no error), ui (a stand-in controller opens the
   Mire's shop and buys, a drag in the shop buys nothing, Restart asks twice, a
   path left early is remembered, the end screen answers a pad), codex (every entry of every section
   shown in turn), path / ravine (walk ~70 hexes of each), road (nothing
   a hex builds stands on its own road, over 60 hexes), castle (raised
   at hex 3: the winch, the gate, the Rider's two halves, the keep, the road
   on), pilgrim (the first altar gives one relic and sells the rest, the
   last candle, the guarded nave at the twelfth hex holds you until the
   Warden is down and then its altar is free, the Rider's fall wins it,
   what is not earned cannot be carried), leak (walk the
   path to hex 80 and hold heap, GPU geometry and the registries to a
   ceiling). Chromium: $CHROME_PATH, else /opt/pw-browsers, else whatever
   playwright-core installed (`npx playwright-core install chromium`). */
'use strict';
const fs=require('fs'),path=require('path');
const argv=process.argv.slice(2);
const FILE=path.resolve((argv.find(a=>a.startsWith('--file='))||'').slice(7)||path.join(__dirname,'../../index.html'));
const ALL=['parse','boot','ui','codex','path','ravine','road','castle','pilgrim','leak'];
const want=argv.filter(a=>!a.startsWith('--'));
const RUN=want.length?want:ALL;
for(const w of RUN)if(!ALL.includes(w)){console.error('unknown check '+w+' — one of '+ALL.join(', '));process.exit(2);}

function chromePath(){
  if(process.env.CHROME_PATH)return process.env.CHROME_PATH;
  const root='/opt/pw-browsers';
  try{for(const d of fs.readdirSync(root).filter(d=>/^chromium-\d+$/.test(d)).sort().reverse()){
    const p=path.join(root,d,'chrome-linux/chrome');if(fs.existsSync(p))return p;}}catch(e){}
  return undefined;   // playwright-core's own install
}
const ARGS=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info','--js-flags=--expose-gc'];
const URL0='file://'+FILE;
const fails=[];
const fail=(check,msg)=>{fails.push(check+': '+msg);console.log('  FAIL '+msg);};
const ok=msg=>console.log('  ok   '+msg);

let browser=null;
async function page(vw,vh){
  if(!browser){const {chromium}=require('playwright-core');
    browser=await chromium.launch({executablePath:chromePath(),args:ARGS});}
  const pg=await browser.newPage({viewport:{width:vw,height:vh}});
  const errs=[];
  pg.on('pageerror',e=>errs.push(e.message));
  pg.on('console',m=>{if(m.type()==='error')errs.push('console: '+m.text().slice(0,160));});
  return {pg,errs};
}
const press=(pg,id)=>pg.evaluate(I=>{const e=document.getElementById(I);if(!e)throw new Error('no #'+I);
  e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));},id);
// begin the way a page was loaded for: tap its row in the title menu (a tap on the chosen way begins it; on
// one not yet chosen it chooses it, and BEGIN does the rest). The ravine is the path's second route, so its row is the path's.
const enter=async(pg,id)=>{if(id==='modeRavine')id='modePath';await press(pg,id);
  if(await pg.evaluate(()=>window.BP?window.BP.G.mode==='title':true))await press(pg,'menuGo');};

/* ---- parse ---- */
function checkParse(){
  const h=fs.readFileSync(FILE,'utf8');
  const re=/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g;let m,i=0,bad=0;
  while((m=re.exec(h))){i++;try{new Function(m[1]);}catch(e){bad++;fail('parse','script '+i+': '+e.message);}}
  if(!bad)ok(i+' inline scripts compile');
  /* the three.js line carries only the names the game uses (tools/build/three): a `THREE.Name` it does not carry is
     `undefined` in play, and silent until that line of the game runs. The library loads without a page, so ask it. */
  try{const S=[];re.lastIndex=0;while((m=re.exec(h)))S.push(m[1]);
    const lib=S.find(s=>/^var THREE=/m.test(s));if(!lib){fail('parse','no three.js line (var THREE=...) found');return;}
    const ctx={};require('vm').createContext(ctx);require('vm').runInContext(lib,ctx);
    const used=[...new Set([...S.filter(s=>s!==lib).join('\n').matchAll(/\bTHREE\.([A-Za-z_]\w*)/g)].map(x=>x[1]))],miss=used.filter(n=>!(n in ctx.THREE));
    if(miss.length)fail('parse','the three.js line lacks THREE.'+miss.join(', THREE.')+' — re-run tools/build/three/build.js');
    else ok('three r'+ctx.THREE.REVISION+' carries all '+used.length+' THREE names the game uses');
  }catch(e){fail('parse','the three.js line: '+e.message);}
}

/* ---- boot every mode ---- */
async function checkBoot(){
  for(const [id,q] of [['modeField',''],['modePath','&mode=path'],['modeRavine','&mode=ravine'],['modeDefend','&mode=defend']]){
    const {pg,errs}=await page(420,320);
    await pg.goto(URL0+'?seed=7&time=noon&wx=clear'+q,{waitUntil:'load'});
    await pg.waitForTimeout(4000);
    await enter(pg,id);
    await pg.waitForTimeout(5000);
    const st=await pg.evaluate(()=>window.BP?{mode:window.BP.G.mode,foes:window.BP.enemies.length}:{mode:'never started',foes:0});
    const msg=id+' mode='+st.mode+' foes='+st.foes+' errors='+errs.length;
    if(errs.length||st.mode!=='play')fail('boot',msg+' '+errs.slice(0,3).join(' | '));else ok(msg);
    await pg.close();
  }
}

/* ---- the ways in and out: the pad, the shop, the pause and the end ---- */
const PAD_INIT=()=>{const B=()=>({pressed:false,value:0});
  window.__pad={id:'DualSense Wireless Controller',mapping:'standard',index:0,connected:true,buttons:Array.from({length:18},B),axes:[0,0,0,0]};
  navigator.getGamepads=()=>[window.__pad];
  window.__hit=async i=>{const f=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
    window.__pad.buttons[i]={pressed:true,value:1};await f();window.__pad.buttons[i]={pressed:false,value:0};await f();};};
async function checkUi(){
  const say=(good,msg)=>good?ok(msg):fail('ui',msg);
  const go=async(q,id)=>{const o=await page(844,390);await o.pg.addInitScript(PAD_INIT);
    await o.pg.goto(URL0+'?seed=7&time=noon&wx=clear'+q,{waitUntil:'load'});await o.pg.waitForTimeout(3000);await enter(o.pg,id);await o.pg.waitForTimeout(800);return o;};
  const hit=(pg,i)=>pg.evaluate(i=>window.__hit(i),i);
  // the Mire: the shop by the pad
  let {pg,errs}=await go('&mode=defend','modeDefend');
  await pg.evaluate(()=>{const B=window.BP;setInterval(()=>{B.player.hp=B.player.maxHp;},60);B.DEF.round=3;B.player.marrow=2000;B.defRoundHeld();B.DEF.lullT=40;B.DEF.called=false;});
  await pg.waitForTimeout(600);await hit(pg,13);
  say(await pg.evaluate(()=>window.BP.DEF.shopOpen),'d-pad down opens the shop in a lull');
  const m0=await pg.evaluate(()=>{const m=window.BP.player.marrow,b=[...document.querySelectorAll('#shop .shbuy')].find(b=>b.dataset.k==='might');document.querySelector('#shopTabs [data-t=body]').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}));
    b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}));return window.BP.player.marrow-m;});
  say(m0===0,'a thumb put down on BUY (the start of a scroll) buys nothing');
  let bought=false;for(let i=0;i<14&&!bought;i++){bought=await pg.evaluate(async()=>{const c=document.querySelector('#shop .padcur');if(c&&c.dataset.k==='might'){const m=window.BP.player.marrow;await window.__hit(0);return window.BP.player.marrow<m;}return false;});if(!bought)await hit(pg,i<10?13:12);}
  say(bought,'the pad walks to a thing in the shop and buys it');
  await hit(pg,1);say(await pg.evaluate(()=>!window.BP.DEF.shopOpen),'circle leaves the shop');
  await pg.evaluate(()=>window.BP.endGame(false));await pg.waitForTimeout(1200);
  let again=true;await Promise.all([pg.waitForNavigation({timeout:20000}).catch(()=>{again=false;}),hit(pg,0).catch(()=>{})]);
  say(again&&/mode=defend/.test(pg.url()),'cross walks again from the end screen');
  if(errs.length)fail('ui','errors '+errs.slice(0,3).join(' | '));await pg.close();
  // the path: a restart asks twice, and what was walked is kept
  ({pg,errs}=await go('&mode=path','modePath'));
  await pg.evaluate(()=>{window.BP.player.marrow=321;window.BP.setPaused(true);});
  await press(pg,'btnRestart');await pg.waitForTimeout(400);
  say(await pg.evaluate(()=>document.getElementById('btnRestart').textContent==='Sure?'),'one tap on Restart only asks');
  await press(pg,'btnLeave');await Promise.all([pg.waitForNavigation({timeout:20000}).catch(()=>fail('ui','Leave does nothing')),press(pg,'btnLeave').catch(()=>{})]);
  const kept=await pg.evaluate(()=>JSON.parse(localStorage.getItem('bp_lore')||'{}').best);
  say(!/mode=path/.test(pg.url())&&kept&&kept.path&&kept.path.marrow===321,'Leave goes to the title, and the path walked is kept');
  if(errs.length)fail('ui','errors '+errs.slice(0,3).join(' | '));await pg.close();
  // the triggers are the size they were written
  ({pg,errs}=await go('','modeField'));
  const w=await pg.evaluate(async()=>{window.BP.setPov(true);await new Promise(r=>setTimeout(r,400));return ['fbFireR','fbFireL','fbRoll'].map(i=>document.getElementById(i).offsetWidth);});
  say(w[0]===78&&w[1]===60&&w[2]===52,'first person: triggers '+w.join(' / ')+' px');
  if(errs.length)fail('ui','errors '+errs.slice(0,3).join(' | '));await pg.close();
}

/* ---- the codex: every entry ---- */
async function checkCodex(){
  const {pg,errs}=await page(844,390);
  await pg.goto(URL0+'?mode=codex',{waitUntil:'load'});
  await pg.waitForTimeout(5000);
  if(errs.length){fail('codex','boot: '+errs.slice(0,3).join(' | '));await pg.close();return;}
  const N=await pg.evaluate(()=>window.CX_N());
  let shown=0;
  for(let c=0;c<N.length;c++)for(let i=0;i<N[c];i++){
    const e0=errs.length;
    await pg.evaluate(([c,i])=>window.codexShowX(c,i),[c,i]);
    await pg.waitForTimeout(c===0?2500:1200);
    const r=await pg.evaluate(()=>({name:document.getElementById('cxName').textContent,mode:window.BP.G.mode}));
    shown++;
    if(errs.length>e0||r.mode!=='play')fail('codex',c+'.'+i+' "'+r.name+'" mode='+r.mode+' '+errs.slice(e0,e0+2).join(' | '));
  }
  if(!fails.some(f=>f.startsWith('codex')))ok(shown+' entries across '+N.length+' sections, 0 errors');
  await pg.close();
}

/* ---- walk the path ---- */
async function walk(check,mode,id,seed){
  const {pg,errs}=await page(400,240);
  await pg.goto(URL0+'?mode='+mode+'&seed='+seed+'&time=noon&wx=clear',{waitUntil:'load'});
  await pg.waitForTimeout(3500);
  await enter(pg,id);
  await pg.waitForTimeout(1500);
  const r=await pg.evaluate(async()=>{const B=window.BP,P=B.player,PA=B.PATH,f=()=>new Promise(q=>requestAnimationFrame(q));
    let z=P.z,turns=0,hour=B.RUN.time;
    for(let i=0;i<900;i++){z-=3;P.hp=P.maxHp;
      const t=PA.tiles.find(t=>t&&!t.dead&&t.ground&&z<=t.z0&&z>=t.z1);
      const c=t&&t.cache&&!t.cache.done;
      P.x=c?t.cache.x:0;P.z=(c&&Math.abs(z-t.cache.z)<20)?t.cache.z:z;
      // keep the host off the road so the walk is not a fight
      for(const e of B.enemies)if(Math.abs(e.z-P.z)<40)e.x=Math.sign(e.x||1)*(t?B.pathEdge(t,e.z-t.zc)-1.5:18);
      await f();
      if(B.RUN.time!==hour){turns++;hour=B.RUN.time;}
    }
    return {far:PA.far,mode:B.G.mode,turns,
      kinds:PA.tiles.map(t=>t&&(t.special?t.special[0].toUpperCase():t.rav?'r':t.cath?'C':t.kind[0])).join('')};});
  const msg=mode+' seed '+seed+': '+r.far+' hexes, '+r.turns+' turns of the day, mode='+r.mode+', errors='+errs.length;
  if(errs.length||r.mode!=='play'||r.far<40)fail(check,msg+' '+errs.slice(0,3).join(' | '));else ok(msg);
  console.log('       '+r.kinds);
  await pg.close();
}

/* ---- nothing stands on the road: every obstacle and breakable a hex builds, against that hex's own road ---- */
async function checkRoad(){
  let n=0;const bad=[];
  for(const seed of [2,5]){
    const {pg,errs}=await page(320,200);
    await pg.goto(URL0+'?mode=path&seed='+seed+'&time=noon&wx=clear',{waitUntil:'load'});
    await pg.waitForTimeout(3000);
    await enter(pg,'modePath');
    await pg.waitForTimeout(1000);
    const r=await pg.evaluate(async()=>{const B=window.BP,P=B.player,PA=B.PATH,f=()=>new Promise(q=>requestAnimationFrame(q)),seen=new Set(),hits=[];let n=0;
      const segD=(x,z,s)=>{const dx=s.bx-s.ax,dz=s.bz-s.az,t=Math.max(0,Math.min(1,((x-s.ax)*dx+(z-s.az)*dz)/(dx*dx+dz*dz||1)));return Math.hypot(x-(s.ax+dx*t),z-(s.az+dz*t));};
      const scan=()=>{for(let k=PA.lo||0;k<PA.tiles.length;k++){const t=PA.tiles[k];if(!t||t.dead||!t.ground||t===PA.job||seen.has(k))continue;seen.add(k);n++;
        const rs=B.roads.filter(r=>r.tile===k);if(!rs.length)continue;
        const cs=t.cs,gates=cs?[cs.blockF,cs.blockR]:[];      // (the castle's portcullises are meant to be across it: they lift)
        const near=(x,z)=>Math.min(...rs.map(s=>segD(x,z,s)));
        for(const o of B.obstacles){if(o.tile!==k||gates.includes(o))continue;let d;
          if(o.seg){d=1e9;for(let u=0;u<=1;u+=.1)d=Math.min(d,near(o.ax+(o.bx-o.ax)*u,o.az+(o.bz-o.az)*u));}else d=near(o.x,o.z);
          if(d-o.r<1.55){const b=B.breakables.find(b=>b.obs===o);hits.push(t.kind+' hex '+k+': '+(b?b.kind:o.seg?'wall':'obstacle')+' at x '+(o.seg?o.ax:o.x).toFixed(1));}}}};
      let z=P.z;for(let i=0;i<4000&&PA.far<32;i++){z-=3;P.x=0;P.z=z;P.hp=P.maxHp;for(const e of B.enemies)if(Math.abs(e.z-P.z)<60&&e.kind!=='arm')e.x=300;await f();if(i%4===0)scan();}
      const S=[['anchor',9],['lych',15],['tilth',21],['drove',27]],at=S.map(([k,h])=>PA.tiles[h]&&PA.tiles[h].kind===k?1:0),out={},S0=B.RUN.seed;
      for(let q=1;q<=3000;q++){B.RUN.seed=q;for(const o of B.siteOut(9))out[o]=(out[o]||0)+1;}B.RUN.seed=S0;
      return {n,hits,at,out};});
    if(r.at[0]+r.at[1]!==1||r.at[2]+r.at[3]!==1)bad.push('seed '+seed+' keeps '+r.at+' of the four');if(Object.keys(r.out).length!==4||Object.values(r.out).some(v=>v<1380||v>1620))bad.push('the four are not left out alike: '+JSON.stringify(r.out));
    n+=r.n;for(const h of r.hits)bad.push('seed '+seed+' '+h);
    if(errs.length)bad.push('seed '+seed+' errors: '+errs.slice(0,2).join(' | '));
    await pg.close();
  }
  if(bad.length)fail('road',bad.length+' things on the road over '+n+' hexes: '+bad.slice(0,6).join('; '));
  else ok('nothing on the road over '+n+' hexes');
}

/* ---- the castle, raised early: wind the gate, meet the Rider, bring down both halves, go on ---- */
async function checkCastle(){
  const {pg,errs}=await page(640,360);
  await pg.goto(URL0+'?mode=path&seed=7&time=noon&wx=clear&castle=3',{waitUntil:'load'});
  await pg.waitForTimeout(3500);
  await enter(pg,'modePath');
  await pg.waitForTimeout(1500);
  const r=await pg.evaluate(async()=>{const B=window.BP,P=B.player,PA=B.PATH,f=()=>new Promise(q=>requestAnimationFrame(q));
    const frames=async(n,fn)=>{for(let i=0;i<n;i++){P.hp=P.maxHp;for(const e of B.enemies)if(!e.mini&&!e.boss&&e.kind!=='rider'&&e.kind!=='angel')e.x=300;if(fn)fn();await f();}};
    let z=P.z;for(let i=0;i<400&&!(PA.castle&&PA.castle.ground&&!PA.job&&PA.tiles[4]);i++){z-=2;P.x=0;P.z=z;P.hp=P.maxHp;await f();}
    const t=PA.castle;if(!t)return {fail:'no castle at hex 3'};
    const cs=t.cs,R=cs.rider,zc=t.zc,out={};
    await frames(10,()=>{P.x=0;P.z=zc+40;});
    out.shut=+(await (async()=>{P.x=0;P.z=zc+34;for(let i=0;i<90;i++){P.z-=.12;P.hp=P.maxHp;await f();}return P.z-zc;})()).toFixed(2);
    for(let i=0;i<3;i++){B.winchStruck(cs.winch,cs.winch.x,cs.winch.z);await frames(45,()=>{P.x=6;P.z=zc+34;});}
    out.open=cs.open;
    await frames(40,()=>{P.x=0;P.z=zc+18;});out.met=R.metOnce;
    await frames(600,()=>{if(P.state==='free'){P.x=0;P.z=zc+10;}});   // the scene, then a charge or two
    out.charged=R.state;
    R.untouchable=false;R.hp=1;R.takeHit(99,1,R.x+1,R.z,1);await frames(120);
    out.foot=!!R.foot&&R.foot.hp>0;out.bar=document.getElementById('bossfill').style.width;
    for(let k=0;k<60&&R.foot&&R.foot.hp>0;k++){R.foot.takeHit(40,0,P.x,P.z,1);await frames(4);}
    await frames(200,()=>{P.x=0;P.z=zc-18;});out.rear=cs.rearGone;
    z=zc-18;for(let i=0;i<500;i++){z-=.35;P.x=0;P.z=z;P.hp=P.maxHp;await f();}
    out.far=PA.far;out.torn=!PA.castle;out.mode=B.G.mode;
    return out;});
  const good=!r.fail&&r.shut>30.5&&r.open&&r.met&&r.foot&&r.bar==='50%'&&r.rear&&r.torn&&r.mode==='play'&&!errs.length;
  const msg='gate held at '+r.shut+', open '+r.open+', met '+r.met+', unhorsed '+r.foot+' (bar '+r.bar+'), keep open '+r.rear+', walked on to hex '+r.far+', errors '+errs.length;
  if(good)ok(msg);else fail('castle',(r.fail||msg)+' '+errs.slice(0,3).join(' | '));
  await pg.close();
}

/* ---- the pilgrimage: altars, relics, a guard, the end, what is earned ---- */
async function checkPilgrim(){
  const {pg,errs}=await page(640,360);
  await pg.goto(URL0+'?mode=path&seed=2&time=noon&wx=clear',{waitUntil:'load'});
  await pg.waitForTimeout(3500);await enter(pg,'modePath');await pg.waitForTimeout(1200);
  const r=await pg.evaluate(async()=>{const B=window.BP,P=B.player,PA=B.PATH,R=B.RL,f=async n=>{for(let i=0;i<n;i++)await new Promise(q=>requestAnimationFrame(q));},bad=[],say=(c,m)=>{if(!c)bad.push(m);};
    const kneel=async t=>{P.x=5;P.z=t.czc-17.5;P.state='free';P.hp=P.maxHp;await f(3);return B.altarNear();};
    const t0=PA.tiles[0],n=await kneel(t0);say(n===t0,'no altar in the first nave');
    B.setAltar(t0);const of=B.altarOffer(t0).slice();say(of.length===3&&new Set(of).size===3,'offer '+of);
    say(B.altarBuy(of[0])===true,'the first is free');say(B.altarBuy(of[1])===false,'the second was given away');
    P.marrow=5000;say(B.altarBuy(of[1])===true&&P.marrow<5000,'the second could not be bought');P.marrow=0;   /* (or the Fallen One comes for it) */
    B.setAltar(null);say(!B.G.paused,'left paused');
    if(!R.on.candle)B.relicTake('candle');P.hurtGrace=0;P.takeHit(999,0,0,true,'blade');say(B.G.mode==='play'&&P.hp>0&&R.on.candle==='spent','the candle did not hold');
    for(const t of PA.tiles)if(t&&t.k<12&&t.guard)t.guardDone=true;
    say(!B.kitOpen('weapon','rpg')&&B.kitOpen('weapon','sword'),'the kit');
    let i=0;while(!(PA.tiles[12]&&PA.tiles[12].guardE)&&i++<3000){for(const t of PA.tiles)if(t&&t.k<12&&t.guard)t.guardDone=true;   /* (the ninth hex keeps a guard of its own, and it shuts: hers is play.js's to fight) */
      P.z-=3;P.x=0;P.hp=P.maxHp;P.state='free';for(const e of B.enemies)if(!e.guardOf&&Math.abs(e.z-P.z)<60&&e.kind!=='arm')e.x=300;await f(1);}
    const t=PA.tiles[12];say(!!(t&&t.guardE),'no guard at the twelfth');if(!t||!t.guardE)return bad;
    say(!(await kneel(t)),'the altar answered with the guard up');P.x=0;P.z=t.zc+17;await f(5);say(!!PA.arena,'the nave did not close');
    for(let k=0;k<500&&t.guardE.state!=='chase';k++){P.hp=P.maxHp;P.hurtGrace=1;await f(1);}   // (his entrance, first)
    for(let k=0;k<30;k++){P.hp=P.maxHp;P.z=t.zc+26;await f(1);}say(Math.abs(P.z-t.zc)<23,'walked out of the veil at '+(P.z-t.zc).toFixed(1));
    const e=t.guardE;for(let k=0;k<60&&e.hp>0;k++){P.hp=P.maxHp;P.hurtGrace=1;e.takeHit(200,1,e.x,e.z+1,0);await f(1);}await f(10);
    say(e.hp<=0&&!PA.arena&&t.guardDone,'the nave did not open');say(B.G.mode==='play'&&!B.G.bossDead,'the field\'s Warden was counted, or the run ended: '+B.G.mode);
    say((await kneel(t))===t&&B.altarPrice(t,B.RELICS[0])===0,'the guard\'s altar was not free');return bad;});
  if(errs.length)r.push('errors '+errs.slice(0,3).join(' | '));
  if(r.length)for(const m of r)fail('pilgrim',m);else ok('an altar, a candle, a guard and a free stone; errors 0');
  await pg.close();
}

/* ---- leaks: walk to hex 80 and hold the line ---- */
async function checkLeak(){
  const {pg,errs}=await page(640,360);
  await pg.goto(URL0+'?mode=path&seed=2&time=noon&wx=clear',{waitUntil:'load'});
  await pg.waitForTimeout(3500);
  await enter(pg,'modePath');
  await pg.waitForTimeout(1500);
  const snap=()=>pg.evaluate(async()=>{const B=window.BP,f=()=>new Promise(q=>requestAnimationFrame(q));
    for(let i=0;i<30;i++)await f();if(window.gc)window.gc();
    return {far:B.PATH.far,heap:Math.round(performance.memory.usedJSHeapSize/1e6),
      geoms:B._renderer.info.memory.geometries,texs:B._renderer.info.memory.textures,...B._reg(),live:B.PATH.tiles.filter(t=>t&&!t.dead).length,loose:(()=>{const T=B.PATH.tiles.filter(t=>t&&!t.dead),W=T.find(t=>t.ground).ground.parent,own=new Set();for(const t of T)for(const o of t.objsW)own.add(o);return W.children.filter(o=>!own.has(o)).length;})(),lostObs:B.obstacles.filter(o=>{const t=B.PATH.tiles[o.tile];return !t||t.dead;}).length};});
  const go=goal=>pg.evaluate(async goal=>{const B=window.BP,P=B.player,PA=B.PATH,f=()=>new Promise(q=>requestAnimationFrame(q));
    let z=P.z;for(let i=0;i<20000&&PA.far<goal;i++){z-=3;P.x=0;P.z=z;P.hp=P.maxHp;P.state='free';
      for(const e of B.enemies)if(Math.abs(e.z-P.z)<60&&e.kind!=='arm')e.x=300;await f();}},goal);
  // (land against land: from 31 to 60 it is shore, a quarter of the pieces, and hex 80 measured against it read as a leak. The shore answers to the rule under it.)
  await go(26);const a=await snap();await go(45);const sh=await snap();
  await go(80);const b=await snap();
  console.log('       hex '+a.far+': '+JSON.stringify(a));
  console.log('       hex '+b.far+': '+JSON.stringify(b));
  // Ceilings. What a torn-down hex leaves behind grows with distance walked;
  // what a live stretch holds does not. Measured at the time of writing:
  // heap 45–70 MB, geoCache ~550, textures ~54 over 120 hexes.
  const lim=[['heap',b.heap,140],['geoCache',b.geoCache,1000],['texs',b.texs,110]];
  for(const [k,v,m] of lim)if(v>m)fail('leak',k+' '+v+' over its ceiling of '+m);
  for(const q of[a,sh,b])if(q.loose>3)fail('leak',q.loose+' pieces of the world at hex '+q.far+' belong to no hex that stands');
  // Growth from hex 26 to hex 80: a leak doubles, a live stretch wobbles.
  for(const k of ['geoms','geoCache','roads','roadMeshes','breakables','terrain','garg','world']){
    const x=a[k],y=b[k];if(y>x*1.5+40)fail('leak',k+' grew '+x+' -> '+y+' between hex '+a.far+' and '+b.far);}
  // obstacles follow what the hexes ARE (a wood 40, a cathedral 57, a church 25): what may never be is one that outlived its hex, or a hex with a hundred
  if(b.lostObs||a.lostObs)fail('leak',(a.lostObs+b.lostObs)+' obstacles stand on hexes that are gone');
  if(b.obstacles>75*b.live)fail('leak',b.obstacles+' obstacles on '+b.live+' hexes');
  // `baked` itself follows whichever hexes stand (a wood 400, a road 20): what may never be is a fold that outlived its hex.
  if(b.bakedLost!==0)fail('leak',b.bakedLost+' folded pieces are remembered for hexes that are gone');
  if(errs.length)fail('leak','errors '+errs.slice(0,3).join(' | '));
  if(!fails.some(f=>f.startsWith('leak')))ok('heap '+b.heap+'MB, geoCache '+b.geoCache+', '+b.geoms+' geometries, '+b.texs+' textures at hex '+b.far);
  await pg.close();
}

(async()=>{
  if(!fs.existsSync(FILE)){console.error('no such file '+FILE);process.exit(2);}
  console.log('checking '+FILE);
  const t0=Date.now();
  for(const w of RUN){const t=Date.now();console.log('\n['+w+']');
    // one check dying (the page never started, say) does not stop the rest
    try{
      if(w==='parse')checkParse();
      if(w==='boot')await checkBoot();
      if(w==='ui')await checkUi();
      if(w==='codex')await checkCodex();
      if(w==='path')await walk('path','path','modePath',3);
      if(w==='ravine')await walk('ravine','ravine','modeRavine',3);
      if(w==='road')await checkRoad();
      if(w==='castle')await checkCastle();
      if(w==='pilgrim')await checkPilgrim();
      if(w==='leak')await checkLeak();
    }catch(e){fail(w,'harness: '+String(e&&e.message||e).split('\n')[0]);}
    console.log('  ('+((Date.now()-t)/1000).toFixed(0)+'s)');
  }
  if(browser)await browser.close();
  console.log('\n'+(fails.length?fails.length+' FAILED':'all passed')+' in '+((Date.now()-t0)/1000).toFixed(0)+'s');
  for(const f of fails)console.log('  - '+f);
  process.exit(fails.length?1:0);
})();
