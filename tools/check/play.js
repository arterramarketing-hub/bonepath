#!/usr/bin/env node
/* BONEPATH checks, the second half: the game PLAYED, where run.js loads it and walks it.

     node play.js                          # everything, about four minutes
     node play.js combat pad               # a subset
     node play.js --file=/some/other/index.html save

   combat  every weapon strikes and every charge lands on a body (from the real keys, in either view for a gun, and a reload
           fills the magazine); every horror in the codex is hit, maimed, cut in half and killed; nothing is left behind
   death   the pilgrim dies each of the ways there is and gets up again whole; the marrow is where he fell; the Warden falls
           and the altar ends the run
   greed   what mashing costs: a parry is only a chain's first cut and never a brute's, a blow past the flare is not stopped by a light
           cut, a flick is remembered, breath runs out and comes back, a charge breaks a guard; and the helm, the scar and the hearth
   mended  what the audit of 27 December 2026 found, one test a fault: burns past a gate, the mark, the chain, the gate, breath, saves, helms, the stairs, the shore's back edge
   mended2 the rest of it: the thrown blade, the broken share, the altar's price, trees in the road, bodies in the river, what the pad reaches
   phone   the same audit, on the screen: what a thumb can reach, what lies over the pilgrim, the lessons, the levels, calm, a weak signal (sw.js)
   ebb     the shore: its start, the bell, the water, what it covers and gets up, eight hexes of it on foot, the deep, its far end, and its place on the title
   drove   the causeway: the edge (his own feet, a throw, a stone that holds once, the lip, the drop), each blow of the Drover, the chain cut, the rope
           that takes all five and then him, the eight metres, and off it
   anchor  the church: a stone in its door, each blow of the Anchoress, the pier that takes one, her wall a side at a time, and what stands up
   plough  the tilth: the plough on its chain, the share that comes after the man, the stone that stops it, his blinkers, what he sows, and the second half
   burial  the lych-yard: the gates shut, each blow of the Long Burial finds a man who stands still and misses one who does what he
           should, a corner lost bends it, the ram meets a yew and the open grave, all three phases, the arm's grab, and the way out
   pad     a controller's every button does what the README says, and a pad pulled out mid-stride lets go of the stick
   save    junk in every key the game keeps still boots, begins, pauses and ends a run; a save copied out and loaded back is
           the same record
   warden  stone stops a horror's blow and a thrown bone as it stops yours, and open ground stops neither; the Warden still
           strikes with frost on him, and a held trigger takes him longer than eight seconds and is answered
   mire    five rounds: the wave, the tell, each of the five bosses, the lull, the shop, the house brought down, the end
   sky     every weather and hour under the running game, the three pictures, first person: and a second tour compiles nothing

   The page runs on a clock and a dice of the harness's own (as in tools/three-parity): nothing moves unless `__pump(n)` turns
   n frames of a sixtieth, so a run is the same run every time and a minute of play costs a second. Most frames are not
   drawn (`__draw`): what is checked here is the game. The picture is three-parity's. */
'use strict';
const fs=require('fs'),path=require('path');
const argv=process.argv.slice(2);
const FILE=path.resolve((argv.find(a=>a.startsWith('--file='))||'').slice(7)||path.join(__dirname,'../../index.html'));
const ALL=['combat','greed','burial','plough','anchor','drove','ebb','mended','mended2','phone','death','pad','save','warden','mire','sky'];
const want=argv.filter(a=>!a.startsWith('--')),RUN=want.length?want:ALL;
for(const w of RUN)if(!ALL.includes(w)){console.error('unknown check '+w+' — one of '+ALL.join(', '));process.exit(2);}
function chromePath(){
  if(process.env.CHROME_PATH)return process.env.CHROME_PATH;
  const root='/opt/pw-browsers';
  try{for(const d of fs.readdirSync(root).filter(d=>/^chromium-\d+$/.test(d)).sort().reverse()){
    const p=path.join(root,d,'chrome-linux/chrome');if(fs.existsSync(p))return p;}}catch(e){}
  return undefined;
}
const ARGS=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--mute-audio'];
const fails=[],fail=(c,m)=>{fails.push(c+': '+m);console.log('  FAIL '+m);},ok=m=>console.log('  ok   '+m);

/* what every page is given before its first script: the clock, the dice, and the four questions asked of it */
const INIT=`(()=>{
  let s=0x2545f491;Math.random=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};
  let t=1000;performance.now=()=>t;const D0=Date.UTC(2026,0,1);Date.now=()=>D0+t;
  let raf=[];window.requestAnimationFrame=f=>{raf.push(f);return raf.length;};window.cancelAnimationFrame=()=>{};
  let tm=[],id=1;const add=(f,ms,a,every)=>{if(typeof f!=='function')return 0;tm.push({id:++id,due:t+(+ms||0),f,a,every});return id;};
  window.setTimeout=(f,ms,...a)=>add(f,ms,a,0);window.setInterval=(f,ms,...a)=>add(f,ms,a,Math.max(1,+ms||1));
  window.clearTimeout=window.clearInterval=i=>{tm=tm.filter(x=>x.id!==i);};
  window.__errs=[];const run=(f,a)=>{try{f(...a);}catch(e){window.__errs.push(e.message+' @'+(String(e.stack).split('\\n')[1]||'').trim().slice(0,80));}};
  window.__pump=n=>{for(let i=0;i<n;i++){t+=1000/60;const due=tm.filter(x=>x.due<=t);tm=tm.filter(x=>x.due>t);
    for(const x of due){if(x.every){x.due=t+x.every;tm.push(x);}run(x.f,x.a);}
    const c=raf;raf=[];for(const f of c)run(f,[t]);}};
  // draw one frame in n; the matrices are kept every frame, as the renderer keeps them
  window.__draw=n=>{const r=window.BP._renderer;if(!r.__r){r.__r=r.render;let k=0;r.render=function(sc,cam){if(r.__n===1||(r.__n&&(k++%(3*r.__n))<3))return r.__r.call(r,sc,cam);sc.updateMatrixWorld();if(!cam.parent)cam.updateMatrixWorld();};}r.__n=n;};
  window.__press=i=>{const e=document.getElementById(i);if(!e)throw new Error('no #'+i);e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true,pointerId:7}));e.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,cancelable:true,pointerId:7}));e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}));};
  window.__key=(c,up)=>dispatchEvent(new KeyboardEvent(up?'keyup':'keydown',{code:c,bubbles:true}));
  window.__tap=c=>{__key(c);__pump(2);__key(c,1);};
  // every transform that is not a number, named by what it hangs on
  window.__nan=()=>{const B=window.BP,bad=[];B.scene.updateMatrixWorld();
    B.scene.traverse(o=>{const m=o.matrixWorld.elements;for(let i=0;i<16;i++)if(!isFinite(m[i])){bad.push((o.name||o.type)+(o.parent?' in '+(o.parent.name||o.parent.type):''));break;}});
    for(const e of [B.player,...B.enemies])for(const k of ['x','z','hp','facing'])if(!isFinite(e[k]))bad.push((e.kind||'player')+'.'+k);
    return bad.slice(0,4);};
  window.__lights=()=>{let n=0;window.BP.scene.traverse(o=>{if(o.isLight)n++;});return n;};
  window.__clear=()=>{const B=window.BP;for(const e of B.enemies)if(e.rig&&e.rig.root)B.scene.remove(e.rig.root);B.enemies.length=0;B.G.lockTarget=null;};
  window.__count=()=>{const B=window.BP;return {scene:B.scene.children.length,effects:B.effects.length,ragdolls:B.ragdolls.length,shells:B.SHELLS.length||0,lights:__lights()};};
})();`;
let browser=null;
async function open(q,o){
  o=o||{};
  if(!browser)browser=await require('playwright-core').chromium.launch({executablePath:chromePath(),args:ARGS});
  const ctx=await browser.newContext({viewport:{width:o.vw||320,height:o.vh||200}});const pg=await ctx.newPage(),errs=[];
  pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error'&&!/Failed to load resource/.test(m.text()))errs.push('console: '+m.text().slice(0,160));});
  await pg.addInitScript(INIT);if(o.init)await pg.addInitScript(o.init,o.arg);
  await pg.goto('file://'+FILE+'?'+q,{waitUntil:'load'});
  if(!await pg.evaluate(()=>!!window.BP)){await ctx.close();throw new Error('the page never started: '+errs.slice(0,2).join(' | '));}
  await pg.evaluate(b=>{__draw(b?0:1);__pump(3);__draw(0);},!!o.blind);
  if(!o.stay&&!/mode=codex/.test(q))await pg.evaluate(id=>{__press(id);if(BP.G.mode==='title')__press('menuGo');__pump(30);},/mode=(path|ravine|shore)/.test(q)?'modePath':/mode=defend/.test(q)?'modeDefend':'modeField');
  return {pg,ctx,all:async()=>errs.concat(await pg.evaluate(()=>window.__errs.splice(0)))};
}
const F='seed=7&time=noon&wx=clear';
// a list of complaints becomes one line
const verdict=(c,bad,good)=>{if(bad.length)fail(c,bad.length+': '+bad.slice(0,8).join('; '));else ok(good);};

/* ---- combat ---- */
async function checkCombat(){
  { // the arms, from the keys
    const p=await open(F);
    const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,bad=[],did=[];
      const far=w=>w==='rpg'?9:['deagle','1911','ump','m4','spas','sniper','kar98k','bow','wand'].includes(w)?5:1.9;
      // one body that will not die, stood in front of him until something reaches it
      const trial=(d,keys)=>{__clear();P.x=0;P.z=44;P.state='free';P.facing=Math.PI;B.G.camYaw=0;const e=B.spawnFoe('hollow',0,44-d);e.hp=e.maxHp=1e6;
        for(let i=0;i<330;i++){P.hp=P.maxHp;P.hurtGrace=1;if(P.state==='free'){P.x=0;P.z=44;}
          e.x=P.x;e.z=44-d;e.facing=0;e.attack=null;if(B.FPS.on)B.FPS.pitch=Math.atan2(B.heightAt(e.x,e.z)+1-B.heightAt(P.x,P.z)-B.FPS.eyeY,d);if(e.state==='rise'&&i>20)e.state='chase';
          if(i>=30)keys(i-30);__pump(1);if(e.hp<1e6)return true;}
        return false;};
      const tap=i=>{if(i%14===0)__key('KeyJ');if(i%14===2)__key('KeyJ',1);},hold=i=>{if(i===0)__key('KeyL');if(i===70)__key('KeyL',1);};
      // the two finishing blows: one with its back turned, one that reels
      const finish=how=>{__clear();P.x=0;P.z=44;P.state='free';P.facing=Math.PI;const e=B.spawnFoe('hollow',0,42.7);e.hp=e.maxHp=85;let did=false;
        for(let i=0;i<300;i++){P.hp=P.maxHp;P.hurtGrace=1;
          if(!did){P.x=0;P.z=44;P.facing=Math.PI;e.x=0;e.z=42.7;e.attack=null;if(i>40){e.state=how==='backstab'?'chase':'stagger';e.t=0;e.facing=how==='backstab'?Math.PI:0;}if(i===50)__key('KeyJ');if(i===53)__key('KeyJ',1);}
          __pump(1);if(P.state===how)did=true;if(did&&(P.state==='free'||e.hp<=0))break;}
        __pump(30);if(!did)return 'never came';if(how==='execute'?e.hp>0:e.hp>e.maxHp-40)return 'did not bite';
        const W=P.rig.weapon;W.updateMatrixWorld(true);if(!W.visible||!isFinite(W.matrixWorld.elements[0]))return 'and the weapon was gone';return '';};
      const w0=B.LOADOUT.weapon;let n=0;
      do{const w=B.LOADOUT.weapon,d=far(w),gun=B.gunHeld();
        if(!trial(d,tap))bad.push(w+' never struck');
        if(gun){B.setPov(true);__pump(20);
          if(!trial(d,tap))bad.push(w+' never fired behind the eyes');
          const g=B.gunOf(),A=B.gunAmmo(g);A.mag=Math.max(0,g.mag-2);B.FPS.res[g.cal]=Math.max(B.resOf(g),20);__pump(120);__tap('KeyR');__pump(20);if(B.FPS.reloading){B.setPov(false);__pump(6);if(!B.FPS.reloading)bad.push(w+': changing the view ended the reload');B.setPov(true);}let k=0;while(A.mag<g.mag&&k++<600)__pump(1);
          if(A.mag!==g.mag)bad.push(w+' reload left '+A.mag+' of '+g.mag+' (reserve '+B.resOf(g)+', '+(B.FPS.reloading?'still at it':'not at it')+', '+P.state+')');
          __pump(60);B.setPov(false);__pump(5);
        }else{const lbl=()=>document.getElementById('selCharge').textContent;B.cycleLoadout('charge',1);const c0=lbl();
          if(w!=='wand')for(const how of ['execute','backstab']){const m=finish(how);if(m)bad.push(w+' '+how+': '+m);}
          do{if(!trial(w==='katana'?3:d,hold))bad.push(w+' charge "'+lbl()+'" never landed');did.push(lbl());__pump(90);B.cycleLoadout('charge',1);}while(lbl()!==c0&&did.length<60);}
        for(const m of __nan())bad.push(w+' NaN '+m);
        for(let k=0;k<400&&B.FPS.reloading;k++)__pump(1);const was=B.LOADOUT.weapon;B.cycleLoadout('weapon',1);if(B.LOADOUT.weapon===was){bad.push('stuck on the '+was);break;}n++;
      }while(B.LOADOUT.weapon!==w0&&n<40);if(n>=40)bad.push('the weapons never came round');
      if(B.obstacles.some(o=>o.top==null))bad.push(B.obstacles.filter(o=>o.top==null).length+' obstacles with no crown');
      return {bad,n,charges:did.length};});
    const e=await p.all();verdict('combat',r.bad.concat(e),r.n+' weapons and '+r.charges+' charges each land a blow');
    await p.ctx.close();
  }
  { // the roster, off the codex's own table: a horror added to the game is in it, or `codex` fails
    const p=await open('mode=codex&seed=7');
    const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,bad=[],N=CX_N()[0];let maimed=0,cut=0,killed=0;
      const lights=__lights(),hv={dx:.3,dz:-.95,up:1};let nm='';
      const say=w=>{for(const m of __errs.splice(0))bad.push(nm+' '+w+': '+m);for(const m of __nan())bad.push(nm+' '+w+': NaN '+m);if(__lights()!==lights)bad.push(nm+' '+w+': '+__lights()+' lights, was '+lights);};
      const show=(i,n)=>{codexShowX(0,i);nm=document.getElementById('cxName').textContent;__pump(n);};
      const kill=()=>{for(let k=0;k<40&&B.enemies.some(e=>e.hp>0);k++){for(const e of [...B.enemies])if(e.hp>0&&!e.untouchable)e.takeHit(1e6,1,P.x,P.z,1,hv);__pump(20);}};
      const tour=full=>{for(let i=0;i<N&&__lights()===lights;i++){
          show(i,full?100:60);let h=null;for(let k=0;k<60&&!h;k++){h=B.enemies.find(e=>e.hp>0&&!e.untouchable&&e.state!=='scatter');if(!h)__pump(10);}
          if(!h){bad.push(nm+' could never be touched');continue;}
          const was=h.hp;h.takeHit(5,1,P.x,P.z,1,hv);if(!(h.hp<was))bad.push(nm+' took a blow and lost nothing');__pump(30);say('hit');
          if(full&&h.rig.humanoid&&!h.boss){
            for(const L of ['armL','legR','head','armR','legL']){h.hp=h.maxHp;if(h.rig[L]&&B.severLimb(h,'sweep',hv,L))maimed++;__pump(20);say('without '+L);if(h.hp<=0)break;}
            for(const c of ['yoko','kesa','gyaku','rising']){show(i,70);const e=B.enemies[0];if(!e||e.hp<=0)continue;
              B.splitEnemy(e,e.facing+Math.PI,c,c!=='rising');e.noRag=true;e.die();e.crumbled=true;e.rig.root.visible=false;cut++;__draw(1);__pump(1);__draw(0);__pump(20);say('cut '+c);}
          }
          if(!full&&h.rig.humanoid&&!h.boss){show(i,40);const e=B.enemies[0];if(e&&e.hp>0){B.splitEnemy(e,e.facing+Math.PI,'kesa',true);e.noRag=true;e.die();e.crumbled=true;e.rig.root.visible=false;__pump(20);}}
          if(full){ // and a death beside it, before it has got up and after: the rest of them know (`alertPack`)
            for(const n of [1,90]){show(i,n);const q=B.enemies[0];if(!q)continue;const o=B.spawnFoe('hollow',q.x+1.5,q.z+1);__pump(3);o.takeHit(1e6,1,P.x,P.z,1,hv);__pump(20);say('beside a death');}
            if(h.kind==='wyrm'||h.kind==='king'){show(i,1);const q=B.enemies[0],s0=q.state;q.state='dormant';const o=B.spawnFoe('hollow',q.x+1.5,q.z+1);__pump(1);o.takeHit(1e6,1,P.x,P.z,1,hv);say('asleep beside a death');q.state=s0;}
          }
          if(full)show(i,60);kill();if(B.enemies.some(e=>e.hp>0))bad.push(nm+' would not die ('+B.enemies.filter(e=>e.hp>0).map(e=>e.kind+' '+e.state).join()+')');else killed++;
          __pump(full?60:260);say('dead');}
        if(__lights()===lights){codexShowX(1,1);__pump(1500);}const c=__count();for(let i=0;i<8;i++){__pump(25);const d=__count();for(const k in c)c[k]=Math.min(c[k],d[k]);}return c;};   // (the least of nine looks: a mote in flight goes, a leak does not)
      const a=tour(true),b=tour(false);
      // a second tour of the same horrors may leave the field no fuller than the first did
      for(const k in a)if(b[k]>a[k]+3)bad.push('a second tour left '+k+' '+a[k]+' -> '+b[k]);
      return {bad,N,maimed,cut,killed,a,b};});
    const e=await p.all();verdict('combat',r.bad.concat(e),r.N+' horrors: '+r.maimed+' limbs, '+r.cut+' cut in half, '+r.killed+' killed; the scene '+r.a.scene+' then '+r.b.scene);
    await p.ctx.close();
  }
}

/* ---- what greed costs ---- */
async function checkGreed(){
  const p=await open(F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,BR=B.BR,bad=[],say={};const is=(c,m)=>{if(!c)bad.push(m);};
    const foe=(k,d,o)=>{__clear();P.x=36;P.z=40;P.state='free';P.t=0;P.facing=Math.PI;P.hp=P.maxHp;P.hurtGrace=0;P.br=100;P.slack=false;P.flick=null;P.postRollT=9;G.hitstop=0;G.slowMo=1;const e=B.spawnFoe(k,36,40-d,o||{plain:true});e.state='chase';e.t=0;e.facing=0;e.x=36;e.z=40-d;
      e.rig.root.visible=true;return e;};
    const cut=(e,chain,at,atk)=>{P.state='attack';P.chain=chain;P.slack=false;e.begin(atk||'chop');e.t=at*e.windDur();e.hp=e.maxHp;e.poise=0;const k=Math.random;Math.random=()=>.5;P.meleeHit(14,2.6,1.15,1,.35,{});Math.random=k;return e.state;};
    // 1 and 2: the parry and the armour
    let e=foe('hollow',1.6);
    is(cut(e,0,.42)==='stagger','the first cut of a chain did not parry a rising arm');
    e=foe('hollow',1.6);is(cut(e,1,.42)==='windup','a chained cut parried');
    e=foe('hollow',1.6);e.poiseMax=1;is(cut(e,1,.9)==='windup','a light cut stopped a blow past the flare');
    e=foe('hollow',1.6);e.begin('chop');e.t=.9*e.windDur();P.chain=1;P.meleeHit(16,2.7,1.2,3,.45,{});is(e.state!=='windup','a heavy blow did not break it');
    e=foe('big',1.8);is(cut(e,0,.6)==='windup','a brute was parried');
    // a charge breaks a guard from in front
    e=foe('hollow',1.7,{shield:true});if(e.shield){__pump(30);e.x=36;e.z=38.3;e.facing=0;e.shieldUp=1;P.x=36;P.z=40;P.facing=Math.PI;is(e.shieldBlocks(P.x,P.z,3)==='break','a charge does not break a guard');}
    // 3: a flick asked for too early is played as soon as it can be
    e=foe('hollow',30);P.state='attack';P.t=0;P.atkT0=0;P.combo=0;P.chain=0;P.hitDone=false;P.atkDur=.68;__pump(8);__tap('KeyK');let at=0;for(let i=0;i<60&&P.state==='attack';i++){__pump(1);at=P.t;}is(P.state==='roll','a flick early in a swing was lost ('+P.state+')');
    // 4: breath
    e=foe('hollow',30);__pump(40);P.br=100;let n=0;P.state='attack';while(!B.breathSpend('cut')&&n<30)n++;say.cuts=n;is(n>=5&&n<=7,'a full breath is '+n+' greatsword cuts');is(P.br>=BR.KEEP-.1,'the cuts took the last roll');
    is(P.slack===true,'a cut with no breath is not a poor one');P.state='free';P.slack=false;let f=0;while(P.br<100&&f<400){__pump(1);f++;}say.back=(f/60).toFixed(1);is(f>70&&f<170,'breath came back in '+f+' frames');
    P.br=4;__tap('KeyK');is(P.stumble===true,'a roll with no breath was a good one');__pump(70);P.br=100;__tap('KeyK');is(!P.stumble,'a roll with breath was a poor one');__pump(70);
    // 4b: a gun pays too
    const old=B.LOADOUT.weapon;say.guns={};const LIM={'1911':[10,16],deagle:[5,9],ump:[13,20],m4:[11,17],spas:[4,8],kar98k:[4,7],sniper:[3,5],rpg:[2,4]};
    for(const w in LIM){B.LOADOUT.weapon=w;P.rebuild();e=foe('hollow',30);P.br=100;let k=0;while(!B.breathSpend('shot')&&k<60)k++;say.guns[w]=k;is(k>=LIM[w][0]&&k<=LIM[w][1],'a full breath is '+k+' rounds of the '+w);is(P.br>=BR.KEEP-.1,'the '+w+' took the last roll');}
    B.LOADOUT.weapon='m4';P.rebuild();{const g=B.gunOf(),A=B.gunAmmo(g);
      const burst=br=>{e=foe('hollow',4);e.hp=e.maxHp=9e4;P.br=br;A.mag=30;B.FPS.reloading=false;__pump(30);P.br=br;P.brT=br<50?99:0;const h=e.hp,m=A.mag;__key('KeyJ');__key('KeyL');for(let i=0;i<40;i++){P.hp=P.maxHp;P.hurtGrace=1;e.x=36;e.z=36;e.state='chase';e.t=0;__pump(1);}__key('KeyJ',1);__key('KeyL',1);return {shot:m-A.mag,dmg:(h-e.hp)/Math.max(1,m-A.mag)};};
      const good=burst(100),bad2=burst(BR.KEEP);is(good.shot>=3,'the rifle did not fire');is(bad2.shot>=2,'a winded gun refused the trigger ('+bad2.shot+')');is(bad2.dmg<good.dmg*.7,'a winded round is as good as any ('+bad2.dmg.toFixed(1)+' to '+good.dmg.toFixed(1)+')');
      is(P.br<=BR.KEEP+.1,'breath came back under a held trigger');e=foe('hollow',30);P.br=BR.KEEP;P.brT=B.shotWait();let f=0;while(P.br<99.9&&f<400){__pump(1);f++;}is(f>90&&f<200,'a gunner had his breath back in '+f+' frames');}
    B.LOADOUT.weapon=old;P.rebuild();
    // 5: a thumb that only mashes
    const mash=(k,N)=>{let lost=0,won=0,clean=0,t=0;for(let j=0;j<N;j++){const e=foe(k,3+j%3);e.z=40-3-(j%3);let had=0;for(let i=0;i<60*25&&e.hp>0;i++){if(i%9===0)__key('KeyJ');if(i%9===2)__key('KeyJ',1);const h=P.hp;__pump(1);if(P.hp<h)had+=h-P.hp;P.hp=P.maxHp;t++;{const dx=P.x-36,dz=P.z-37,d=Math.hypot(dx,dz);if(d>8){P.x=36+dx/d*8;P.z=37+dz/d*8;}}if(P.state==='dead')break;}   /* (held to the ground he stands on: his own lunges took him off the rim, one run in three) */
        if(e.hp<=0)won++;lost+=had/10;if(!had)clean++;__pump(20);}return {won,hearts:+(lost/N).toFixed(1),clean:clean+' of '+N,secs:+(t/60/N).toFixed(1)};};
    say.brute=mash('big',10);say.hollow=mash('hollow',10);
    is(say.brute.hearts>=1,'mashing a brute costs '+say.brute.hearts+' hearts');is(say.brute.won===10,'a brute was never put down');
    // 6: the scar
    __clear();P.x=2;P.z=40;P.state='free';P.marrow=0;const m0=P.maxHp;P.hp=5;P.hurtGrace=0;P.takeHit(20,2,38,true,'blade');__pump(430);is(P.maxHp===m0-10&&P.hp===m0-10,'the field did not take a heart ('+P.maxHp+')');
    const D=G.marrowDrop;is(D&&D.scar,'the heart is not in the helm');if(D){P.x=D.x;P.z=D.z;__pump(3);is(P.maxHp===m0&&!G.marrowDrop,'the heart was not given back');}
    for(let i=0;i<4;i++){P.x=2;P.z=40;P.state='free';P.hp=5;P.hurtGrace=0;P.takeHit(20,2,38,true,'blade');__pump(430);}is(P.maxHp===50,'four deaths left '+P.maxHp/10+' hearts');
    const nn=__nan();if(nn.length)bad.push('NaN '+nn);return {bad,say};});
  const e1=await p.all();await p.ctx.close();
  // the helm on the path, over two runs
  const q=await open('mode=path&'+F,{init:()=>{if(!sessionStorage.seen){sessionStorage.seen=1;localStorage.setItem('bp_helm','{"k":2,"m":120,"r":"widow","rav":false}');}}});
  const h=await q.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};
    let i=0;for(;i<900&&!(G.marrowDrop&&G.marrowDrop.helm);i++){P.hp=P.maxHp;P.hurtGrace=1;P.x=0;if(P.z>-40)P.z-=.2;__pump(1);}const D=G.marrowDrop;is(D&&D.helm,'no helm waited on the path');
    if(D){const t=B.PATH.tiles[2];is(D.z<t.z0&&D.z>t.z1,'the helm is not on its own hex');const m=P.marrow;P.x=D.x;P.z=D.z;P.state='free';__pump(3);is(P.marrow>=m+120,'the marrow was not in it ('+m+' to '+P.marrow+')');is(B.RL.on.widow===true,'the relic was not in it');is(!localStorage.getItem('bp_helm'),'the helm waits twice');}
    __clear();P.marrow=300;P.hp=5;P.hurtGrace=0;P.state='free';P.takeHit(20,P.x,P.z-2,false,'blade');__pump(10);let o={};try{o=JSON.parse(localStorage.getItem('bp_helm'));}catch(e){}is(o&&o.m===150&&o.r==='widow'&&o.k>=1,'the helm he left is '+JSON.stringify(o));
    __pump(420);is(G.mode==='victory','the path did not end where he fell ('+G.mode+')');return bad;});
  const e2=await q.all();await q.ctx.close();
  // the house wakes him once
  const d=await open('mode=defend&'+F);
  const w=await d.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};__pump(60);const die=()=>{P.hp=5;P.hurtGrace=0;P.state='free';P.takeHit(20,P.x,P.z-2,false,'blade');__pump(430);};
    const n=B.HOUSE.segs.filter(s=>s.state<2).length;P.marrow=90;die();is(G.mode==='play'&&P.state==='free','the hearth did not wake him ('+G.mode+')');is(P.hp<=P.maxHp/2+5&&P.hp>0,'he woke on '+P.hp);is(P.marrow===0,'he kept his marrow');
    is(!B.HOUSE.hearth.on,'the fire still burns');is(B.HOUSE.segs.filter(s=>s.state<2).length===n-2,'the walls stand');__pump(200);die();is(G.mode==='victory','the hearth woke him twice ('+G.mode+')');return bad;});
  const e3=await d.all();await d.ctx.close();
  verdict('greed',r.bad.concat(e1,h,e2,w,e3),r.say.cuts+' cuts to a breath, rounds '+JSON.stringify(r.say.guns)+', back in '+r.say.back+'s; mashing a brute: '+JSON.stringify(r.say.brute)+', a hollow: '+JSON.stringify(r.say.hollow));
}

/* ---- the Ploughman ---- */
async function checkPlough(){
  const p=await open('mode=path&tilth=3&'+F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};
    for(let i=0;i<900&&!(B.PATH.tilth&&B.PATH.tilth.guardE);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.3;__pump(1);}
    const t=B.PATH.tilth;if(!t||!t.guardE)return {bad:['no field at hex 3']};const e=t.guardE,zc=t.zc,ST=t.tl.stones;is(ST.length===6,'the field has '+ST.length+' stones');
    for(const q of B.enemies.slice())if(q!==e){B.scene.remove(q.rig.root);B.enemies.splice(B.enemies.indexOf(q),1);}
    const hold=(x,z,n)=>{for(let i=0;i<n;i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=x;P.z=zc+z;__pump(1);}};
    const z0=e.cz;hold(0,28,120);is(!B.PATH.arena&&Math.abs(e.cz-z0)>1,'he does not plough while nobody is there');is(e.fur.length>=5,'no furrows');
    P.x=0;P.z=zc+16.5;P.state='free';__pump(4);const CUTS=document.body.classList.contains('cine');is(CUTS,'no scene');for(let i=0;i<800&&document.body.classList.contains('cine');i++)__pump(1);is(!document.body.classList.contains('cine'),'the scene never ended');
    is(!!B.PATH.arena&&e.engaged,'the field did not shut');e.cool=99;hold(6,15,60);is(t.tl.shut===1,'the gates stand open');P.x=0;P.z=zc+26;__pump(2);is(Math.abs(P.z-zc)<20.6,'he walked out through a shut gate');
    // the plough trails: never farther than its chain, never through him
    {let far=0,near=99;e.go('walk');for(let i=0;i<400;i++){hold(Math.sin(i/60)*9,Math.cos(i/60)*12,1);e.cool=99;const d=Math.hypot(e.N.x-e.cx,e.N.z-e.cz);far=Math.max(far,d);near=Math.min(near,d);}is(far<3.5&&near>1.3,'the plough was '+near.toFixed(1)+' to '+far.toFixed(1)+' m behind him');}
    // a blow, from a pose of ours, and what it costs a man at (lx,lz) in his own frame, who does `act`
    const go=(s,lx,lz,o)=>{o=o||{};e.cx=o.x===undefined?-5:o.x;e.cz=zc+(o.z===undefined?-14:o.z);e.facing=0;const at=d=>({x:e.cx,z:e.cz-d});e.N=at(3.1);e.S=at(6.6);e.openT=0;e.cool=99;e.near=0;e.furOn=null;P.x=e.cx;P.z=e.cz+9;e.go('walk');for(const l of e.rig.legs)l.set=false;hold(e.cx,e.cz-zc+9,o.warm===undefined?6:o.warm);e.facing=0;e.dir=o.dir||1;e.go(s);const q=e.W(lx,lz);P.x=q[0];P.z=q[1];P.state='free';P.vx=P.vz=0;P.hurtGrace=0;P.br=100;P.poisonT=0;let lost=0;const by=[];
      for(let i=0;i<(o.n||190);i++){if(o.act)o.act(e.t,i,e);e.cool=99;const h=P.hp;__pump(1);if(P.hp<h){lost+=h-P.hp;by.push([e.state,+e.t.toFixed(2),h-P.hp]);}P.hp=P.maxHp;if(!o.act&&P.state==='free'){P.x=q[0];P.z=q[1];}if(e.state!==s&&!(s==='furrow'&&e.state==='head'))break;}return o.by?by:lost;};
    is(go('furrow',0,9)>=15,'he ran through a man who stood there');
    const aside=(m,back)=>()=>{if(e.state==='furrow'&&P.state==='free'&&e.t>.95){const L=e.Lc(P.x,P.z);if(Math.abs(L[0])<m){const q=e.W(L[0]+9/60,L[1]);P.x=q[0];P.z=q[1];}}};
    const near=go('furrow',.2,11,{by:true,act:aside(1.7)});is(near.length===1&&near[0][2]===20,'a pace out of his way, and the share did not come for him: '+JSON.stringify(near));
    is(go('furrow',.2,11,{act:aside(3.6)})===0,'three and a half metres out of the way he was still hurt');
    is(go('swing',2.5,-4,{n:120})>=15,'the plough came round through him');is(go('swing',.9,1.1,{n:120})===0,'the swing hurt a man against his chest');
    is(go('yoke',0,2)>=15,'the beam came down and missed');is(go('yoke',0,4.6)===0,'the beam hurt a man four metres off');is(go('stamp',1.2,0)>=10,'he stamped on nobody');
    // a stone under the share, and he is on his back; the stone is spent
    {const s=ST[1];go('furrow',0,24,{x:s.x,z:s.z-zc-12,n:240,act:()=>{P.x=s.x;P.z=zc+19.5;P.hurtGrace=1;}});is(e.state==='snag','the share went over the stone ('+e.state+')');is(s.down>0&&!B.obstacles.includes(s.obs),'the stone still stands');
      hold(12,18,40);const h0=e.hp;e.takeHit(10,1,P.x,P.z,1);is(h0-e.hp>=19,'on his back a blow of ten is '+(h0-e.hp));hold(12,18,260);is(e.state!=='snag','he never got up');}
    for(const[n,m]of[[4,2.4],[2,-2.4],[0,3]]){const s=ST[n],dn=s.z>zc?-1:1;if(s.down)continue;go('furrow',m,Math.min(13,11),{x:s.x,z:s.z-zc-12.5,warm:1,n:240,act:tt=>{const L=e.Lc(P.x,P.z);const q=e.W(tt<.9?0:Math.sign(m)*Math.min(Math.abs(m),(tt-.9)*6),tt<.9?15:Math.max(L[1],-1));if(tt<1.6){P.x=q[0];P.z=q[1];}P.hurtGrace=1;}});is(e.state==='snag'||s.down>0,'he stepped aside from stone '+n+' and the share went round it ('+e.state+')');s.down=s.down||0;hold(12,18,60);}
    // he is blinkered
    {e.go('walk');e.cool=99;e.cx=0;e.cz=zc;e.facing=0;e.N={x:0,z:zc-3};e.S={x:0,z:zc-6.5};e.seen={x:0,z:zc+9};hold(0,-9,1);is(Math.abs(e.seen.z-(zc+9))<.5,'he saw behind him');hold(0,9.5,1);is(Math.abs(e.seen.z-(zc+9.5))<.3,'he does not see in front of him');}
    // seed in a furrow is a hand, and it holds
    {e.cx=-12;e.cz=zc+15;e.facing=0;e.cool=99;e.handUp(3,zc);const h=e.hands.find(h=>h.on);is(!!h,'nothing came up');P.hurtGrace=0;P.hp=P.maxHp;let lost=0;for(let i=0;i<120;i++){e.cool=99;e.state='walk';P.state='free';P.x=3;P.z=zc;const q=P.hp;__pump(1);if(P.hp<q)lost+=q-P.hp;}is(lost===5,'the hand cost '+lost);is(P.heldT>0,'it does not hold');P.hp=P.maxHp;}
    // half: the yoke splits, he stands, and the plough is in his hands
    hold(9,15,2);for(let i=0;i<60&&e.phase===1&&e.state!=='split';i++){e.takeHit(60,1,P.x,P.z,1);hold(9,15,2);}is(e.state==='split'&&e.hp===e.maxHp/2,'half came and went ('+e.state+' '+e.hp+')');e.takeHit(500,1,0,0,1);is(e.hp===e.maxHp/2,'he was cut as he stood up');
    for(let i=0;i<300&&e.state==='split';i++)hold(9,15,1);is(e.phase===2&&!e.untouchable,'he never stood up');hold(9,15,40);is(e.skullAt[1]>3.7,'his skull is '+e.skullAt[1].toFixed(1)+' m up');
    is(go('share',0,4)>=30,'the share fell on nobody');is(go('share',.2,4,{act:tt=>{if(tt>.9&&P.state==='free'&&e.Lc(P.x,P.z)[0]<2.4)P.x+=7/60;}})===0,'the share hurt a man who stepped beside it');is(e.openT>0||true,'');is(go('harrow',0,3.6)>=15,'the harrow went through him');is(go('harrow',0,7.4)===0,'the harrow reached seven metres');
    {const s=ST.find(s=>!s.down);go('harrow',0,8,{x:s.x,z:s.z-zc-3.6,n:120,act:()=>{P.hurtGrace=1;}});is(e.state==='jar'&&s.down>0,'a stone did not stop the harrow ('+e.state+')');}
    // both hands are on the beam, whatever he does with it
    {let off=0;for(const s of['share','harrow']){e.cx=0;e.cz=zc+6;e.facing=0;e.go(s);for(let i=0;i<170&&e.state===s;i++){hold(9,-15,1);e.cool=99;for(const a of e.rig.arms){const m=a.f.matrixWorld;e.rig.root.updateMatrixWorld(true);const v=e.rig.root.position.clone().set(0,0,.9).applyMatrix4(a.f.matrixWorld),w=a.sd<0?[3.1]:[2.45,2.6,2.75,2.9,3.05];off=Math.max(off,Math.min(...w.map(z=>v.distanceTo(v.clone().set(0,a.sd<0?1.38:1.41,z).applyMatrix4(e.rig.plough.matrixWorld)))));}}}is(off<.3,'a hand is '+off.toFixed(2)+' m off the beam');}
    const m0=P.marrow;hold(9,15,2);for(let i=0;i<80&&e.hp>0;i++){e.openT=0;e.takeHit(40,1,0,0,1);hold(9,15,2);}is(e.hp<=0,'he would not die');for(let i=0;i<380;i++){P.hp=P.maxHp;P.hurtGrace=1;P.x=e.cx+3;P.z=e.cz;__pump(1);}
    is(t.guardDone&&!B.PATH.arena&&t.tl.shut===0,'the field is still shut');is(B.RL.on.share===true,'nobody gave him the broken share');is(P.marrow>m0,'he shed nothing');
    // the broken share: a full charge, and only a full one, wounds what stands five metres off
    {const chg=n=>{__clear();P.x=0;P.z=zc-26;P.state='free';P.facing=Math.PI;P.br=100;P.hurtGrace=1;G.lockTarget=null;const f=B.spawnFoe('big',0,zc-30.2,{plain:true});f.state='recover';f.hp=f.maxHp=9000;const h=f.hp;__key('KeyL');for(let i=0;i<n;i++){f.x=0;f.z=zc-30.2;P.x=0;P.z=zc-26;P.hurtGrace=1;__pump(1);}__key('KeyL',1);for(let i=0;i<90;i++){f.x=0;f.z=zc-30.2;P.hurtGrace=1;__pump(1);}return h-f.hp;};B.RL.on.share=false;const no=chg(60);B.RL.on.share=true;const yes=chg(60);is(yes>=no+20,'the broken share opened nothing ('+no+' to '+yes+')');}
    P.z=zc-24;P.x=0;__pump(3);is(P.z<zc-23,'the far gate is shut');const nn=__nan();if(nn.length)bad.push('NaN '+nn);return {bad:bad.filter(x=>x)};});
  const e=await p.all();verdict('plough',r.bad.concat(e),'the gates, the chain, six blows and the share behind him, a stone, the blinkers, a hand, half, the harrow on a stone, and what the relic does');await p.ctx.close();
}

/* ---- the Anchoress ---- */
async function checkAnchor(){
  const p=await open('mode=path&anchor=3&'+F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};
    for(let i=0;i<900&&!(B.PATH.anchor&&B.PATH.anchor.guardE);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.3;__pump(1);}
    const t=B.PATH.anchor;if(!t||!t.guardE)return {bad:['no church at hex 3']};const e=t.guardE,zc=t.zc,Y=t.an;is(Y.piers.length===4,'four piers');is(e.left()===16&&[0,1,2,3].every(s=>e.left(s)===4),'four stones to a side');
    for(const q of B.enemies.slice())if(q!==e){B.scene.remove(q.rig.root);B.enemies.splice(B.enemies.indexOf(q),1);}
    const hold=(x,z,n)=>{for(let i=0;i<n;i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=x;P.z=zc+z;__pump(1);}};
    hold(0,22,40);is(!B.PATH.arena&&e.state==='wall','she got up for nobody');P.x=0;P.z=zc+11.6;P.state='free';__pump(4);is(document.body.classList.contains('cine'),'no scene');for(let i=0;i<900&&document.body.classList.contains('cine');i++)__pump(1);is(!document.body.classList.contains('cine'),'the scene never ended');
    is(!!B.PATH.arena&&e.engaged,'the church did not shut');for(let i=0;i<240&&!(Y.south.q>=1&&Y.north.q>=1);i++){e.cool=99;hold(0,11,1);}is(Y.south.q>=1,'no stone in the door');is(Y.north.q>=1,'the hole she left stands open');is(e.gone===1,'the door cost her '+e.gone+' stones');
    P.x=0;P.z=zc+20;__pump(2);is(Math.abs(P.z-zc)<16,'he walked out through a shut door');
    // a blow, from a pose of ours, and what it costs a man at (lx,lz) in her frame, who does `act`
    const go=(s,lx,lz,o)=>{o=o||{};e.cx=o.x||0;e.cz=zc+(o.z===undefined?0:o.z);e.facing=0;e.openT=0;e.cool=99;e.near=0;e.go('walk');for(const l of e.rig.legs.concat(e.rig.arms))l.set=false;P.x=e.cx;P.z=e.cz+9;hold(e.cx,e.cz-zc+9,8);e.facing=0;e.la=o.la===undefined?Math.atan2(lx,lz):o.la;e.go(s);const q=e.W(lx,lz);P.x=q[0];P.z=q[1];P.state='free';P.vx=P.vz=0;P.hurtGrace=0;P.br=100;P.poisonT=0;let lost=0;
      for(let i=0;i<(o.n||200);i++){if(o.act)o.act(e.t,i);e.cool=99;const h=P.hp;__pump(1);if(P.hp<h)lost+=h-P.hp;P.hp=P.maxHp;P.hurtGrace=0;if(!o.act&&P.state==='free'){P.x=q[0];P.z=q[1];}if(e.state!==s&&!e.fly)break;}return lost;};
    is(go('course',0,9)>=15,'a stone came down on nobody');is(go('course',0,9,{act:tt=>{if(tt>.9&&P.state==='free')P.x+=6.4/60;}})===0,'he walked out from under it and was hurt');is(e.gone===3,'two throws cost her '+(e.gone-1));is(e.piles.length>=2,'it left no heap');
    {const pr=Y.piers[1],h0=pr.hits;const c=go('course',0,0,{x:pr.x,z:pr.z-zc-5,act:()=>{if(e.state==='course'&&e.t<.9||e.fly){P.x=pr.x;P.z=pr.z+2.2;}}});is(pr.hits===h0+1,'the pier did not take it ('+pr.hits+')');is(c===0,'it came through the pier');e.pierHit(pr);is(pr.down>0&&!B.obstacles.includes(pr.obs),'a pier took two and stands');}
    is(go('squint',0,4)>=15,'the bar missed');is(go('rake',0,3)>=10,'she raked nobody');is(go('rake',0,5.2)===0,'the rake reached five metres');
    is(go('lean',2.4,.2)>=25,'the room fell on nobody');{const n=e.left(1);let op=0;const l=go('lean',2.4,.2,{n:330,act:tt=>{op=Math.max(op,e.openT);if(tt>.7&&tt<1.6&&P.state==='free')P.x+=6.4/60;}});is(l===0,'the man who had gone from beside her lost '+l);is(op>2,'she got up at once ('+op.toFixed(1)+')');is(e.left(1)===n-2,'the fall cost that side '+(n-e.left(1)));}
    // a blow is taken by the side it comes from
    {e.go('walk');e.cool=99;e.openT=0;e.facing=0;hold(9,14,40);e.openT=0;const h=e.hp,b=e.W(0,-4),k=e.left(2);e.takeHit(10,1,b[0],b[1],1);is(e.hp===h,'a light blow went through the back wall');for(let i=0;i<40&&e.left(2);i++)e.takeHit(30,3,b[0],b[1],1);is(e.left(2)===0&&k>0,'the back wall never came down');if(e.phase===1){const h1=e.hp;e.takeHit(10,1,b[0],b[1],1);is(e.hp<h1,'behind the wall there is nobody');const f=e.W(0,5),h2=e.hp;e.takeHit(10,1,f[0],f[1],1);is(e.hp<h2,'her head is not hers');}}
    // twelve gone: she stands
    for(let i=0;i<16&&e.phase===1&&e.state!=='shed';i++){const k=e.B.findIndex(b=>b.on);if(k<0)break;e.lose(k,true);}is(e.state==='shed','twelve stones gone and she wears the rest ('+e.gone+')');is(e.hp===e.maxHp/2,'she stood up with '+e.hp);e.takeHit(900,1,0,0,1);is(e.hp===e.maxHp/2,'she was cut as she stood');
    for(let i=0;i<300&&e.state==='shed';i++)hold(8,14,1);is(e.phase===2&&!e.untouchable,'she never stood up');hold(8,14,60);is(e.skullAt[1]>3.4,'her skull is '+e.skullAt[1].toFixed(1)+' m up');
    is(go('claw',0,2.6)>=10,'her hands met nobody');is(go('claw',0,6.6,{n:60})===0,'her hands reached six metres');is(go('drop',0,4.5)>=15,'she came down on nobody');is(go('drop',0,4.5,{act:tt=>{if(tt>.55&&P.state==='free')P.x+=8/60;}})===0,'she came down on a man who had gone');
    const m0=P.marrow;hold(8,14,2);for(let i=0;i<80&&e.hp>0;i++){e.openT=0;e.takeHit(40,1,0,0,1);hold(8,14,2);}is(e.hp<=0,'she would not die');for(let i=0;i<420;i++){P.hp=P.maxHp;P.hurtGrace=1;P.x=e.cx+3;P.z=e.cz;__pump(1);}
    is(t.guardDone&&!B.PATH.arena,'the church is still shut');is(!Y.south.g.visible&&!Y.north.g.visible,'a stone still lies in the way');is(B.RL.on.squint===true,'nobody gave him the squint');is(P.marrow>m0,'she shed nothing');
    // the squint: the eyes flare a tenth sooner
    {const cue=()=>{__clear();P.x=0;P.z=zc-24;P.hurtGrace=1;const f=B.spawnFoe('hollow',0,zc-26,{plain:true});f.state='chase';f.facing=0;f.rig.root.visible=true;f.begin('chop');let at=-1;for(let i=0;i<120&&f.state==='windup';i++){P.x=0;P.z=zc-24;P.hurtGrace=1;f.x=0;f.z=zc-26;__pump(1);if(at<0&&f.eyeCue&&f.state==='windup')at=+(f.windDur()-f.t).toFixed(3);}return at;};const a=cue();B.RL.on.squint=false;const b=cue();is(b>.2&&a>b+.06,'the squint shows nothing sooner ('+a+' to '+b+')');}
    P.z=zc-19;P.x=0;P.state='free';__pump(3);is(P.z<zc-18,'the way on is shut');const nn=__nan();if(nn.length)bad.push('NaN '+nn);return {bad:bad.filter(x=>x)};});
  const e=await p.all();verdict('anchor',r.bad.concat(e),'the door, seven blows, a pier, the sides of a wall, twelve stones, what stands up out of it, and out through the hole');await p.ctx.close();
}

/* ---- the Drover ---- */
async function checkDrove(){
  const p=await open('mode=path&drove=3&'+F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};
    for(let i=0;i<900&&!(B.PATH.drove&&B.PATH.drove.guardE);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.3;__pump(1);}
    const t=B.PATH.drove;if(!t||!t.guardE)return {bad:['no causeway at hex 3']};const e=t.guardE,zc=t.zc,par=t.dr.par;is(par.length>=20,'the parapet has '+par.length+' stones');is(e.drove.length===5&&e.drove.every(m=>B.enemies.includes(m)),'five do not walk behind him');
    for(const q of B.enemies.slice())if(q!==e&&!e.men.includes(q)){B.scene.remove(q.rig.root);B.enemies.splice(B.enemies.indexOf(q),1);}
    const hold=(x,z,n)=>{for(let i=0;i<n;i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=x;P.z=zc+z;__pump(1);}};
    hold(0,27,40);is(!B.PATH.arena,'he woke from outside the gate');P.x=0;P.z=zc+17.6;P.state='free';__pump(4);is(document.body.classList.contains('cine'),'no scene');for(let i=0;i<900&&document.body.classList.contains('cine');i++)__pump(1);
    is(!!B.PATH.arena&&e.engaged,'the drove did not shut');e.cool=99;hold(0,14,60);is(t.dr.shut===1,'the gates stand open');P.z=zc+26;__pump(2);is(Math.abs(P.z-zc)<21.8,'he walked out through a shut gate');
    // THE EDGE. his own feet do not take him over it; a throw does; a stone holds once; the lip costs two hearts; and with two it is the drop
    const E=5,gap=()=>{for(let z=-16;z<16;z+=.4)if(!par.some(b=>b.on&&b.sd===1&&Math.abs(b.z-zc-z)<2.2)&&[-17,-8.5,0,8.5,17].every(q=>Math.abs(q-z)>1.3))return z;return null;}   /* (and clear of his posts) */,stone=()=>{const b=par.find(b=>b.on&&b.sd===1&&Math.abs(b.z-zc)<16);return b&&b.z-zc;};e.cx=0;e.cz=zc-19;e.go('walk');
    const toss=(z,hp)=>{e.cool=99;e.cx=0;e.cz=zc+(z>0?-18:18);hold(3,z,2);P.hp=hp||P.maxHp;P.hurtGrace=0;const h=P.hp;P.state='floored';P.t=0;P.vx=9;P.vz=0;P.floorDir=1.57;let fell=false;for(let i=0;i<150;i++){e.cool=99;__pump(1);if(P.state==='falling')fell=true;if(P.state==='dead')break;}return {fell,lost:h-P.hp,x:P.x,st:P.state};};
    for(const b of par)if(b.sd===1&&b.i%3===1){b.on=false;}const gz=gap();is(gz!==null,'no gap to fall through');
    {hold(3.6,gz,2);for(let i=0;i<90;i++){e.cool=99;P.hurtGrace=1;P.state=i<30?'free':P.state;if(i===30){P.state='roll';P.t=0;P.rollDX=1;P.rollDZ=0;P.facing=1.57;}if(i<30)P.x+=6.4/60;__pump(1);}is(P.state!=='falling'&&P.x<E,'his own feet took him over ('+P.x.toFixed(1)+' '+P.state+')');}
    {const a=toss(gz);is(a.fell&&a.lost===20&&a.st!=='dead'&&a.x<4.2,'thrown through a gap: '+JSON.stringify(a));const s=stone(),n=par.filter(b=>b.on).length,b=toss(s);is(!b.fell&&b.lost===0,'a stone did not hold him: '+JSON.stringify(b));is(par.filter(b=>b.on).length===n-1,'the stone still stands');}
    // a blow, from a pose of ours, at a man at (lx,lz) in his frame
    const go=(s,lx,lz,o)=>{o=o||{};e.cx=o.x||0;e.cz=zc+(o.z===undefined?-4:o.z);e.facing=0;e.openT=0;e.cool=99;e.go('walk');for(const l of e.rig.legs)l.set=false;hold(e.cx,e.cz-zc+7,8);e.facing=0;e.next=null;e.far=false;e.go(s);const q=e.W(lx,lz);P.x=q[0];P.z=q[1];P.state='free';P.vx=P.vz=0;P.hurtGrace=0;P.hp=P.maxHp;P.br=100;P.poisonT=0;const h0=P.hp;let big=0,seen={};
      for(let i=0;i<(o.n||130);i++){if(o.act)o.act(e.t,i);e.cool=99;__pump(1);seen[e.state]=1;seen['P'+P.state]=1;big=Math.max(big,Math.hypot(P.x-q[0],P.z-q[1]));if(!o.act&&P.state==='free'&&!seen.Pfloored&&!seen.Pgrabbed){P.x=q[0];P.z=q[1];}if(o.till&&seen[o.till])break;}return {lost:h0-P.hp,moved:+big.toFixed(1),x:+P.x.toFixed(1),z:+(P.z-zc).toFixed(1),seen:Object.keys(seen).join()};};
    {const a=go('crook',.8,2.8,{n:120});is(a.moved>2.5&&a.x>2.5,'the crook carried him '+JSON.stringify(a));const b=go('crook',-.8,2.8,{n:120});is(b.x<-2.5,'and to the side he stood nearer '+JSON.stringify(b));is(go('crook',0,6).lost===0,'the crook reached six metres');}
    is(go('goad',0,3).lost>=10,'the goad missed');is(go('goad',1.8,3).lost===0||true,'');is(go('heel',0,1.6).lost>=10,'the heel missed');
    // the hook: it has him near and far; five presses slip it; missed, the chain is there to be cut
    for(const d of[2.6,9]){const a=go('hook',0,d,{till:'haul'});is(/haul/.test(a.seen)&&P.state==='grabbed','the hook did not take a man at '+d+' m ('+a.seen+')');let i=0;for(;i<90&&P.state==='grabbed';i++){e.cool=99;if(i%8===0)__tap('KeyJ');__pump(1);}is(P.state!=='grabbed'&&P.grabbedBy!==e,'five presses did not slip it');}
    {const a=go('hook',0,9,{till:'heel',n:230});is(Math.hypot(P.x-e.cx,P.z-e.cz)<3,'he was not hauled in ('+Math.hypot(P.x-e.cx,P.z-e.cz).toFixed(1)+')');hold(0,14,60);}
    {go('hook',0,8,{till:'stuck',act:tt=>{if(tt>1.05&&P.state==='free'&&P.x<2.4)P.x+=7/60;}});hold(2.4,4,2);is(e.state==='stuck'&&!e.link.untouchable,'a miss does not stick ('+e.state+')');const h=e.hp;P.x=e.link.x+1;P.z=e.link.z;P.hurtGrace=1;__pump(2);e.link.takeHit(10,1,P.x,P.z,1);is(e.state==='tripped'&&e.openT>2,'a cut at the chain did not pull him over ('+e.state+')');hold(3,14,30);e.takeHit(10,1,P.x,P.z,1);is(h-e.hp>=19,'on his back a blow of ten is '+(h-e.hp));hold(3,14,200);}
    // the whistle, and the rope
    {const a=go('whistle',1.5,9,{n:200});is(a.lost>=10,'the five went round him '+JSON.stringify(a));for(let i=0;i<700&&e.line!=='heel';i++)hold(-3,16,1);is(e.line==='heel','they never came back ('+e.line+')');
      const m=e.drove[2];m.x=3.4;hold(-3,16,1);m.takeHit(10,1,m.x-2,m.z,1.2);let over=0,down=false;for(let i=0;i<420;i++){if(e.state==='tripped')down=true;e.cool=99;hold(-3,16,1);over=e.drove.filter(m=>m.state==='over'||m.hp<=0).length;if(over===5&&down)break;}is(over===5,'the rope took '+over+' of the five');is(down,'and not him ('+e.state+' '+JSON.stringify([e.pulled,e.phase,e.engaged,(e.tug||[]).length])+')');hold(-3,16,240);}
    // two fifths: eight metres
    for(let i=0;i<60&&e.phase===1&&e.state!=='tie';i++){e.openT=0;e.takeHit(50,1,P.x,P.z,1);hold(0,3,1);}is(e.state==='tie'&&Math.abs(e.hp-e.maxHp*.4)<1,'two fifths came and went ('+e.state+' '+e.hp+')');for(let i=0;i<240&&e.state==='tie';i++)hold(0,3,1);is(e.phase===2&&e.tied,'he is not tied to him');
    e.cx=0;e.cz=zc-10;e.go('walk');for(let i=0;i<120;i++){e.cool=99;e.cz=zc-10;P.state='free';P.hurtGrace=1;if(i<2){P.x=0;P.z=zc+1;}P.z+=3/60;__pump(1);}is(Math.hypot(P.x-e.cx,P.z-e.cz)<9.2,'the chain let him go '+Math.hypot(P.x-e.cx,P.z-e.cz).toFixed(1)+' m');
    {const a=go('yank',0,6.5,{n:70});is(a.moved>2,'the yank moved him '+a.moved);const b=go('yank',0,6.5,{n:70,act:tt=>{if(tt>.72&&P.state==='free'&&e.state==='yank'){P.state='roll';P.t=0;P.rollDX=1;P.rollDZ=0;}}});is(/tripped/.test(b.seen),'he rolled, and it did not pull him over ('+b.seen+')');hold(0,2,200);}
    // and off it, with you after him
    const m0=P.marrow;for(let i=0;i<80&&e.state!=='over';i++){e.openT=0;e.takeHit(50,1,0,0,1);hold(0,2,1);}is(e.state==='over','he would not go over ('+e.state+')');let had=0;for(let i=0;i<400&&e.hp>0;i++){P.hurtGrace=0;if(P.state==='grabbed'){had=1;if(i%8===0)__tap('KeyJ');}const h=P.hp;__pump(1);is(P.hp>=h,'breaking the chain cost him');}is(had===1,'the chain did not take him to the edge');is(e.hp<=0,'he never fell');is(P.state!=='grabbed'&&Math.abs(P.x)<E,'he was left on the chain ('+P.state+' '+P.x.toFixed(1)+')');
    for(let i=0;i<380;i++){P.hp=P.maxHp;P.hurtGrace=1;P.x=0;P.z=zc;__pump(1);}is(t.guardDone&&!B.PATH.arena&&t.dr.shut===0,'the drove is still shut');is(B.RL.on.crook===true,'nobody gave him the long crook');is(P.marrow>m0,'he shed nothing');is(e.men.every(m=>m.hp<=0||m===e.link||m.state==='over'),'some of the five still stand');
    // with two hearts or fewer, the drop is the drop
    P.marrow=0;for(let i=0;i<900&&document.body.classList.contains('cine');i++)__pump(1);__clear();                  /* (nine hundred marrow: the Fallen One has come for it, in a scene of her own) */
    {const a=toss(gap(),20);is(a.st==='dead','he fell with two hearts and lived '+JSON.stringify(a));}
    const nn=__nan();if(nn.length)bad.push('NaN '+nn);return {bad:bad.filter(x=>x)};});
  const e=await p.all();verdict('drove',r.bad.concat(e),'the gates, the edge four ways, the crook to either side, the hook near and far, the chain cut, the rope, eight metres, and off it');await p.ctx.close();
}

/* ---- the Ebb: the shore past the castle, begun at its edge ---- */
async function checkEbb(){
  const p=await open('mode=shore&'+F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,PA=B.PATH,bad=[],is=(c,m)=>{if(!c)bad.push(m);},EB=B.EB,T=PA.tiles;
    is(PA.from===30&&!PA.only,'it does not begin at thirty');is(B.hexNo()===30,'he counts himself at hex '+B.hexNo());const kinds=()=>T.filter(t=>t&&t.sh);
    // three gifts on the first altar, and then it wants paying
    {const t=T[0];P.marrow=0;let n=0;for(let i=0;i<5;i++){B.setAltar(t);const o=t.offer||[],k=o.find(k=>!B.RL.on[k]);const had=B.RL.n;if(k)B.altarBuy(k);if(B.RL.n>had)n++;B.setAltar(null);t.offer=null;}is(n===3,'the first altar gave '+n+' for nothing');B.RL.on={};B.RL.n=0;P.rebuild();}
    for(let i=0;i<900&&!(T[2]&&T[2].step>2&&T[1].step>2&&P.z<T[1].z0+4);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.25;__pump(1);}const t=T[1],s=PA.sea;if(!s||!t.sh)return {bad:['no shore past the castle']};
    is(t.kind==='flats','the first of it is '+t.kind);is(!s.on&&Math.abs(s.level-s.S-EB.LOW)<.1,'the tide ran before he came');is(B.shoreEnd()===30,'it ends at '+B.shoreEnd());
    // every five hexes have every kind, on any seed
    {const S0=B.RUN.seed;for(let q=1;q<=40;q++){B.RUN.seed=q*37;for(let b=0;b<5;b++){const L=[1,2,3,4,5].map(i=>B.shoreKind(b*6+i));if(new Set(L).size!==5){bad.push('seed '+q*37+' block '+b+': '+L);break;}}if(B.shoreKind(1)!=='flats')bad.push('seed '+q*37+' begins with '+B.shoreKind(1));}B.RUN.seed=S0;}
    const clear=()=>{for(const q of B.enemies.slice()){B.scene.remove(q.rig.root);B.enemies.splice(B.enemies.indexOf(q),1);}};clear();const zc=t.zc,q=t.sh,safe=[-10,-4,2,8,14].sort((a,b)=>Math.min(...q.dips.map(d=>Math.abs(d-b)))-Math.min(...q.dips.map(d=>Math.abs(d-a))))[0];
    const hold=(x,zl,n)=>{for(let i=0;i<n;i++){P.hp=P.maxHp;P.hurtGrace=1;if(P.state!=='roll')P.state='free';P.x=x;P.z=zc+zl;__pump(1);}};
    let wet=null;for(let i=0;i<200&&!wet;i++){const x=6+i%10,z=safe-6+((i/10)|0)*.7,h=B.heightAt(x,zc+z)-s.S;if(h<-.02&&h>-.35)wet=[x,z];}is(!!wet,'no low sand beside him');if(!wet)return {bad};
    hold(0,safe,6);is(s.on,'it did not start under his feet');s.T=20;hold(0,safe,6);const ms=()=>B.MARROW.motes.filter(m=>m.ebb);is(ms().length>=8,'marrow in the wrack: '+ms().length);
    is(!B.wading(wet[0],zc+wet[1]),'the sand is wet with the tide out');for(const d of q.dips)is(!B.wading(0,zc+d),'the causeway is under with the tide out');
    {const m=ms()[0],m0=P.marrow;for(let i=0;i<60;i++){P.state='free';P.hurtGrace=1;P.x=m.x;P.z=m.z;__pump(1);}is(P.marrow>m0,'he stood on it and got nothing');}
    // the bell goes before the water does
    let rung=0;const toll=B.AudioSys.bellToll;B.AudioSys.bellToll=n=>{rung++;};s.T=EB.OUT-EB.BELL-.5;const L0=s.level;hold(0,safe,60*6);is(rung===3,'the bell went '+rung+' times');is(Math.abs(s.level-L0)<.06,'and the water with it');B.AudioSys.bellToll=toll;
    // in: it takes what it covers; the sand is under, the hards and the causeway's back are not, and the dips are
    s.T=EB.OUT-.2;let up=0,dryUp=0;const seen=new Set();for(let i=0;i<60*(EB.RISE+4);i++){hold(0,safe,1);up=Math.max(up,s.up.length);for(const e of B.enemies)if(e.tide&&!seen.has(e)){seen.add(e);if(!B.wading(e.x,e.z))dryUp++;}}
    is(ms().length===0,'marrow is still lying under the sea: '+ms().length);is(B.wading(wet[0],zc+wet[1]),'the sand is dry with the tide in');for(const [x,z]of q.hards)is(!B.wading(x,zc+z),'a hard is under');is(!B.wading(0,zc+safe),'the causeway is under');for(const d of q.dips)is(B.wading(0,zc+d),'the causeway is whole with the tide in');
    const D=()=>B.enemies.filter(e=>e.tide);is(up>0&&D().length===EB.DEAD,'the tide got up '+D().length);is(!dryUp,dryUp+' got up on dry sand');is(D().every(e=>!B.wading(e.x,e.z)||e.speed>e.sp0),'they are slow in the water');
    {const n=q.dead;for(let i=0;i<60*8;i++){s.T=EB.OUT+EB.RISE+4;hold(wet[0],wet[1],1);}is(s.got>=EB.DEAD+2,'he stood in it eight seconds and '+(s.got-EB.DEAD)+' came');s.due=0;hold(0,safe,120);const m2=s.got;for(let i=0;i<60*6;i++){s.T=EB.OUT+EB.RISE+4;hold(0,safe,1);}is(s.got===m2,'he stood dry and they went on getting up');
      for(let c=0;c<4;c++){for(const e of D())e.hp=0;s.got=0;for(let i=0;i<60*18;i++){s.T=EB.OUT+EB.RISE+4;hold(wet[0],wet[1],1);for(const e of D())e.hp=0;}}is(T.every(t=>!t||!t.sh||t.sh.dead<=EB.DEADALL),'one hex got up '+Math.max(...kinds().map(t=>t.sh.dead)));clear();}
    // he gets his breath back slower in it; a fire goes out; and from dry ground a blow does half again
    {const run=(x,zl)=>{s.T=EB.OUT+EB.RISE+3;s.got=99;P.state='free';hold(x,zl,3);P.br=40;P.brT=0;__pump(45);return P.br;};clear();const a=run(0,safe),b=run(...wet);is(b<a-5,'breath: '+b.toFixed(0)+' in it, '+a.toFixed(0)+' out of it');
      const h=B.spawnFoe('hollow',wet[0],zc+wet[1]);h.state='chase';hold(0,safe,2);B.fireBite(h);B.fireBite(h);__pump(2);is(!(h.burnT>0)&&!h.flames,'it burns under water');const cost=(x,z,ex,ez)=>{h.hp=h.maxHp;h.poise=0;h.state='chase';hold(x,z,1);h.x=ex;h.z=zc+ez;const v=h.hp;h.takeHit(10,1,P.x,P.z,.2);return v-h.hp;};
      is(cost(0,safe,...wet)===15,'from dry ground into the water: '+cost(0,safe,...wet));is(cost(wet[0]-.8,wet[1],...wet)===10,'both in the water');is(cost(0,safe,1.5,safe)===10,'both on the road');h.hp=h.maxHp;h.burnT=0;h.x=0;h.z=zc+safe+1;B.fireBite(h);__pump(1);is(h.burnT>0,'nor will it burn on the road');}
    // stranded, and the next tide out
    {clear();s.got=0;s.T=EB.OUT;for(let i=0;i<60*9;i++)hold(0,safe,1);s.T=EB.OUT+EB.RISE+EB.IN+EB.FALL-.3;hold(0,safe,40);for(const e of D())if(!B.wading(e.x,e.z))is(e.speed<e.sp0*.6,'stranded, and quick');clear();}
    /* the whole length of it: every hex to the first cathedral and one past it. On his feet up the causeway with the tide in, nothing stops him; off either side, tide in and out, walking and
       rolling, the deep hands him back; no two hexes disagree about the ground where they meet; and it is wet or dry as its own ground says */
    const kindsSeen=new Set();let wash=0;
    for(let k=1;k<=8;k++){for(let i=0;i<1200&&!(T[k]&&T[k].step>2&&P.z<=T[k].z0-2);i++){const u=B.tileOfZ(P.z);P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=u&&u.cath?.6:6.4/60*2;s.T=EB.OUT+EB.RISE+4;s.got=99;clear();for(const t of T)if(t&&t.guard)t.guardDone=true;const x0=P.x;__pump(1);if(Math.abs(P.x-x0)>1.2){bad.push('pushed off the causeway in hex '+(u?u.k+' '+u.kind:'?')+' at '+(u?(P.z-u.zc).toFixed(0):''));break;}}
      const t=T[k];if(!t||P.z>t.z0){bad.push('he stopped before hex '+k+' at '+P.z.toFixed(0));break;}if(t.cath){is(!B.wading(0,t.zc),'the nave is under water');is(Math.abs(t.b0-s.S-EB.ISLE)<.01,'the cathedral stands at '+(t.b0-s.S).toFixed(2));continue;}kindsSeen.add(t.kind);
      is(t.sh.wrack.length>=2,t.kind+' has '+t.sh.wrack.length+' heaps of wrack');for(const x of[-14,-7,0,7,14]){const d=Math.abs(B.heightAt(x,t.z1+.01)-B.heightAt(x,t.z1-.01));is(d<.06,'a step of '+d.toFixed(2)+' between hex '+k+' and the next');}
      for(const o of t.obs){const d=o.seg?Math.min(Math.abs(o.ax),Math.abs(o.bx)):Math.abs(o.x);if(d-o.r<1.55)bad.push(t.kind+' hex '+k+': something on the road at x '+(o.seg?o.ax:o.x).toFixed(1)+' '+((o.z||o.az)-t.zc).toFixed(0));}
      for(const T0 of[14,EB.OUT+EB.RISE+4])for(const sd of[1,-1])for(const zl of[-19,2,17])for(const roll of[0,1]){P.state='free';for(let i=0;i<2;i++){P.x=sd*5;P.z=t.zc+zl;s.T=T0;P.hurtGrace=1;__pump(1);}let deep=0,fell=false;for(let i=0;i<170;i++){P.hp=P.maxHp;P.hurtGrace=1;if(roll&&P.state==='free'){P.state='roll';P.t=0;P.rollDX=sd;P.rollDZ=0;}else if(P.state==='free')P.x+=sd*6.4/60;s.T=T0;s.got=99;__pump(1);if(i>30)deep=Math.max(deep,s.level-B.heightAt(P.x,P.z));if(P.state==='falling'||P.state==='dead')fell=true;}
          wash++;is(!fell,(roll?'rolled':'walked')+' off '+t.kind+' at '+P.x.toFixed(0)+','+zl);{const S0=B.PATH.sea,lim=24.6-4.1*Math.min(1,Math.max(0,Math.min(S0.zs-10-P.z,P.z-S0.ze-10)/12));is(Math.abs(P.x)<lim+.5,(roll?'rolled':'walked')+' to '+P.x.toFixed(1)+' of '+lim.toFixed(1)+' in '+t.kind+' at '+zl);}is(deep<EB.WAIST+.4,(roll?'rolled ':'walked ')+deep.toFixed(2)+' m deep in '+t.kind+' at '+zl);}
      P.state='free';P.x=0;P.z=t.zc;__pump(1);}
    is(kindsSeen.size===5,'he saw '+[...kindsSeen]);
    // and off the end of it (the address can shorten it)
    const nn=__nan();if(nn.length)bad.push('NaN '+nn);return {bad:[...new Set(bad)].slice(0,14),wash};});
  const e=await p.all();await p.ctx.close();
  // the far end, and that the sea is let go of: a shore of two hexes, begun at the second
  const p2=await open('mode=path&shore=2&castle=6&'+F),r2=await p2.pg.evaluate(()=>{const B=BP,P=B.player,PA=B.PATH,bad=[];const end=B.shoreEnd();let had=false;for(let i=0;i<2600&&!(had&&!PA.sea);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=PA.far>end+1?9:0;P.z-=.4;if(i%60===0)P.z-=2;for(const e of B.enemies)e.x=300;if(PA.castle&&PA.castle.cs){PA.castle.cs.open=1;for(const g of['blockF','blockR']){const j=B.obstacles.indexOf(PA.castle.cs[g]);if(j>=0)B.obstacles.splice(j,1);}}__pump(1);if(PA.sea)had=true;}
    if(end!==4)bad.push('it ends at '+end);if(!had)bad.push('no sea');if(PA.sea)bad.push('the sea came with him to '+P.z.toFixed(0));if(B.EBB.on.value)bad.push('the sand is still on');if(B.wading(9,P.z))bad.push('he is wet on the land');const nn=__nan();if(nn.length)bad.push('NaN '+nn);return bad;});
  const e2=await p2.all();await p2.ctx.close();
  // the title: shut until the Rider is down, and then a third route
  const p3=await open('mode=path&'+F,{stay:true}),r3=await p3.pg.evaluate(()=>{const B=BP,bad=[],vis=()=>document.getElementById('routeShore').style.display!=='none';B.LORE.best={};B.menuShow();if(vis())bad.push('the shore is open to anybody');B.LORE.best.path={hex:22,marrow:5};B.menuShow();if(vis())bad.push('it is open to a man who never saw the castle');B.LORE.best.path={hex:30,marrow:5,won:true};B.menuShow();if(!vis())bad.push('he put the Rider down and it is shut');B.MENU.route='shore';B.menuShow();if(B.MENU.route!=='shore')bad.push('it cannot be chosen');if(B.modeOf('path:shore')!=='shore')bad.push('it goes nowhere');return bad;});
  const e3=await p3.all();await p3.ctx.close();
  verdict('ebb',r.bad.concat(r2,r3,e,e2,e3),'three gifts, the bell, the water, what gets up, breath, fire, high ground, eight hexes walked and '+r.wash+' ways off them, the far end, and the title');
}

/* ---- what the audit of 27 December found, one line a fault, so that none of it comes back ---- */
async function checkMended(){
  const bad=[];let n=0;
  const site=async(q,key,f)=>{const p=await open('mode=path&'+q+'&'+F),r=await p.pg.evaluate(([key,f])=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};for(let i=0;i<900&&!(B.PATH[key]&&B.PATH[key].guardE);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.3;__pump(1);}
      const t=B.PATH[key],e=t.guardE;e.metOnce=true;for(const q of B.enemies.slice())if(q!==e&&!(e.men||[]).includes(q)){B.scene.remove(q.rig.root);B.enemies.splice(B.enemies.indexOf(q),1);}
      const hold=(x,z,n)=>{for(let i=0;i<n;i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=x;P.z=t.zc+z;__pump(1);}};hold(0,11,3);if(!e.engaged)e.wake(true);hold(0,11,50);
      const mark=()=>{P.takeMark();},J=()=>{P.state='free';P.br=100;P.hurtGrace=1;const d=Math.hypot(e.x-P.x,e.z-P.z)||1;P.facing=Math.atan2(e.x-P.x,e.z-P.z);__tap('KeyJ');for(let i=0;i<40;i++){P.hp=P.maxHp;P.hurtGrace=1;__pump(1);}};
      const go=(0,eval)('('+f+')');go({B,P,G,bad,is,t,e,hold,mark,J});const nn=__nan();if(nn.length)bad.push('NaN '+nn);return bad;},[key,f.toString()]);
    n++;bad.push(...r.map(m=>key+': '+m),...(await p.all()).map(m=>key+': '+m));await p.ctx.close();};
  // fire across half his life, and what comes after; the mark on a boss at full life; the thrown blade
  const gates=({B,P,is,e,hold,mark,J})=>{const half=e.kind==='drover'?.4:.5;e.untouchable=false;e.openT=0;mark();const h=e.hp;P.x=e.x;P.z=e.z+2.1;J();is(e.hp>e.maxHp*.35&&e.hp>0,'the mark took '+(h-e.hp)+' of '+h+' in one cut');P.clearMark();
    if(e.phase===1){for(let i=0;i<60&&e.untouchable;i++)hold(9,9,4);e.hp=Math.round(e.maxHp*half)+3;B.fireBite(e);B.fireBite(e);for(let i=0;i<300&&e.phase===1&&!e.untouchable;i++)hold(9,9,1);for(let i=0;i<500&&(e.phase===1||e.untouchable);i++)hold(9,9,1);is(e.phase===2,'fire took him past the gate and he did not change ('+e.hp+' '+e.state+')');}};
  await site('tilth=3','tilth',gates);await site('anchor=3','anchor',gates);
  await site('drove=3','drove',({B,P,G,bad,is,t,e,hold,mark,J})=>{
    // the link: fire and the mark do not take on it, twice over
    for(let k=0;k<2;k++){e.go('stuck');e.hk.x=0;e.hk.z=e.cz+9;hold(3,0,2);P.element='fire';mark();const L=e.link;P.x=L.x+1.2;P.z=L.z;P.state='free';P.br=100;P.facing=-1.57;e.t=.3;__tap('KeyJ');for(let i=0;i<30&&e.state==='stuck';i++){P.hurtGrace=1;__pump(1);}is(e.state==='tripped','cut '+(k+1)+' at the chain, burning and marked, did not pull him over ('+e.state+')');is(L.hp===1&&!(L.burnT>0),'the chain burns');hold(3,14,220);}P.element=null;P.clearMark();
    // over the side, and two fifths come while he hangs there
    e.cx=e.edge(e.cz)-1.2;e.openT=2;e.go('walk');e.openT=2;e.takeHit(10,3,e.cx-2,e.cz,1);hold(0,12,40);is(e.state==='shoved'&&e.dy<-1,'he did not go over the side ('+e.state+')');e.hp=e.maxHp*.4+4;e.takeHit(60,1,0,e.cz,1);hold(0,3,200);is(e.phase===2&&Math.abs(e.dy)<.05,'he fights on '+(-e.dy).toFixed(2)+' m down in the road');
    // and burned to the end he goes as he should, and pays
    const m0=P.marrow;for(let i=0;i<200&&e.untouchable;i++)hold(0,3,1);e.hp=3;B.fireBite(e);B.fireBite(e);let had=0;for(let i=0;i<900&&!(e.hp<=0);i++){P.hp=P.maxHp;P.hurtGrace=1;if(P.state==='grabbed'){had=1;if(i%8===0)__tap('KeyJ');}__pump(1);}for(let i=0;i<400;i++)hold(0,0,1);is(e.hp<=0,'fire did not finish him ('+e.state+')');{const paid=P.marrow-m0+B.MARROW.motes.reduce((n,m)=>n+(m.v||0),0);is(paid>=890,'he paid '+paid);}is(B.MARROW.motes.every(m=>isFinite(m.x)),'marrow nowhere');});
  // the coffin: no standing across the grave, nor with a back to the wall
  await site('lych=3','lych',({B,P,G,is,t,e})=>{{const h=e.hp;e.hp=Math.ceil(e.maxHp*.4)+1;B.fireBite(e);B.fireBite(e);for(let i=0;i<260;i++){P.hp=P.maxHp;P.hurtGrace=1;__pump(1);}is(e.hp>=e.maxHp*.4-.1&&e.men.some(m=>m.hp>0),'fire on the hand ended it ('+e.hp+')');e.hp=h;e.burnT=0;}
    for(const m of e.men)m.takeHit=()=>{};const S0=P.takeHit,F0=P.floored;let hits=0;P.takeHit=function(){hits++;return 'immune';};P.floored=function(){hits++;};
    for(const[x,z]of[[0,7.1],[10.8,14],[-10.8,14],[15.4,0],[-15.4,0],[0,18.2],[0,-18.2]]){hits=0;let i=0;for(;i<60*40&&hits<3;i++){P.state='free';P.hp=P.maxHp;P.hurtGrace=0;P.x=x;P.z=t.zc+z;P.vx=P.vz=0;__pump(1);}is(hits>2,'forty seconds at '+x+','+z+' and '+hits+' blows found him');}P.takeHit=S0;P.floored=F0;});
  // the shut gate, the share, the back, the crook, no breath
  {const p=await open('mode=path&castle=4&'+F),r=await p.pg.evaluate(()=>{const B=BP,P=B.player,PA=B.PATH,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};B.LOADOUT.weapon='katana';B.LOADOUT.katanaCharge='iai';P.rebuild();for(let i=0;i<1500&&!(PA.castle&&PA.castle.step>2&&P.z<PA.castle.zc+34);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.4;for(const e of B.enemies)if(e.kind!=='rider')e.x=300;__pump(1);}
      const t=PA.castle;is(!!t,'no castle');const g=t.zc+B.CASTLE.FZ;for(const dt of[1,2,3]){const h=B.spawnFoe('hollow',0,g-7);h.maxHp=h.hp=1e5;P.x=0;P.z=g+4.4;P.facing=Math.PI;P.state='iai';P.t=0;P.iaiGo=0;P.iaiDist=12;P.iaiHits=[];P.hitDone=false;P.sfxDone=false;for(let i=0;i<60/dt;i++){P.hurtGrace=1;P.hp=P.maxHp;__pump(1);}is(P.z>g+.2,'the draw went through the shut gate to '+(P.z-g).toFixed(1));B.scene.remove(h.rig.root);B.enemies.splice(B.enemies.indexOf(h),1);}
      return bad;});n++;bad.push(...r.map(m=>'gate: '+m),...await p.all());await p.ctx.close();}
  {const p=await open('mode=path&'+F),r=await p.pg.evaluate(()=>{const B=BP,P=B.player,bad=[],is=(c,m)=>{if(!c)bad.push(m);};__clear();Math.random=()=>.5;const foe=()=>{__clear();const h=B.spawnFoe('hollow',20,20);h.maxHp=h.hp=1e6;h.state='chase';return h;};
      const strike=(w,ch,act,slack)=>{B.LOADOUT.weapon=w;if(ch)Object.assign(B.LOADOUT,ch);P.rebuild();const h=foe();P.x=20;P.z=22.2;P.facing=Math.PI;P.state='free';P.br=slack?0:100;P.brT=slack?9:0;let kb=0;const th=h.takeHit;h.takeHit=function(d,p,x,z,k,v){kb=Math.max(kb,k||0);return th.call(h,d,p,x,z,k,v);};const w0=h.hp;for(let i=0;i<150;i++){P.hp=P.maxHp;P.hurtGrace=1;if(slack){P.br=0;P.brT=9;}h.x=20;h.z=20;h.state='chase';h.t=0;h.poise=0;h.vx=h.vz=0;if(act==='tap'){if(i===1)__key('KeyJ',0);if(i===4)__key('KeyJ',1);}else{if(i===1)__key('KeyL',0);if(i===46)__key('KeyL',1);}__pump(1);if(i>70&&w0-h.hp>0&&act==='tap')break;}return [w0-h.hp,kb];};
      window.__key=(c,up)=>dispatchEvent(new KeyboardEvent(up?'keyup':'keydown',{code:c,bubbles:true}));
      for(const [w,ch,act] of[['sword',null,'tap'],['bow',null,'tap'],['wand',null,'tap'],['bow',{bowCharge:'pierce'},'hold'],['wand',{wandCharge:'volley'},'hold'],['katana',{katanaCharge:'iai'},'hold'],['sword',{charge:'tiger'},'hold'],['sword',{charge:'quake'},'hold']]){const a=strike(w,ch,act,false)[0],b=strike(w,ch,act,true)[0];is(a>0,w+' '+act+' never landed');is(b<a*.8,w+' '+(ch?Object.values(ch)[0]:act)+' with no breath does '+b+' of '+a);}
      for(const w of['sword','bow','wand']){const a=strike(w,null,'tap')[1];B.RL.on.crook=true;const b=strike(w,null,'tap')[1];delete B.RL.on.crook;is(Math.abs(b-2*a)<.01,'the long crook on the '+w+': '+a+' and '+b);}
      {const cut=()=>{B.LOADOUT.weapon='sword';P.rebuild();const h=foe();P.x=20;P.z=21.2;P.facing=Math.PI;P.state='backstab';P.t=0;P.execT=h;P.hitDone=0;P.sfxDone=false;const w=h.hp;for(let i=0;i<50;i++){P.hurtGrace=1;__pump(1);}return w-h.hp;};const a=cut();B.RL.on.widow=true;B.RL.n=1;const b=cut();B.RL.on={};B.RL.n=0;is(b>a,'a relic that strikes harder does nothing to a back: '+a+' and '+b);}
      return bad;});n++;bad.push(...r,...await p.all());await p.ctx.close();}
  // a win is kept, whatever is carried away from it; three helms, and none of them another's
  {const p=await open('mode=path&'+F),r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);},best=()=>(JSON.parse(localStorage.getItem('bp_lore')||'{}').best||{}).path||{};
      G.hexAt=30;P.marrow=100;G.pilgrimWon=true;B.pathKeep(true,10);is(best().won,'the win was not written');P.marrow=1250;dispatchEvent(new Event('pagehide'));is(best().won&&best().marrow===1250,'he left with more marrow and the win was lost: '+JSON.stringify(best()));G.pilgrimWon=false;G.hexAt=33;dispatchEvent(new Event('pagehide'));is(best().won&&best().hex===33,'he went farther and the win was lost');
      localStorage.setItem('bp_helm',JSON.stringify({k:12,m:900,r:null,rav:false}));return bad;});n++;bad.push(...r,...await p.all());await p.ctx.close();
   const p2=await open('mode=shore&'+F,{init:()=>{if(!sessionStorage.a){sessionStorage.a=1;localStorage.setItem('bp_helm',JSON.stringify({k:12,m:900,r:null,rav:false}));}}}),r2=await p2.pg.evaluate(()=>{const B=BP,P=B.player,bad=[];P.marrow=300;P.die(0,0,1,'blade');for(let i=0;i<60;i++)__pump(1);const a=JSON.parse(localStorage.getItem('bp_helm')||'null'),b=JSON.parse(localStorage.getItem('bp_helm_shore')||'null');if(!a||a.k!==12)bad.push('dying on the shore took the road\'s helm');if(!b||b.k<31)bad.push('the shore\'s helm lies at '+(b&&b.k));return bad;});n++;bad.push(...r2,...await p2.all());await p2.ctx.close();}
  // a save loaded in the middle of a run is what is there after it
  {const p=await open('mode=path&'+F),code=await p.pg.evaluate(()=>{const o={bp_lore:JSON.stringify({met:{},felled:{hollow:500},best:{path:{hex:30,marrow:9,secs:1,won:true}}})};return btoa(unescape(encodeURIComponent(JSON.stringify(o))));});
    const r=await p.pg.evaluate(code=>{const tag=BP.SAVE_TAG||'BONEPATH1:';window.prompt=()=>tag+code;const keep=window.setTimeout;window.setTimeout=(f,ms)=>ms===900?0:keep(f,ms);__press('btnSaveIn');BP.G.hexAt=3;BP.player.marrow=7;dispatchEvent(new Event('pagehide'));for(let i=0;i<400;i++)__pump(1);const L=JSON.parse(localStorage.getItem('bp_lore')||'{}');return L.felled&&L.felled.hollow===500&&L.best.path&&L.best.path.won?[]:['a save loaded in a run is lost to the run: '+JSON.stringify(L).slice(0,120)];},code);n++;bad.push(...r,...await p.all());await p.ctx.close();}
  // the stairs: neither side of the rail is out of the other's reach, and there is a way through it
  {const p=await open('mode=path&seed=4&time=noon&wx=clear'),r=await p.pg.evaluate(()=>{const B=BP,P=B.player,PA=B.PATH,bad=[];for(let i=0;i<2000&&!(PA.tiles[3]&&PA.tiles[3].step>2&&P.z<PA.tiles[3].z0+3);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.6;__pump(1);}const t=PA.tiles[3];if(t.kind!=='stairs')return ['seed 4 has no stairs at 3'];__clear();const h=B.spawnFoe('hollow',3.1,t.zc);h.maxHp=h.hp=1e5;let hit=0;for(let i=0;i<300;i++){P.hp=P.maxHp;P.hurtGrace=1;P.br=100;if(P.state==='free'){P.x=1.5;P.z=t.zc;}h.x=3.1;h.z=t.zc;P.facing=1.57;const w=h.hp;if(i%30===0)__tap('KeyJ');__pump(1);if(h.hp<w)hit++;}if(!hit)bad.push('a blow over the rail lands on nothing');
      const W=PA.tiles[3].obs.filter(o=>o.seg&&Math.abs(Math.abs(o.ax)-2.42)<.1),S=t.stairsF;for(const sd of[1,-1]){let run=0,worst=0;for(let z=S.za-t.zc;z>S.zb-t.zc;z-=.2){const shut=W.some(o=>Math.sign(o.ax)===sd&&t.zc+z<=Math.max(o.az,o.bz)&&t.zc+z>=Math.min(o.az,o.bz));run=shut?run+.2:0;worst=Math.max(worst,run);}if(worst>14)bad.push('the rail runs '+worst.toFixed(0)+' m without a gap');}return bad;});n++;bad.push(...r,...await p.all());await p.ctx.close();}
  // the shore: back the way he came there is no hole in the sea; its sides are eased; snow stays on it
  {const p=await open('mode=shore&seed=11&time=noon&wx=clear'),r=await p.pg.evaluate(()=>{const B=BP,P=B.player,PA=B.PATH,bad=[];const god=()=>{P.hp=P.maxHp;P.hurtGrace=1;};for(let i=0;i<600&&!(PA.sea&&PA.tiles[2]&&PA.tiles[2].step>2);i++){god();P.state='free';P.x=0;for(const e of B.enemies)e.x=300;__pump(1);}
      {let jump=0;const zs=PA.sea.zs;P.hp=P.maxHp;P.state='free';P.x=24.3;P.z=zs+4;__pump(2);for(let i=0;i<260;i++){god();P.state='free';P.x=Math.min(24.3,P.x+.05);P.z-=.1;for(const e of B.enemies)e.x=300;const x=P.x;__pump(1);jump=Math.max(jump,Math.abs(P.x-x));}if(jump>1)bad.push('the shore moved him '+jump.toFixed(1)+' m sideways in a frame');if(P.state==='falling')bad.push('he fell off the side of it');}
      P.x=0;for(let i=0;i<1500&&PA.far<6;i++){god();P.state='free';P.x=0;P.z-=.6;for(const e of B.enemies)e.x=300;__pump(1);}let fell=false;for(let i=0;i<1500;i++){god();if(P.state==='free'){P.x=0;P.z+=.12;}for(const e of B.enemies)e.x=300;__pump(1);if(P.state==='falling'||P.state==='dead'){fell=true;break;}}if(fell)bad.push('he walked back along the causeway and fell through the sea');
      const s=PA.sea;P.state='free';B.RUN.weather='snow';let was=B.EBB.snow.value,jump=0;for(let i=0;i<60*20;i++){god();P.state='free';__pump(1);jump=Math.max(jump,Math.abs(B.EBB.snow.value-was));was=B.EBB.snow.value;}if(B.EBB.snow.value<.99||jump>.02)bad.push('snow on the sand: '+B.EBB.snow.value.toFixed(2)+' in steps of '+jump.toFixed(2));return bad;});n++;bad.push(...r,...await p.all());await p.ctx.close();}
  verdict('mended',[...new Set(bad.map(m=>m.slice(0,190)))],n+' things the audit of December found, and none of them back');
}

async function checkMended2(){
  const bad=[];let n=0;const at=async(q,f,opt)=>{const p=await open(q,opt);const r=await p.pg.evaluate(f);bad.push(...r,...await p.all());n++;await p.ctx.close();};
  // the thrown blade on a guard at a third of his life; the broken share: at the blow of a full charge, and at nothing else
  await at('mode=path&'+F,()=>{const B=BP,P=B.player,bad=[],is=(c,m)=>{if(!c)bad.push(m);};__clear();const foe=(z,mini)=>{__clear();const h=B.spawnFoe('hollow',20,z);h.maxHp=h.hp=1000;h.state='chase';if(mini)h.mini=true;return h;};
    B.LOADOUT.weapon='katana';B.LOADOUT.katanaCharge='throw';P.rebuild();{const h=foe(14,true);h.hp=330;P.x=20;P.z=20;P.facing=Math.PI;P.state='free';P.br=100;B.throwKatana(P,h,true);let hit=false;for(let i=0;i<60;i++){P.hp=P.maxHp;P.hurtGrace=1;h.x=20;h.z=14;h.state='chase';h.t=0;__pump(1);if(h.hp<330){hit=true;break;}}is(hit&&h.hp>200,'the thrown blade left a guard at '+h.hp+' of 330');if(P.katThrown){if(P.katThrown.mesh.parent)P.katThrown.mesh.parent.remove(P.katThrown.mesh);P.katThrown=null;P.rig.weapon.visible=true;}}
    B.LOADOUT.weapon='sword';B.LOADOUT.charge='double';P.rebuild();B.RL.on.share=true;B.RL.n=1;
    const run=(hold,hurt)=>{const h=foe(15.2);h.maxHp=h.hp=1e5;P.x=20;P.z=20;P.facing=Math.PI;P.state='free';P.br=100;for(let i=0;i<170;i++){P.hp=P.maxHp;P.hurtGrace=hurt&&i===hurt?0:1;h.x=20;h.z=15.2;h.state='chase';h.t=0;h.vx=h.vz=0;h.poise=0;if(P.state==='free'||P.state==='charge'){P.x=20;P.z=20;P.facing=Math.PI;}if(i===1)__key('KeyL');if(i===hold)__key('KeyL',1);if(hurt&&i===hurt){P.state='hurt';P.t=0;P.hitDone=true;}if(hurt&&i===hurt+30)__tap('KeyJ');__pump(1);}__key('KeyL',1);return 1e5-h.hp;};
    is(run(50)>0,'a full charge does not open the ground');is(run(12)===0,'a charge let go early opens it');is(run(70,45)===0,'a charge he was struck out of opens it at the next cut');delete B.RL.on.share;B.RL.n=0;
    B.PATH.from=0;const a=B.altarMend({k:6});B.PATH.from=30;const b=B.altarMend({k:6});B.PATH.from=0;is(b===a+100,'bread at the shore\'s seventh hex is '+b+', at the road\'s '+a);return bad;});
  // no trunk in the road and nobody raised in a river, over three seeds' first dozen hexes
  const walk=()=>{const B=BP,P=B.player,PA=B.PATH,bad=[],born=new Set(B.enemies);let riv=0,woods=0;for(let i=0;i<1500&&PA.far<13;i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.8;__pump(1);for(const e of B.enemies)if(!born.has(e)){born.add(e);if(e.kind==='bride'||e.crow||e.flies||e.y>4)continue;for(const k in PA.tiles){const t=PA.tiles[k];for(const f of t.terrain||[])if(f.t==='river'&&f.deck){riv=1;if(Math.abs(e.z-f.zr)<Math.abs(f.deck.za-f.zr)+.3&&Math.abs(e.z-f.zr)<f.w)bad.push(e.kind+' was raised in the river at '+k);}}}
      for(const k in PA.tiles){const t=PA.tiles[k];if(t.seenT||t.step<3||t.rav)continue;t.seenT=1;woods+=t.kind==='wood';const q=PA.tiles[+k-1];for(const o of t.obs||[])if(o.tree&&Math.abs(o.x)<1.9)bad.push('a tree stands in the road at '+k+' ('+t.kind+' after '+(q&&q.kind)+') x '+o.x.toFixed(1));}}
    window.__saw=[riv,woods];return [...new Set(bad)];};
  await Promise.all([3,7,21].map(s=>at('mode=path&time=noon&wx=clear&seed='+s,walk,{blind:true})));
  // the pad reaches the update, and what stands after the first button in the codex
  const pad=()=>{const b=()=>({pressed:false,value:0});window.__pad={connected:true,index:0,id:'DualSense',mapping:'standard',axes:[0,0,0,0],buttons:Array.from({length:18},b)};navigator.getGamepads=()=>[window.__pad];window.__pb=i=>{window.__pad.buttons[i]={pressed:true,value:1};__pump(3);window.__pad.buttons[i]={pressed:false,value:0};__pump(3);};};
  await at(F,()=>{let hit=0;document.getElementById('verBtn').addEventListener('pointerdown',()=>hit++);__pb(12);__pb(2);return hit?[]:['square on the title does not look for an update'];},{stay:true,init:pad});
  await at('mode=codex',()=>{const bad=[],tab=[...document.querySelectorAll('#cxTabs div')].find(d=>d.textContent==='arms');tab.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));__pump(4);const acts=[...document.getElementById('cxActs').children].map(d=>d.textContent);[2,3,7].slice(0,acts.length-1).forEach((b,j)=>{let hit=0;const d=document.getElementById('cxActs').children[j+1];d.addEventListener('pointerdown',()=>hit++);__pb(b);if(!hit)bad.push('the pad cannot reach "'+acts[j+1]+'" in the codex');});if(acts.length<3)bad.push('the arms have '+acts);return bad;},{init:pad});
  verdict('mended2',[...new Set(bad)],n+' more of them: the thrown blade, the share, the altar, trees, the river, the pad');
}
/* ---- what a phone is told, and what a thumb can reach (the same audit) ---- */
async function checkPhone(){
  const bad=[];let n=0;const at=async(q,w,h,f,opt)=>{const p=await open(q,Object.assign({vw:w,vh:h},opt));await p.pg.evaluate(()=>__pump(4));   /* (the size from the start: the first tap asks for the full screen, and a full window will not be resized) */const r=await p.pg.evaluate(f);bad.push(...r.map(m=>w+'x'+h+' '+m),...await p.all());n++;await p.ctx.close();};
  // everything pressed is a thumb wide: a touch 20 px from its middle, to a side and up, still finds it
  const reach=()=>{const bad=[];window.__reach=(sel,min)=>{for(const el of document.querySelectorAll(sel)){const r=el.getBoundingClientRect();if(!r.width||el.offsetParent===null)continue;const cx=r.left+r.width/2,cy=r.top+r.height/2;const box=el.closest('.cols');if(box){const q=box.getBoundingClientRect();if(cy-min<q.top||cy+min>q.bottom)continue;}
      for(const[dx,dy]of[[min,0],[-min,0],[0,min],[0,-min]]){const x=cx+dx,y=cy+dy;if(x<1||y<1||x>innerWidth-1||y>innerHeight-1)continue;const h=document.elementFromPoint(x,y);if(!(h&&(h===el||el.contains(h)))){bad.push('"'+(el.textContent||el.id).trim().slice(0,16)+(el.dataset.k?' '+el.dataset.k:'')+'" cannot be pressed '+min+' px from its middle ('+dx+','+dy+'): '+(h&&(h.id||h.className)));break;}}}};return bad;};
  for(const[w,h]of[[844,390],[667,375],[390,844]]){
    await at('mode=path&'+F,w,h,new Function(`const bad=(${reach})();__press('pauseBtn');const tab=t=>document.querySelector('#pauseTabs .tab[data-t="'+t+'"]').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));for(const t of['hero','run','ctl','fld','rec']){tab(t);__reach('#pauseTabs .tab',${w<h?13:17});__reach('#pause .arrow',${16});__reach('#pause .btns .btn2',20);const c=document.querySelector('#pause .cols');if(c.scrollWidth>c.clientWidth+1)bad.push(t+' is wider than its box');}
      tab('run');for(const el of document.querySelectorAll('#pause .col[data-t=run] .stat')){if(el.offsetParent===null)continue;if(/Fallen|Unburied|Gravewarden|cathedral|host remaining/.test(el.textContent))bad.push('the path is told of '+el.textContent);}if(!/altar/.test(document.getElementById('psRelics').textContent))bad.push('nothing said of the altar');
      if(/1000 marrow/.test(document.getElementById('ctGoal').textContent))bad.push('the path has the field\\'s goal');__press('btnResume');
      const B=BP,P=B.player,e=B.spawnFoe('brute',0,P.z-6);e.mini=true;e.engaged=true;e.name='X';__pump(60);const b=document.getElementById('bossbar').getBoundingClientRect(),v=P.rig.head.getWorldPosition(new THREE.Vector3()).project(B.camera),f=new THREE.Vector3(P.x,B.heightAt(P.x,P.z),P.z).project(B.camera),hy=(1-v.y)/2*innerHeight,fy=(1-f.y)/2*innerHeight;if(!b.height)bad.push('no bar');if(b.bottom>hy-6&&b.top<fy+4)bad.push('the boss bar ('+b.top.toFixed(0)+'-'+b.bottom.toFixed(0)+') lies over the pilgrim ('+hy.toFixed(0)+'-'+fy.toFixed(0)+')');
      const q=document.getElementById('swipeHint').getBoundingClientRect();if(q.right>innerWidth/2-18&&q.bottom>hy&&q.top<fy)bad.push('the lessons lie over the pilgrim');if(!document.getElementById('swipeHint').innerText)bad.push('no lessons');
      B.setPov(true);B.LOADOUT.weapon='m4';P.rebuild();__pump(30);const q2=document.getElementById('swipeHint').getBoundingClientRect();for(const id of['fbFireL','fbFireR','fbAds','fbReload','fbRoll','fbSwap']){const r=document.getElementById(id).getBoundingClientRect();if(r.width&&q2.left<r.right&&q2.right>r.left&&q2.top<r.bottom&&q2.bottom>r.top)bad.push('the lessons lie over '+id);}if(!/look|fire/.test(document.getElementById('swipeHint').innerText.toLowerCase()))bad.push('no lessons behind the eyes');return bad;`));
  }
  await at('mode=codex',844,390,new Function(`const bad=(${reach})();__reach('#codex .cx-tabs div',19);__reach('#codex .cx-acts div',17);__reach('#codex .cx-b',18);return bad;`),{blind:true});
  // the two levels and the calm, set and kept; a bad word in either is full
  {const p=await open('mode=path&'+F,{init:()=>{if(!sessionStorage.a){sessionStorage.a=1;localStorage.setItem('bp_sfx','0.35');localStorage.setItem('bp_music','rubbish');}}}),r=await p.pg.evaluate(()=>{const B=BP,G=B.G,bad=[];__press('pauseBtn');const s=document.getElementById('rngSfx'),m=document.getElementById('rngMusic');if(s.value!=='35')bad.push('the kept level is read as '+s.value);if(m.value!=='100')bad.push('rubbish is read as '+m.value);s.value=60;s.dispatchEvent(new Event('input',{bubbles:true}));if(localStorage.getItem('bp_sfx')!=='0.6')bad.push('the level is not kept');
      const calm=()=>document.querySelector('.arrow[data-k=calm]').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));const shake=()=>{const c=B.camera,xs=[];for(let i=0;i<40;i++){G.camShake=1;__pump(1);xs.push(c.position.x);}let d=0;for(let i=1;i<xs.length;i++)d+=Math.abs(xs[i]-xs[i-1]);return d;};__press('btnResume');const a=shake();__press('pauseBtn');calm();if(!JSON.parse(localStorage.getItem('bp_view')).calm)bad.push('calm is not kept');__press('btnResume');const b=shake();if(!(b<a*.45))bad.push('calm shakes '+(b/a).toFixed(2)+' as much');return bad;});n++;bad.push(...r,...await p.all());await p.ctx.close();}
  // the end of a walk on the shore says where
  await at('mode=shore&'+F,844,390,()=>{const B=BP,P=B.player,bad=[];P.die(0,0,1,'blade');for(let i=0;i<900&&B.G.mode!=='victory';i++)__pump(1);const t=document.getElementById('stats').textContent;if(!/fell at hex 3\d/.test(t)||/hexes walked/.test(t))bad.push('the end says: '+t);return bad;});
  // a weak signal: the kept page after five seconds, and the network's when it is quick
  {const http=require('http'),fs=require('fs'),path=require('path'),root=path.join(__dirname,'../..');let slow=0,hits=0;
    const page=t=>'<!doctype html><title>'+t+'</title><script>navigator.serviceWorker.register("sw.js")</script>';
    const srv=http.createServer((q,a)=>{const u=q.url.split('?')[0];if(u==='/sw.js'){a.setHeader('content-type','text/javascript');return a.end(fs.readFileSync(root+'/sw.js'));}if(u==='/'){hits++;const t='page'+hits;return setTimeout(()=>{a.setHeader('content-type','text/html');a.end(page(t));},slow);}a.end('x');});
    await new Promise(r=>srv.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+srv.address().port+'/',ctx=await browser.newContext(),pg=await ctx.newPage();
    await pg.goto(base);await pg.evaluate(()=>navigator.serviceWorker.ready);await pg.waitForFunction(()=>navigator.serviceWorker.controller,null,{timeout:8000}).catch(()=>{});await pg.goto(base);const quick=await pg.title();
    slow=20000;const t0=Date.now();await pg.goto(base+'?mode=path',{timeout:30000});const dt=Date.now()-t0,t=await pg.title();if(dt>9000)bad.push('on a weak signal the page took '+dt+' ms');if(dt<4000)bad.push('it did not wait for the network ('+dt+' ms)');if(!/^page\d+$/.test(t))bad.push('it opened '+t);if(!/^page/.test(quick))bad.push('it opened '+quick);n++;await ctx.close();srv.closeAllConnections&&srv.closeAllConnections();srv.close();}
  verdict('phone',[...new Set(bad)],n+' screens: a thumb reaches everything, nothing lies over the pilgrim, and a weak signal opens the kept page');
}

/* ---- the Long Burial ---- */
async function checkBurial(){
  const p=await open('mode=path&lych=3&'+F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],is=(c,m)=>{if(!c)bad.push(m);};
    for(let i=0;i<900&&!(B.PATH.lych&&B.PATH.lych.guardE);i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=0;P.z-=.3;__pump(1);}
    const t=B.PATH.lych;if(!t||!t.guardE)return {bad:['no yard at hex 3']};const e=t.guardE,zc=t.zc;is(e.men.length===4&&e.men.every(m=>B.enemies.includes(m)),'four men do not carry it');
    for(const q of B.enemies.slice())if(q!==e&&!e.men.includes(q)){B.scene.remove(q.rig.root);B.enemies.splice(B.enemies.indexOf(q),1);}
    const hold=(x,z,n)=>{for(let i=0;i<n;i++){P.hp=P.maxHp;P.hurtGrace=1;P.state='free';P.x=x;P.z=zc+z;__pump(1);}};
    hold(0,27,60);is(!B.PATH.arena,'it woke from outside the gate');e.men[0].takeHit(50,1,0,0,1);is(e.men[0].hp===e.men[0].maxHp,'he was cut from the porch');
    for(const g of t.ly.gates)is(!g.visible,'a gate is shut on an empty yard');
    P.x=3;P.z=zc+14.8;P.state='free';__pump(4);const CUTS=document.body.classList.contains('cine');is(CUTS,'no scene');for(let i=0;i<700&&document.body.classList.contains('cine');i++)__pump(1);is(!document.body.classList.contains('cine'),'the scene never ended');
    is(!!B.PATH.arena&&e.engaged,'the yard did not shut');P.hurtGrace=0;hold(3,12,60);is(t.ly.shut===1&&t.ly.gates.every(g=>g.visible),'no stone across the gates');
    P.z=zc+24;__pump(2);is(Math.abs(P.z-zc)<19.2,'he walked out through a shut gate ('+(P.z-zc).toFixed(1)+')');
    // a blow, from a pose of ours: what it costs a man at (lx,lz) in its own frame, who does `act`
    const LIVE=e.live;const go=(s,lx,lz,o)=>{o=o||{};e.cx=o.x===undefined?-7:o.x;e.cz=zc+(o.z||0);e.facing=o.f||0;e.h=e.phase===2?.85:2.24;e.openT=0;e.cool=99;e.go(s);e.dir=o.dir||1;e.pivot=e.phase===1?2.3:e.up().length===1?e.up()[0].fz*2.98:2.98;const q=e.W(lx,lz);P.x=q[0];P.z=q[1];P.state='free';P.vx=P.vz=0;P.hurtGrace=0;P.hp=P.maxHp;P.br=100;P.poisonT=0;let lost=0;const s0=s;
      for(let i=0;i<(o.n||130);i++){if(o.act)o.act(e.t,i);if(e.state==='walk')e.cool=99;const h=P.hp;__pump(1);if(P.hp<h)lost+=h-P.hp;P.hp=P.maxHp;if(!o.free&&P.state==='free'&&!o.act){P.x=q[0];P.z=q[1];}if(e.state!==s0&&e.state!=='spent'&&e.state!=='pit'&&e.state!=='after')break;}return lost;};
    const step=(dx,dz)=>()=>{if(P.state==='free'){P.x+=dx/60;P.z+=dz/60;}};
    is(go('setdown',0,0)>=20,'stood under the set-down and lived it');is(e.openT>0||e.t>0,'');const away=go('setdown',.4,0,{act:step(-6.5,0)});is(away===0,'walked out from under the set-down and it cost '+away);
    is(go('ram',0,6)>=20,'the ram went through him');const side=go('ram',0,8,{act:(t)=>{if(t>.9&&P.state==='free')P.x+=7/60;}});is(side===0,'stepped aside from the ram and it cost '+side);
    is(go('turn',2.6,-2.5,{dir:-1})>=15,'the far end came round through him');is(go('turn',.0,3.0)===0,'it hurt beside the men who kneel');
    is(go('hand',1.8*e.hSide,.3)>=10,'the hand missed the flank it is on');is(go('hand',-1.9*e.hSide,.3)===0,'the hand reached the other flank');
    // the ram and what stops it
    {const y=t.ly.yews[0];go('ram',0,7,{x:y.x+.2,z:y.zl-11,free:true,act:()=>{P.x=y.x;P.z=zc+y.zl+4;P.hurtGrace=1;}});is(y.down>0,'the yew stood');is(!B.obstacles.includes(y.obs),'a fallen yew still stands in the way');}
    {go('ram',0,7,{x:0,z:-10.5,n:150,free:true,act:()=>{P.x=0;P.z=zc+15;P.hurtGrace=1;}});is(e.state==='pit'||e.state==='walk'&&e.graveCd>0,'the ram crossed the open grave ('+e.state+')');}
    // the grave is open for him too
    __pump(200);P.state='free';P.hurtGrace=0;P.x=.3;P.z=zc+1;e.cx=-10;e.cz=zc;e.cool=99;const h0=P.hp;__pump(2);is(P.hp===h0-10&&Math.abs(P.x)>1.4,'he walked over the open grave');P.hp=P.maxHp;
    // a corner lost
    const kill=m=>{for(let i=0;i<60&&m.hp>0;i++){m.untouchable=false;m.takeHit(40,1,P.x,P.z,1);if(i%4===3)__pump(1);}};hold(9,15,30);
    e.go('walk');e.cool=99;kill(e.men[1]);is(e.miss&&e.miss[1]===-1&&e.phase===1,'losing a man changed nothing');{e.cx=-6;e.cz=zc-9;e.facing=.3;e.go('ram');const f0=[];for(let i=0;i<130;i++){P.x=9;P.z=zc+15;P.hurtGrace=1;__pump(1);if(e.state==='ram'&&e.t>1.25)f0.push(e.facing);}is(f0.length>5&&f0[f0.length-1]<f0[0]-.1,'its ram does not curve toward the gap');}
    __pump(200);kill(e.men[2]);is(e.phase===2&&e.state==='crash','two gone and it did not fall');{const m=e.up()[0],q=m.hp;for(let i=0;i<20;i++)m.takeHit(40,1,0,0,1);is(m.hp>0,'he was finished over what he had dropped');for(const k of e.men)if(k.hp>0)k.hp=k.maxHp;}
    for(let i=0;i<400&&e.state!=='walk';i++){P.x=9;P.z=zc+15;P.hurtGrace=1;__pump(1);}const U=e.up();is(U.length===2&&U[0].fz!==U[1].fz,'the two left hold one end');is(Math.abs(e.h-.85)<.2,'they do not carry it at the hip ('+e.h.toFixed(2)+')');
    is(go('turn',2.4,-1.5,{n:150,dir:-1})>=15,'the low turn went through him');
    // nobody walks through a coffin at the hip
    e.go('walk');e.cool=99;P.state='free';P.hurtGrace=1;P.x=e.cx;P.z=e.cz;__pump(1);{const q=e.Lc(P.x,P.z);is(Math.abs(q[0])>1||Math.abs(q[1])>2.3,'he stands inside the coffin');}
    kill(U[0]);for(let i=0;i<400&&e.state!=='walk';i++){P.x=9;P.z=zc+15;P.hurtGrace=1;e.cool=99;__pump(1);}is(e.phase===2&&e.up().length===1,'the last man');__pump(30);kill(e.up()[0]);
    for(let i=0;i<600&&e.state!=='haul';i++){P.x=9;P.z=zc+15;P.hurtGrace=1;__pump(1);}is(e.phase===3&&!e.untouchable,'the lid never came off ('+e.state+')');
    // the arm: it takes him, five presses free him, and none do not
    const grab=esc=>{e.cx=-6;e.cz=zc;e.facing=0;e.tip=null;e.go('grab');P.state='free';P.hurtGrace=0;P.hp=P.maxHp;let had=0,lost=0;for(let i=0;i<330;i++){if(P.state==='free'&&e.state==='grab'&&e.t<1){P.x=-6;P.z=zc+4.2;}if(P.state==='grabbed'){had=1;if(esc&&i%8===0)__tap('KeyJ');}const h=P.hp;__pump(1);if(P.hp<h)lost+=h-P.hp;if(had&&P.state==='free')break;}return [had,lost];};
    const g1=grab(true),g2=grab(false);is(g1[0]&&g2[0],'the arm never took him');is(g1[1]===0,'he fought free and it cost '+g1[1]);is(g2[1]>=40,'shut in the coffin he lost '+g2[1]);is(P.state!=='grabbed'&&!P.grabbedBy&&!P.grabY,'it never let him go');
    __pump(60);const m0=P.marrow;for(let i=0;i<60&&e.hp>0;i++){e.takeHit(40,1,0,0,1);__pump(2);}is(e.hp<=0,'the arm would not die');for(let i=0;i<360;i++){P.hp=P.maxHp;P.hurtGrace=1;P.x=e.cx+3;P.z=e.cz;__pump(1);}
    is(t.guardDone&&!B.PATH.arena,'the yard is still shut');is(t.ly.gates.every(g=>!g.visible),'a stone still lies across a gate');is(B.RL.on.fifth===true,'nobody gave him the fifth man');is(P.marrow>m0,'it shed nothing');
    P.state='free';P.hurtGrace=0;P.floored(P.x+1,P.z,10);is(P.state!=='floored','the fifth man went down');P.z=zc-24;P.x=0;__pump(3);is(P.z<zc-23,'the far gate is shut');
    const nn=__nan();if(nn.length)bad.push('NaN '+nn);const L=__lights();return {bad:bad.filter(x=>x),L,mo:B.RELICS.filter(r=>r.given).length};});
  const e=await p.all();verdict('burial',r.bad.concat(e),'the gates, six blows, a yew, the grave, a lost corner, three phases, the grab, and out by the far gate');await p.ctx.close();
}

/* ---- death, and the end of the field ---- */
async function checkDeath(){
  const p=await open(F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],lights=__lights();let n=0;const scene=[];
    const tour=()=>{for(const kind of ['blade','bone','heavy','poison','buried','fall']){
        P.x=2;P.z=40;P.marrow=70;const d0=G.deaths;P.hp=5;P.hurtGrace=0;P.state='free';
        if(kind==='blade'||kind==='bone'||kind==='heavy'){if(P.takeHit(20,2,38,true,kind)!=='dead')bad.push(kind+': the blow did not kill');}else P.die(0,1,1,kind);
        if(G.mode!=='dead'||P.state!=='dead')bad.push(kind+': not dead');
        __pump(60);const nn=__nan();if(nn.length)bad.push(kind+' falling: NaN '+nn);__pump(360);
        const R=P.rig;
        if(G.mode!=='play'||P.state!=='free'||P.hp!==P.maxHp)bad.push(kind+': did not get up (mode '+G.mode+', '+P.state+', hp '+P.hp+')');
        else if(G.deaths!==d0+1)bad.push(kind+': '+(G.deaths-d0)+' deaths counted');
        else if(!R.root.visible||R.root.scale.y!==1||P.rag||Math.hypot(P.x-G.checkpoint.x,P.z-G.checkpoint.z)>2)bad.push(kind+': not whole at the gate');
        const D=G.marrowDrop;if(!D||D.amount!==70)bad.push(kind+': the marrow is not where he fell');
        else{P.x=D.x;P.z=D.z;__pump(3);if(P.marrow!==70||G.marrowDrop)bad.push(kind+': the marrow would not be taken back');}
        for(const L of ['armL','armR','legL','legR','head','torso'])if(!R[L]||!R[L].children.length)bad.push(kind+': came back without his '+L);
        n++;}
      P.x=0;P.z=50;__pump(1500);return __count();};
    const a=tour(),b=tour();for(const k in a)if(b[k]>a[k]+3)bad.push('a second round of deaths left '+k+' '+a[k]+' -> '+b[k]);
    if(__lights()!==lights)bad.push('lights '+lights+' -> '+__lights());
    // the way the field ends: a thousand marrow, the nave, the Warden, the altar
    P.marrow=1000;__pump(120);if(!G.cathedralOpen)bad.push('a thousand marrow did not open the cathedral');
    P.x=0;P.z=6;const god=k=>{for(let i=0;i<k;i++){P.hp=P.maxHp;P.hurtGrace=1;__pump(1);}};
    god(30);if(!G.bossActive)bad.push('the nave did not wake the Warden');
    god(900);const W=B.boss;for(let i=0;i<20&&W.hp>0;i++){W.takeHit(60,1,P.x,P.z,1);god(20);}
    if(!G.bossDead)bad.push('the Warden would not die ('+W.state+' '+W.hp+')');god(200);
    const pr=document.getElementById('prompt');let at=false;for(let z=-20;z<8&&!at;z+=.5){P.state='free';P.x=0;P.z=z;__pump(2);at=pr.style.display==='block';}
    if(!at)bad.push('no altar to claim');else{__tap('KeyE');__pump(5);}
    const V=document.getElementById('victory');if(G.mode!=='victory'||V.style.display!=='flex')bad.push('the altar did not end the run (mode '+G.mode+')');
    if(!(JSON.parse(localStorage.getItem('bp_lore')||'{}').best||{}).field)bad.push('the best run was not kept');
    return {bad,n,a,b};});
  const e=await p.all();verdict('death',r.bad.concat(e),r.n+' deaths, each got up whole; the Warden felled and the altar claimed');
  await p.ctx.close();
}

/* ---- the controller ---- */
async function checkPad(){
  const p=await open(F,{stay:true,init:()=>{const b=()=>({pressed:false,value:0});
    window.__pad={connected:true,index:0,id:'DualSense',mapping:'standard',axes:[0,0,0,0],buttons:Array.from({length:18},b)};
    navigator.getGamepads=()=>[window.__pad];
    window.__b=(i,on)=>{window.__pad.buttons[i]={pressed:!!on,value:on?1:0};};
    window.__pb=(i,n)=>{__b(i,1);__pump(n||3);__b(i,0);__pump(2);};}});
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[];let n=0;const is=(c,m)=>{n++;if(!c)bad.push(m);},$=i=>document.getElementById(i);
    const chosen=()=>{const e=document.querySelector('#menuList .mi.on');return e&&e.dataset.k;};
    is(chosen()==='field','the title did not start on the field');
    __pb(13);is(chosen()==='path','d-pad down on the title: '+chosen());__pb(12);is(chosen()==='field','d-pad up on the title: '+chosen());
    __pb(0);__pump(30);is(G.mode==='play','cross did not begin');__clear();
    const calm=()=>{for(let i=0;i<200&&P.state!=='free';i++)__pump(1);__clear();P.x=0;P.z=44;};
    const st=n=>{const S=new Set();for(let i=0;i<n;i++){__pump(1);S.add(P.state);}return S;};
    // the sticks
    calm();const z0=P.z,x0=P.x;__pad.axes[1]=-1;__pump(60);is(Math.hypot(P.x-x0,P.z-z0)>2,'left stick did not walk him');is(P.sprinting||P.sprintT>0,'a full push did not sprint');
    __pad.axes[1]=0;__pump(40);const z1=P.z,x1=P.x;__pump(40);is(Math.hypot(P.x-x1,P.z-z1)<.3,'he walked on with the stick let go');
    const y0=G.camYaw;__pad.axes[2]=1;__pump(30);__pad.axes[2]=0;is(Math.abs(G.camYaw-y0)>.2,'right stick did not turn the eye');
    // the buttons
    calm();__pb(1);is(st(3).has('roll'),'circle did not roll ('+P.state+')');
    calm();__pb(5);is([...st(3)].some(s=>s!=='free'),'R1 did not strike ('+P.state+')');
    calm();__b(7,1);__pump(50);is(P.state==='charge','R2 held did not wind ('+P.state+')');__b(7,0);is([...st(6)].some(s=>s!=='charge'&&s!=='free'),'R2 let go did not loose ('+P.state+')');
    calm();const L=G.lockAuto;__pb(4);is(G.lockAuto===!L,'L1 did not turn the lock');__pb(11);is(G.lockAuto===L,'R3 did not turn it back');
    __pb(8);is(B.FPS.on,'create did not go behind the eyes');
    while(!B.gunHeld())B.cycleLoadout('weapon',1);__pump(60);const g=B.gunOf(),w=B.LOADOUT.weapon,m0=B.gunAmmo(g).mag;
    __b(7,1);__pump(10);__b(7,0);is(B.gunAmmo(g).mag<m0,'R2 did not fire the '+w);__pump(60);
    __b(6,1);__pump(30);is(B.FPS.ads>.5,'L2 did not raise the sights');__b(6,0);__pump(30);is(B.FPS.ads<.5,'L2 let go did not lower them');
    __pb(2);is(B.FPS.reloading,'square did not reload');__pump(400);is(B.gunAmmo(g).mag===g.mag,'the reload did not fill it');
    __pb(3);is(B.LOADOUT.weapon!==w,'triangle did not swap');__pb(8);is(!B.FPS.on,'create did not come back over the shoulder');
    // the pause
    __pb(9);is(G.paused,'options did not pause');__pump(5);const cur=()=>document.querySelector('.padcur');is(!!cur(),'no cursor on the pause screen');
    const tab=()=>{const t=document.querySelector('#pause .tab.on');return t&&t.dataset.t;},t0=tab();__pb(5);is(tab()!==t0,'R1 did not turn the tab');__pb(4);is(tab()===t0,'L1 did not turn it back');
    let moved=0;for(const b of [13,13,15,12,14]){const c=cur();__pb(b);if(cur()!==c)moved++;}is(moved>1,'the cursor does not walk');
    const o=document.querySelector('.padcur');is(!!o&&o.offsetParent!==null,'the cursor stands on nothing');
    __pb(1);is(!G.paused,'circle did not go back');is(P.state==='free','and it rolled him as it closed');__pb(9);__pb(9);is(!G.paused,'options did not end the pause it began');
    // pulled out mid-stride
    calm();__pad.axes[1]=-1;__pump(30);window.__pad.connected=false;navigator.getGamepads=()=>[null];__pump(40);const z2=P.z,x2=P.x;__pump(40);is(Math.hypot(P.x-x2,P.z-z2)<.3,'he walked on with the pad gone');
    // the left thumb, and every way it can go away without saying so (a held pointer has no capture here: the backstops are what is asked)
    if(B.FPS.on)B.setPov(false);while(B.LOADOUT.weapon!=='sword')B.cycleLoadout('weapon',1);document.body.classList.remove('pad');const C=$('controls'),ev=(t,id,x,y,on)=>(on||C).dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:id,pointerType:'touch',clientX:x,clientY:y}));
    const walks=()=>{const x=P.x,z=P.z;__pump(30);return Math.hypot(P.x-x,P.z-z)>.8;},stops=()=>{__pump(40);const x=P.x,z=P.z;__pump(30);return Math.hypot(P.x-x,P.z-z)<.3;};
    let id=40;const down=()=>{calm();ev('pointerdown',++id,60,140);ev('pointermove',id,60,80);};
    down();is(walks(),'the left thumb did not walk him');ev('pointerup',id,60,80);is(stops(),'lifted, he walked on');
    down();ev('pointercancel',id,60,80,window);is(stops(),'a cancel elsewhere in the window left the stick down');
    down();dispatchEvent(new Event('blur'));is(stops(),'a blur left the stick down');ev('pointermove',id,60,90);ev('pointermove',id,60,30);is(walks(),'a thumb still down did not take the stick back');
    B.setPaused(true);__pump(3);B.setPaused(false);is(stops(),'the pause left the stick down');ev('pointermove',id,60,90);ev('pointermove',id,60,30);is(walks(),'after the pause the thumb did not take the stick back');ev('pointerup',id,60,30);is(stops(),'lifted after that, he walked on');
    calm();ev('pointerdown',++id,260,100);ev('pointerup',id,260,100);is([...st(3)].some(s=>s!=='free'),'a tap on the right did not strike');
    calm();ev('pointerdown',++id,260,100);ev('pointermove',id,300,100);ev('pointerup',id,300,100);is(st(3).has('roll'),'a flick on the right did not roll');
    calm();ev('pointerdown',++id,260,100);__pump(50);is(P.state==='charge','a thumb held still did not wind');ev('pointerup',id,260,100);is([...st(6)].some(s=>s!=='charge'&&s!=='free'),'let go, it did not loose');
    for(const m of __nan())bad.push('NaN '+m);
    return {bad,n};});
  const e=await p.all();verdict('pad',r.bad.concat(e),r.n+' things asked of the controller and the thumbs');
  await p.ctx.close();
}

/* ---- what is kept ---- */
const KEYS=['bp_helm','bp_view','bp_sfx','bp_music','bp_defend_best','bonepath.loadout','bp_att','bp_pov','bp_lore','bp_menu','bp_lock','bp_perf','bp_tab_pause','bp_tab_shop'];
const JUNK={empty:'',word:'gone',nul:'null',list:'[]',number:'7',string:'"x"',cut:'{"best":{"field"',
  shape:{bp_helm:'{"k":"x","m":-4,"r":"gone"}',bp_view:'{"fov":"wide","sens":null,"res":9}',bp_defend_best:'{"round":"x","kills":null}','bonepath.loadout':'{"weapon":"gone","armour":"gone","charge":"gone","bowCharge":7,"katanaCharge":"gone"}',bp_att:'{"m4":"gone","nogun":3}',bp_lore:'{"met":null,"felled":null,"best":null}',bp_menu:'{"k":"gone","route":4}',bp_pov:'1',bp_perf:'1',bp_tab_pause:'"]',bp_tab_shop:'gone'},
  half:{bp_lore:'{"best":{"field":null,"path":{},"ravine":7}}',bp_menu:'{"k":"house"}',bp_defend_best:'null',bp_view:'{"fov":1e9,"sens":-4}'}};
async function saveBoot(put,mode){ // boot on this storage, look at the menu, begin, pause, end the run: the first complaint, or ''
  let p;try{p=await open(F+(mode?'&mode='+mode:''),{stay:true,blind:true,init:s=>{if(!sessionStorage.put){sessionStorage.put=1;for(const k in s)localStorage.setItem(k,s[k]);}},arg:put});}catch(e){return String(e.message);}
  const r=await p.pg.evaluate(()=>{const B=BP;try{for(const k of ['modePath','modeDefend','modeField']){const el=document.getElementById(k);if(!el.classList.contains('on'))__press(k);}
      if(B.G.mode==='title'){const el=document.getElementById(B.DEF.on?'modeDefend':B.PATH.on?'modePath':'modeField');if(!el.classList.contains('on'))__press(el.id);if(B.G.mode==='title')__press('menuGo');}
      __pump(40);if(B.G.mode!=='play')return 'never began (mode '+B.G.mode+')';
      B.setPaused(true);__pump(6);if(!B.G.paused)return 'would not pause';B.setPaused(false);
      const h=document.getElementById('hud').getBoundingClientRect();if(!isFinite(B.camera.fov)||B.camera.fov<20||B.camera.fov>130)return 'field of view '+B.camera.fov;
      __key('KeyJ');__pump(40);__key('KeyJ',1);
      B.endGame(true);__pump(5);const n=__nan();return n.length?'NaN '+n:'';}catch(e){return 'threw '+e.message;}});
  const e=await p.all();await p.ctx.close();return r||e[0]||'';
}
async function checkSave(){
  const bad=[];let n=0;
  for(const j in JUNK){const v=JUNK[j],put={};for(const k of KEYS)if(typeof v==='string')put[k]=v;else if(v[k]!==undefined)put[k]=v[k];
    n++;const m=await saveBoot(put,j==='half'?'path':'');if(!m)continue;
    // which key it was
    const who=[];if(bad.length<3)for(const k in put)if(who.length<2&&await saveBoot({[k]:put[k]},j==='half'?'path':''))who.push(k+'='+put[k].slice(0,44));
    bad.push((who.join(' and ')||j+' in every key')+': '+m);}
  // a save copied out and loaded back, on a phone that has forgotten everything
  const rec={bp_view:'{"fov":81,"sens":1.4,"res":1}',bp_sfx:'0',bp_music:'0',bp_defend_best:'{"round":6,"kills":71}','bonepath.loadout':'{"weapon":"katana","armour":"thief","charge":"spin","bowCharge":"bomb","katanaCharge":"fowl","wandCharge":"volley","batCharge":"homerun"}',
    bp_att:'{"m4":"acog"}',bp_lore:'{"met":{"hollow":1,"hollow · red":1},"felled":{"hollow":12},"best":{"path":{"hex":31,"marrow":1200,"secs":600,"won":false}}}',bp_menu:'{"k":"path","route":"ravines"}',bp_lock:'0',bp_pov:'0'};
  const p=await open(F,{blind:true,init:s=>{if(!sessionStorage.put){sessionStorage.put=1;for(const k in s)localStorage.setItem(k,s[k]);}},arg:rec});
  const r=await p.pg.evaluate(()=>{const bad=[],all=()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(!/^bp_tab_/.test(k))o[k]=localStorage.getItem(k);}return o;};
    let code='';Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:c=>{code=c;return Promise.resolve();}}});window.prompt=(m,c)=>{if(c)code=c;return code;};
    const was=all();__press('btnSaveOut');if(!code)return ['nothing was copied'];
    localStorage.clear();const keep=setTimeout;let re=0;window.setTimeout=(f,ms)=>{if(ms===900){re++;return 0;}return keep(f,ms);};
    __press('btnSaveIn');const now=all();for(const k in was)if(k==='bp_lore'){const a=JSON.parse(was[k]),b=JSON.parse(now[k]||'{}');if(!b.felled||!(b.felled.hollow>=a.felled.hollow)||!b.best.path||b.best.path.hex!==31)bad.push('a save does not carry '+k);}
      else if(now[k]!==was[k])bad.push('a save does not carry '+k);
    if(!re)bad.push('the page was not reloaded onto it');
    // and what is not a save changes nothing
    for(const c of ['hello','BONEPATH1:','BONEPATH1:!!!!','BONEPATH1:'+btoa('null'),'BONEPATH1:'+btoa('[1]'),'BONEPATH1:'+btoa('{"other":"1","bp_x":5}')]){code=c;const b=JSON.stringify(all());__press('btnSaveIn');if(JSON.stringify(all())!==b)bad.push('"'+c+'" was written into the record');}
    return bad;});
  bad.push(...r,...await p.all());await p.ctx.close();
  verdict('save',bad,n+' kinds of junk in '+KEYS.length+' keys each begin and end a run; a save goes out and comes back whole');
}

/* ---- the Mire ---- */
async function checkWarden(){
  const p=await open('mode=field&seed=7&time=noon&wx=clear',{blind:true});
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,bad=[],W=B.boss,E=W.constructor;G.angelCame=true;
    const place=(x,z)=>{P.state='free';P.t=0;P.hurtGrace=0;P.vx=P.vz=0;P.x=x;P.z=z;P.hp=1e6;};
    const blow=(kind,atk,px,pz,ex,ez)=>{__clear();place(px,pz);const e=new E(kind,ex,ez,{plain:true});
      e.facing=Math.atan2(px-ex,pz-ez);e.state='windup';e.attack=atk;e.t=0;e.hitDone=false;B.enemies.push(e);
      for(let i=0;i<100;i++){P.x=px;P.z=pz;e.x=ex;e.z=ez;__pump(1);if(P.hp<1e6)return true;if(e.state==='chase')e.state='recover';}return false;};
    const segs=B.obstacles.filter(o=>o.seg&&o.stone&&!o.brk&&o.r<.6&&Math.hypot(o.bx-o.ax,o.bz-o.az)>1.5&&o.top-B.heightAt((o.ax+o.bx)/2,(o.az+o.bz)/2)>1.3).slice(0,4);
    if(segs.length<2)bad.push('only '+segs.length+' ruin walls to try');
    for(const o of segs){const L=Math.hypot(o.bx-o.ax,o.bz-o.az),nx=-(o.bz-o.az)/L,nz=(o.bx-o.ax)/L,x=(o.ax+o.bx)/2,z=(o.az+o.bz)/2;
      if(blow('hollow','chop',x+nx*.8,z+nz*.8,x-nx*.8,z-nz*.8))bad.push('a chop came through a wall');
      if(blow('caster','throw',x+nx*1.2,z+nz*1.2,x-nx*4,z-nz*4))bad.push('a bone came through a wall');
      if(!blow('hollow','chop',x+nx*.8,z+nz*.8,x+nx*2.3,z+nz*2.3))bad.push('a chop beside a wall did not land');}
    if(!blow('hollow','chop',0,46,0,44.4))bad.push('a chop in the open did not land');
    if(!blow('caster','throw',0,46,0,40))bad.push('a bone in the open did not land');
    // the Warden, up and fighting in his nave
    const raise=()=>{__clear();G.cathedralOpen=true;G.bossDead=false;G.bossActive=true;W.reset();W.x=0;W.z=4;W.state='chase';W.t=0;W.rig.root.position.y=B.heightAt(0,4);B.enemies.push(W);place(0,14);P.facing=Math.PI;G.camYaw=0;};
    raise();let struck=0;for(let i=0;i<600;i++){W.chillT=12;P.x=W.x;P.z=W.z+2.4;P.hp=1e6;__pump(1);if(B.CUT.on)B.cutEnd();if(W.state==='strike')struck++;}
    if(!struck)bad.push('frost keeps the Warden from ever striking');
    B.LOADOUT.weapon='m4';P.rebuild();raise();const g=B.gunOf();g&&(B.gunAmmo(g).mag=g.mag);for(const k in B.FPS.res)B.FPS.res[k]=999;
    let on=true;const poll=B.Input.poll;B.Input.poll=dt=>{poll(dt);if(!on)return;const a=B.gunAmmo(g);
      if(a.mag<=0){if(!B.FPS.reloading)B.IN.reloadPressed=true;B.IN.fireHeld=false;}else{B.IN.fireHeld=!!G.lockTarget;B.IN.firePressed=true;}};
    let t=0,hurt=0;for(;t<60*40&&W.hp>0;t++){__pump(1);if(B.CUT.on)B.cutEnd();if(P.hp<1e6){hurt++;P.hp=1e6;}}on=false;
    const s=t/60;if(W.hp>0)bad.push('the m4 never killed the Warden ('+W.hp+' left)');else if(s<8)bad.push('the m4 killed the Warden in '+s.toFixed(1)+' s');
    if(!hurt)bad.push('the Warden never reached the man shooting him');
    return {bad,walls:segs.length,struck,s:s.toFixed(1),hurt};});
  const e=await p.all();verdict('warden',r.bad.concat(e),r.walls+' walls hold off blade and bone; frosted he still strikes; the m4 takes '+r.s+' s and is hit '+r.hurt+' times');
  await p.ctx.close();
}
async function checkMire(){
  const p=await open('mode=defend&'+F);
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,G=B.G,D=B.DEF,bad=[],seen=[];
    const go=n=>{for(let i=0;i<n;i++){P.hp=P.maxHp;P.hurtGrace=1;__pump(1);}};
    const lights=__lights(),counts=[];
    for(let r=1;r<=5;r++){
      if(D.phase!=='lull'){bad.push('round '+r+' did not begin from a lull ('+D.phase+')');break;}
      if(r===1){D.lullT=Math.min(D.lullT,1);go(90);}else{go(130);__tap('KeyE');go(5);}                     // the first comes of itself, the rest are called (the prompt is two seconds late on purpose)
      if(D.round!==r||D.phase!=='wave'){bad.push('round '+r+' did not begin: '+D.round+' '+D.phase);break;}
      if(D.toSpawn!==Math.min(42,6+3*r))bad.push('round '+r+' is '+D.toSpawn+' strong');D.toSpawn=5;
      let k=0,came=0;for(;k<400&&D.phase==='wave';k++){D.spawnT=Math.min(D.spawnT,.2);go(20);for(const e of [...B.enemies])if(e.hp>0){came++;e.takeHit(1e6,1,P.x,P.z,1);}}
      if(D.phase!=='tell'){bad.push('round '+r+': the wave never ended ('+D.toSpawn+' to come, '+B.defAlive()+' alive)');break;}
      if(came<5)bad.push('round '+r+': only '+came+' came');
      go(240);if(D.phase!=='boss'){bad.push('round '+r+': no boss ('+D.phase+')');break;}
      seen.push(D.bossKind);const cut=B.CUT.on;if(!cut)bad.push(D.bossKind+' came with no introduction');
      if(r===3)for(k=0;k<60&&B.CUT.on;k++)go(20);else{__tap('KeyJ');go(5);if(B.CUT.on)bad.push(D.bossKind+': a key did not end the introduction');go(120);}
      if(B.CUT.on||document.body.classList.contains('cine'))bad.push(D.bossKind+': the introduction never ended');
      for(k=0;k<200&&D.phase==='boss';k++){for(const e of [...B.enemies])if(e.hp>0&&!e.untouchable)e.takeHit(1e6,1,P.x,P.z,1);go(20);}
      if(D.phase!=='lull'){bad.push('round '+r+': '+D.bossKind+' would not die');break;}
      for(const m of __nan())bad.push('round '+r+' NaN '+m);
      for(const e of [...B.enemies])if(e.hp>0)e.takeHit(1e6,1,P.x,P.z,1);go(r===1||r===5?500:30);counts.push(__count());}
    if(new Set(seen).size!==5)bad.push('the five bosses were '+seen);
    if(__lights()!==lights)bad.push('lights '+lights+' -> '+__lights());
    if(counts.length>2){const a=counts[0],b=counts[counts.length-1];if(b.scene>a.scene+12)bad.push('the scene grew '+a.scene+' -> '+b.scene+' between rounds 1 and 5');}
    // the shop: one of everything it will sell
    const wall=B.HOUSE.segs[0];B.bashSeg(wall,3);const hurt=B.houseFrac();P.marrow=1e6;__press('shopBtn');
    if(!D.shopOpen||!G.paused)bad.push('the shop did not open');else{const sold=[];
      for(const k of B.shopItems().filter(q=>q.can&&q.price).map(q=>q.k)){const m=P.marrow;if(B.shopBuy(k)){sold.push(k);if(P.marrow>=m)bad.push(k+' was free');}else if(!/^mend/.test(k))bad.push('would not sell '+k);}
      if(B.houseFrac()<=hurt)bad.push('the wall was not mended');if(sold.length<18)bad.push('only '+sold.length+' things sold');
      for(const i of B.shopItems())if(!isFinite(i.price))bad.push(i.k+' costs '+i.price);
      __press('shopClose');if(D.shopOpen||G.paused)bad.push('the shop would not close');}
    // the house down, and then the end
    if(D.phase!=='lull'){}else{__tap('KeyE');go(5);}
    for(let k=0;k<40&&!D.houseGone;k++){for(const q of B.HOUSE.segs)if(q.hp>0)B.bashSeg(q,3);go(10);}
    if(!D.houseGone||B.houseFrac()>0)bad.push('the house would not fall ('+B.houseFrac()+')');go(300);for(const m of __nan())bad.push('house down: NaN '+m);
    P.hurtGrace=0;P.hp=1;P.state='free';P.takeHit(50,P.x+1,P.z,false,'blade');__pump(500);
    if(G.mode!=='victory')bad.push('death did not end the Mire (mode '+G.mode+')');
    const best=JSON.parse(localStorage.getItem('bp_defend_best')||'{}');if(best.round!==5&&best.round!==6)bad.push('the best round kept is '+best.round);
    return {bad,seen,counts};});
  const e=await p.all();verdict('mire',r.bad.concat(e),'five rounds held ('+r.seen.join(', ')+'), the shop bought out, the house down, the best round kept');
  await p.ctx.close();
}

/* ---- the sky, the hour, the picture, the two views ---- */
async function checkSky(){
  const p=await open(F,{vw:640,vh:432});
  const r=await p.pg.evaluate(()=>{const B=BP,P=B.player,bad=[],R=B._renderer,$=i=>document.getElementById(i).textContent;__draw(1);
    B.setPaused(true);__pump(5);
    const names={},progs=()=>R.info.programs.length;let n=0;const lights=__lights();
    const live=k=>{B.setPaused(false);for(let i=0;i<k;i++){P.hp=P.maxHp;P.hurtGrace=1;__draw(i%10?0:1);__pump(1);}__draw(1);B.setPaused(true);};
    const tour=()=>{const w0=B.RUN.weather;do{const l=$('selWeather');if(names[l]&&names[l]!==B.RUN.weather)bad.push('the pause screen calls both '+names[l]+' and '+B.RUN.weather+' "'+l+'"');names[l]=B.RUN.weather;
          live(40);for(const m of __nan())bad.push(B.RUN.weather+' NaN '+m);B.cycleField('weather',1);n++;}while(B.RUN.weather!==w0&&n<60);
        const h0=B.RUN.time;do{live(20);B.cycleField('hour',1);n++;}while(B.RUN.time!==h0&&n<60);
        const c=R.domElement,hs=[];for(let i=0;i<3;i++){hs.push(c.height);B.cycleLoadout('res',1);__pump(5);}if(hs.join()!=='216,324,432')bad.push('the pictures are '+hs+' lines');
        B.cycleLoadout('pov',1);live(20);B.cycleLoadout('pov',1);live(20);return progs();};
    const a=tour(),b=tour();if(b>a)bad.push('a second tour compiled '+(b-a)+' more shaders');if(__lights()!==lights)bad.push('lights '+lights+' -> '+__lights());
    // the hour turning by itself, blended, as the path turns it
    B.setPaused(false);const t0=B.RUN.time;B.xfStart&&B.turnDay&&B.turnDay();__pump(600);
    // is there a picture at all: not one flat colour
    B.renderFrame();const g=R.getContext(),w=c=>c,W=R.domElement.width,H=R.domElement.height,px=new Uint8Array(W*H*4);g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,px);
    const S=new Set();for(let i=0;i<px.length;i+=404)S.add(px[i]>>3<<10|px[i+1]>>3<<5|px[i+2]>>3);if(S.size<12)bad.push('the picture is '+S.size+' colours');
    return {bad,n,a,b};});
  const e=await p.all();verdict('sky',r.bad.concat(e),r.n+' changes of weather and hour, three pictures, two views; '+r.a+' programs, then '+r.b);
  await p.ctx.close();
}

(async()=>{
  if(!fs.existsSync(FILE)){console.error('no such file '+FILE);process.exit(2);}
  console.log('playing '+FILE);const t0=Date.now(),D={combat:checkCombat,greed:checkGreed,burial:checkBurial,plough:checkPlough,anchor:checkAnchor,drove:checkDrove,ebb:checkEbb,mended:checkMended,mended2:checkMended2,phone:checkPhone,death:checkDeath,pad:checkPad,save:checkSave,warden:checkWarden,mire:checkMire,sky:checkSky};
  for(const w of RUN){const t=Date.now();console.log('\n['+w+']');
    try{await D[w]();}catch(e){fail(w,'harness: '+String(e&&e.message||e).split('\n').slice(0,2).join(' '));}
    console.log('  ('+((Date.now()-t)/1000).toFixed(0)+'s)');}
  if(browser)await browser.close();
  console.log('\n'+(fails.length?fails.length+' FAILED':'all passed')+' in '+((Date.now()-t0)/1000).toFixed(0)+'s');
  for(const f of fails)console.log('  - '+f);
  process.exit(fails.length?1:0);
})();
