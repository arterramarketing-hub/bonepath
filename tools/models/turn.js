/* THE TURNAROUND: a figure from the codex, five ways round, to judge a model by.
     node turn.js FILE OUT key[,key...]      keys: armour:knight sheet thief og wizard, or a horror's codex key (hollow, big, zombie, angel, ghoul, boss ...)
   One PNG a figure: front, three-quarter front, side, three-quarter back, back. HEAD=1 goes close on the head; ANG=0,40 picks the
   angles; TIME=dusk the hour; RES=216 the console's own raster (390 lines otherwise). Prints height, triangles, meshes, materials,
   the weapon left out. */
const fs=require('fs'),cp=require('child_process');const {chromium,ARGS,start,pump}=require('../three-parity/lib');
const FILE=require('path').resolve(process.argv[2]),OUT=process.argv[3],keys=process.argv[4].split(',');fs.mkdirSync(OUT,{recursive:true});
(async()=>{const b=await chromium.launch({args:ARGS});
const {pg,errs}=await start(b,FILE,'mode=codex&wx=clear&time='+(process.env.TIME||'noon')+'&res='+(process.env.RES||390),{});
await pump(pg,40);
for(const key of keys){
 const ok=await pg.evaluate(k=>{const n=CX_N(),c0=k.startsWith('armour:')?n.length-2:0;   // (the codex: horrors, places, weapons, armour, sky)
   for(let i=0;i<n[c0];i++){codexShowX(c0,i);if(document.getElementById('cxKey').textContent.split('  ·  ')[0]===k){BP.CODEX.auto=false;return true;}}return false;},key);
 if(!ok){console.log(key,'not in the codex');continue;}
 await pump(pg,key.startsWith("armour:")?40:220);   // (the host climbs out first: a lens at its middle is under the soil till then)
 const r=await pg.evaluate(({head,ang})=>{const B=BP,C=B.CODEX,T=B.THREE||window.THREE;
  const hero=C.hero,e=hero?B.player:C.spec[0],root=e.rig.root;root.updateMatrixWorld(true);
  const bx=new T.Box3(),v=new T.Vector3();let tris=0,meshes=0;const mats=new Set();
  root.traverse(o=>{if(!o.isMesh||!o.geometry.attributes.position)return;for(let q=o;q;q=q.parent)if(!q.visible)return;
   let w=o;while(w&&w!==root){if(w===(e.rig.weapon||0)||w===e.rig.wep)return;w=w.parent;}
   meshes++;const g=o.geometry;tris+=(g.index?g.index.count:g.attributes.position.count)/3;(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>mats.add(m.uuid));
   const p=g.attributes.position;for(let i=0;i<p.count;i+=2){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);bx.expandByPoint(v);}});
  const c=bx.getCenter(new T.Vector3()),h=bx.max.y-bx.min.y,f=root.rotation.y,cam=B.camera,out=[],r=B._renderer;
  const shot=(a,d,dy,ty)=>{cam.position.set(c.x+Math.sin(f+a)*d,ty+dy,c.z+Math.cos(f+a)*d);cam.lookAt(c.x,ty,c.z);cam.updateMatrixWorld(true);B.renderFrame();out.push(r.domElement.toDataURL('image/png'));};
  const fov=cam.fov*Math.PI/180,ext=Math.max(h,Math.max(bx.max.x-bx.min.x,bx.max.z-bx.min.z)*.75);
  const D=head?ext*.32/Math.tan(fov/2)*.62+.25:ext*.62/Math.tan(fov/2)+.35,ty=head?bx.max.y-h*.14:c.y;
  for(const a of ang)shot(a*Math.PI/180,D,D*.12,ty);
  return {out,tris,meshes,mats:mats.size,h:+h.toFixed(2)};},{head:!!process.env.HEAD,ang:(process.env.ANG||'0,40,90,140,180').split(',').map(Number)});
 const nm=key.replace(/[^a-z0-9]+/gi,'_')+(process.env.HEAD?'_head':'');
 const fsn=r.out.map((p,i)=>{const n=OUT+'/.'+nm+i+'.png';fs.writeFileSync(n,Buffer.from(p.split(',')[1],'base64'));return n;});
 const a=[];fsn.forEach(n=>a.push('-i',n));
 cp.execFileSync('ffmpeg',['-v','error','-y',...a,'-filter_complex',fsn.map((n,i)=>`[${i}]crop=ih*.86:ih,scale=iw*1:-1:flags=neighbor[v${i}];`).join('')+fsn.map((n,i)=>`[v${i}]`).join('')+`hstack=inputs=${fsn.length}`,OUT+'/'+nm+'.png']);
 fsn.forEach(n=>fs.unlinkSync(n));
 console.log(key,'height',r.h,'tris',r.tris|0,'meshes',r.meshes,'materials',r.mats);
}
if(errs.length)console.log('ERRORS',errs.slice(0,4));await b.close();})();
