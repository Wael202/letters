// Offline cache. Bump CACHE when you change any file so phones pick up the update.
const CACHE='harf-friends-v44';
const FILES=['./','./index.html','./privacy','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png'];
// App voice files (scripts/voice.py) live in their own cache, renamed only when the voice files change.
const VCACHE='harf-voice-c4938fab';
const VFILES=['./voice/122002e2c2942bfe.mp3?v=f5262a','./voice/19b93da3391c51ad.mp3?v=e25ee0','./voice/70c21d84824e611c.mp3?v=dbea0a','./voice/779aff196f5c7875.mp3?v=d9e6cc','./voice/8ca82eddc62d6073.mp3?v=061b3b','./voice/8d1cb762f400e0c0.mp3?v=8484b1','./voice/b73790f97b2d56a7.mp3?v=f3b9ac'];
// Fill the voice cache: reuse files from an older voice cache when the address (name and fingerprint) is the same,
// download only new or remade files.
async function vFill(){const c=await caches.open(VCACHE),abs=f=>new URL(f,self.registration.scope).href,have=new Set((await c.keys()).map(r=>r.url));
 let need=VFILES.filter(f=>!have.has(abs(f)));
 for(const n of (await caches.keys()).filter(x=>x.startsWith('harf-voice-')&&x!==VCACHE)){const o=await caches.open(n),left=[];
  for(const f of need){const r=await o.match(abs(f));if(r)await c.put(abs(f),r);else left.push(f)}need=left}
 for(let i=0;i<need.length;i+=50)await c.addAll(need.slice(i,i+50))}
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(vFill).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE&&x!==VCACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const voice=e.request.url.includes('/voice/');
 e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(res=>{if(res.ok){const copy=res.clone();caches.open(voice?VCACHE:CACHE).then(c=>c.put(e.request,copy))}return res})
  .catch(()=>voice?new Response('',{status:404}):caches.match('./index.html'))))});
