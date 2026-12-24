/* THE RULER FOR A GRIP, all the way through every move the pilgrim has: how far the left palm is from the handle it should be
   holding, and the angle between blade and forearm (a wrist: up to about 110 degrees is a body; a cut passes near 0, 170 is broken).
     node grip.js FILE            (about a minute)
   `off` is the worst gap in centimetres and when; `wrist` the least and the most. */
const {chromium,ARGS,start,pump}=require('../three-parity/lib');const FILE=require('path').resolve(process.argv[2]||__dirname+'/../../index.html');
(async()=>{const b=await chromium.launch({args:ARGS});
const J=[['sword',['idle','walk','run','attack0','attack1','attack2','attack3','charge','dslash','sprintatk','rollatk','spin']],['ultra',['idle','run','attack0','attack1','attack2','attack3','charge','dslash']],['katana',['idle','walk','run','attack0','attack1','attack2','attack3','kthrust','sprintatk','rollatk']],['bat',['idle','run','attack0','attack1','attack2','attack3']]];
await Promise.all([J.slice(0,2),J.slice(2)].map(async L=>{const {pg,errs}=await start(b,FILE,'seed=7&wx=clear&time=noon',{});await pump(pg,20);
 await pg.evaluate(()=>{const B=BP;B._renderer.render=()=>{};for(const e of B.enemies.slice())B.scene.remove(e.rig.root);B.enemies.length=0;});
 for(const [w,A] of L)for(const a of A){const r=await pg.evaluate(([w,a])=>{const B=BP,P=B.player,V=THREE.Vector3;if(B.LOADOUT.weapon!==w){B.LOADOUT.weapon=w;P.rebuild();}P.x=36;P.z=40;P.facing=Math.PI;P.state='free';P.moveAmt=0;P.sprinting=false;__pump(24);
  const set=()=>{P.t=0;P.queued=false;P.hitDone=false;P.sfxDone=false;P.thudDone=false;P.chain=0;P.atkT0=0;};
  if(a.startsWith('attack')){set();P.state='attack';P.atkDur=P.atkDurFor();P.combo=+a[6];}else if(a==='charge'){set();P.state='charge';P.chargeT=0;}else if(!['idle','walk','run'].includes(a)){set();P.state=a;P.moveAmt=1;}
  const st=P.state;let off=0,at=0,lo=999,hi=0,n=0,sum=0;const N=st==='free'?40:st==='charge'?45:80;
  for(let i=0;i<N;i++){P.hp=P.maxHp;if(a==='walk'||a==='run'){P._force=1;P.moveAmt=a==='run'?1:.7;}if(st==='charge'){P.state='charge';P.chargeT=i/60;}
   if(a==='walk'||a==='run'){const o=P.update;P.z-=a==='run'?.1:.05;}
   __pump(1);if(P.state!==st)break;const r=P.rig,s=r.s;if(!r.weapon||r.weapon.parent!==r.foreR)continue;r.root.updateMatrixWorld(true);
   const I=new THREE.Matrix4().copy(r.weapon.matrixWorld).invert(),L=r.foreL.localToWorld(new V(0,-(r.l2||.37)*s,0)).applyMatrix4(I),y=Math.max(r.gripLo*s,Math.min(r.gripHi*s,L.y)),d=Math.hypot(L.x,L.y-y,L.z)*100;
   if(d>off){off=d;at=i;}sum+=d;n++;const q=g=>new V(0,-1,0).applyQuaternion(g.getWorldQuaternion(new THREE.Quaternion())),t=q(r.foreR).angleTo(q(r.weapon))*57.3;lo=Math.min(lo,t);hi=Math.max(hi,t);}
  return n?[off,at,sum/n,lo,hi,n]:null;},[w,a]);
  console.log((w+' '+a).padEnd(18),r?`left hand off by ${r[0].toFixed(0).padStart(3)}cm at most (frame ${r[1]}), ${r[2].toFixed(0).padStart(2)}cm on average | wrist ${r[3].toFixed(0)} to ${r[4].toFixed(0)} | ${r[5]} frames`:'(did not run)');}
 if(errs.length)console.log('ERR',errs[0]);await pg.close();}));await b.close();})();
