/* THE RULER FOR A BLOW: where the weapon's point is on the frame the damage lands.
     node tip.js FILE               every blow, one line each (about 40s)
     node tip.js FILE NAME who-blow,...   and a film of each named one, from the side, the damage frame boxed in red
   Read it so: `speed` should be near `peak`, `peak` within .03s of 0, `up` at the height of what it hits; `lowest` no deeper
   than -.4; `worst jolt` (the point's change of speed in one frame, m/s) is a pose that SNAPS: 114 for a hollow before the
   host had springs, 4 after. */
const {chromium,ARGS,start,pump,snap}=require('../three-parity/lib');const fs=require('fs'),cp=require('child_process');
const FILE=require('path').resolve(process.argv[2]||__dirname+'/../../index.html'),STRIP=process.argv[3];
const OUT=process.env.OUT||require('os').tmpdir();
(async()=>{const b=await chromium.launch({args:ARGS});
const J=[['hollow','chop'],['big','chop'],['big','sweep'],['boss','slam'],['boss','sweep'],['boss','lunge'],['zombie','chop'],['me:sword','0'],['me:sword','2'],['me:ultra','0'],['me:ultra','2'],['me:katana','0'],['me:katana','1'],['me:sword','3']];
const run=async L=>{const {pg,errs}=await start(b,FILE,'seed=7&wx=clear&time=noon&res=390',{});await pump(pg,20);
await pg.evaluate(STRIP=>{const B=BP,P=B.player;for(const e of B.enemies.slice())B.scene.remove(e.rig.root);B.enemies.length=0;P.x=30;P.z=40;P.facing=Math.PI;if(!STRIP)B._renderer.render=()=>{};
 window.__tip=r=>{if(!r.weapon){r.root.updateMatrixWorld(true);return r.foreR.localToWorld(new THREE.Vector3(0,-.5,0));}if(!r._tl){let m=.5;r.weapon.updateMatrixWorld(true);const inv=new THREE.Matrix4().copy(r.weapon.matrixWorld).invert(),v=new THREE.Vector3(),mm=new THREE.Matrix4();r.weapon.traverse(o=>{if(!o.isMesh||!o.geometry.attributes.position)return;mm.multiplyMatrices(inv,o.matrixWorld);const p=o.geometry.attributes.position;for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(mm);m=Math.max(m,-v.y);}});r._tl=m;}
  r.root.updateMatrixWorld(true);return r.weapon.localToWorld(new THREE.Vector3(0,-r._tl,0));};
 window.__one=(e,me)=>{const r=e.rig,p=__tip(r),g=B.heightAt(e.x,e.z),s=Math.sin(e.facing),c=Math.cos(e.facing),dx=p.x-e.x,dz=p.z-e.z;return [p.y-g,dx*s+dz*c,dx*c-dz*s];};},STRIP||'');
for(const [k,a] of L){const me=k.startsWith('me:');
 await pg.evaluate(async([k,a,me])=>{const B=BP,P=B.player;for(const e of B.enemies.slice())B.scene.remove(e.rig.root);B.enemies.length=0;P.x=k==='boss'?0:30;P.z=k==='boss'?-11.4:40;P.facing=Math.PI;P.state='free';B.G.cathedralOpen=true;P.vx=P.vz=0;
  if(me){B.LOADOUT.weapon=k.slice(3);P.rebuild();}else{const e=k==='boss'?new B.Enemy('boss',0,-13.8,{}):new B.Enemy(k,30,38.4,{plain:true});if(k==='boss')e.mini=true;B.enemies.push(e);e.facing=0;e.rig.root.visible=true;e.state='recover';e.t=-.2;e.rig.root.position.y=B.heightAt(e.x,e.z);window.__e=e;}},[k,a,me]);
 await pump(pg,20);
 await pg.evaluate(([k,a,me])=>{const B=BP,P=B.player;if(me){P.state='attack';P.atkDur=P.atkDurFor();P.t=0;P.atkT0=0;P.combo=+a;P.chain=0;P.queued=false;P.hitDone=false;P.sfxDone=false;P.thudDone=false;window.__e=P;}else{const e=__e;e.facing=0;e.x=k==='boss'?0:30;e.z=k==='boss'?-13.8:38.4;P.x=e.x;P.z=k==='boss'?-11.4:40;e.vx=e.vz=0;e.begin(a);e.hitDone=false;}},[k,a,me]);
 const T=[];let hit=null;const shots=[];
 for(let i=0;i<110;i++){const q=await pg.evaluate(([me])=>{const P=BP.player;P.hurtGrace=1;P.hp=P.maxHp;BP.G.hitstop=0;__pump(1);const e=__e;if(!me&&!['windup','strike','recover'].includes(e.state))return null;if(me&&e.state!=='attack')return null;return [e.state,!!e.hitDone,...__one(e)];},[me]);
  if(!q)break;T.push(q);if(hit===null&&q[1]&&(me||q[0]!=='windup'))hit=i;
  if(STRIP&&(i%4===0||hit===i)&&shots.length<16){await pg.evaluate(k=>{const e=__e,c=BP.camera,g=BP.heightAt(e.x,e.z),d=k==='boss'?6.6:4.6,h=k==='boss'?2:1.1;c.position.set(e.x+d*Math.cos(e.facing)+.3,g+h,e.z-d*Math.sin(e.facing));c.lookAt(e.x+Math.sin(e.facing)*.6,g+h*.85,e.z+Math.cos(e.facing)*.6);c.updateMatrixWorld(true);},k);const s=await snap(pg);const f=`${OUT}/st_${STRIP}_${i}.png`;fs.writeFileSync(f,Buffer.from(s.png.split(',')[1],'base64'));shots.push(f+(hit===i?'!':''));}}
 const V=T.map((q,i)=>i?Math.hypot(q[2]-T[i-1][2],q[3]-T[i-1][3],q[4]-T[i-1][4])*60:0),lo=Math.max(0,(hit||0)-14),hi=Math.min(T.length,(hit||0)+16);let pk=lo;for(let i=lo;i<hi;i++)if(V[i]>V[pk])pk=i;let jump=0;for(let i=1;i<V.length;i++)jump=Math.max(jump,Math.abs(V[i]-V[i-1]));
 const H=hit===null?T[T.length-1]:T[hit];const lowest=T.reduce((m,q,i)=>q[2]<T[m][2]?i:m,0);
 console.log(`${(k+' '+a).padEnd(14)} hit f${String(hit).padStart(3)} | tip up ${H[2].toFixed(2)} fwd ${H[3].toFixed(2)} side ${H[4].toFixed(2)} | speed ${V[hit||0].toFixed(0)} of peak ${V[pk].toFixed(0)} m/s, peak ${((pk-hit)/60).toFixed(2)}s | lowest ${T[lowest][2].toFixed(2)} at ${((lowest-hit)/60).toFixed(2)}s | worst jolt ${jump.toFixed(0)}`);
 if(STRIP){const nm=(k+'_'+a).replace(/[^a-z0-9_]/g,''),A=[];shots.forEach(f=>A.push('-i',f.replace('!','')));cp.execFileSync('ffmpeg',['-v','error','-y',...A,'-filter_complex',shots.map((f,i)=>`[${i}]crop=ih*.95:ih,scale=230:-1:flags=neighbor${f.endsWith('!')?',drawbox=c=red:t=5':''}[v${i}];`).join('')+shots.map((f,i)=>`[v${i}]`).join('')+`xstack=inputs=${shots.length}:layout=${shots.map((f,i)=>`${(i%8)*230}_${Math.floor(i/8)*242}`).join('|')}:fill=black[o]`,'-map','[o]',`${OUT}/film_${STRIP}_${nm}.png`]);shots.forEach(f=>fs.unlinkSync(f.replace('!','')));}
}
if(errs.length)console.log('ERR',errs.slice(0,2));await pg.close();};
if(STRIP)await run(J.filter(j=>!process.argv[4]||process.argv[4].split(',').includes(j[0]+'-'+j[1])));else{const Q=process.env.ONLY?J.filter(j=>process.env.ONLY.split(',').includes(j[0]+'-'+j[1])):J,h=Math.ceil(Q.length/2);await Promise.all([run(Q.slice(0,h)),run(Q.slice(h))]);}await b.close();})();
