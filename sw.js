/* BONEPATH'S OFFLINE KEEPER. The game is one page, so keeping it is
   keeping one page: index.html, the manifest and the home-screen icon.
   NETWORK FIRST: with a connection the phone always gets the page as it
   was last pushed, and the copy it keeps is refreshed on the way through;
   with none, the kept copy is served and the game runs as before. With a
   BAD one (a train, a lift) it waits WAIT and then opens the kept copy,
   and the new page, when it does come, is kept for the next time. The
   records themselves are not here: they are the page's own localStorage
   (see WHAT THE MARROW REMEMBERS in index.html). Bump VERSION only to
   throw away every kept copy at once. */
const VERSION='bonepath-3';
const WAIT=5000;                                // how long a weak signal is given, in milliseconds
const HOME=new URL('./',self.location).href;   // THE ONE KEPT PAGE: every address of the game (?mode=, ?seed=) is this page, so it is kept once, under this name
const KEEP=['./','manifest.webmanifest','icons/icon-180.png','icons/icon-192.png','icons/icon-512.png','icons/icon-maskable-512.png','icons/icon-64.png'];
self.addEventListener('install',e=>{
  e.waitUntil(caches.open(VERSION).then(c=>c.addAll(KEEP)).then(()=>self.skipWaiting()));
});
self.addEventListener('activate',e=>{
  e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
});
self.addEventListener('fetch',e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==self.location.origin)return;
  if(u.searchParams.has('check'))return;   // the title's check for updates: the network or nothing, never the kept copy
  // the page itself is fetched REVALIDATED, past the browser's own short-lived copy, so an update arrives on the next load
  const at=u.href.split(/[?#]/)[0],game=at===HOME||at===HOME+'index.html';
  const key=game?HOME:r,kept=()=>caches.match(key);
  const net=fetch(game?new Request(r.url,{cache:'no-cache',credentials:'same-origin'}):r).then(res=>{
    if(res&&res.ok){const copy=res.clone();e.waitUntil(caches.open(VERSION).then(c=>c.put(key,copy)).catch(()=>{}));return res;}
    return game?kept().then(m=>m||res):res;            // (a server that answers with an error is no better than no signal)
  }).catch(()=>kept());
  // the clock starts with the asking; with nothing kept there is nothing to do but wait
  const late=new Promise(ok=>setTimeout(()=>kept().then(m=>{if(m)ok(m);}).catch(()=>{}),WAIT));
  e.waitUntil(net.catch(()=>{}));
  e.respondWith(Promise.race([net,late]));
});
