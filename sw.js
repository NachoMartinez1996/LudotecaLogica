const PREFIX=`ludoteca-logica:${self.registration.scope}:`;
const CACHE=PREFIX+'1.0.11';
const BASE=self.registration.scope;
const ASSETS=["./pwa-offline.js","./pwa-latest.js?v=1",'./index.html','./pwa-contact.js?v=1','./styles.css?v=1.0.1','./app.js?v=1.0.11','./games.js?v=1.0.0','./manifest.webmanifest','./icons/icon.svg','./icons/icon-192.png','./icons/icon-512.png','./icons/icon-maskable-512.png'];
self.addEventListener('install',event=>event.waitUntil((async()=>{const cache=await caches.open(CACHE);await cache.addAll(ASSETS.map(path=>new Request(new URL(path,BASE),{cache:'reload'})));})()));
self.addEventListener('message',event=>{if(event.data?.type==='SKIP_WAITING')event.waitUntil(self.skipWaiting());});
self.addEventListener('activate',event=>event.waitUntil((async()=>{const keys=await caches.keys();await Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)));await self.clients.claim();})()));
self.addEventListener('fetch',event=>{if(new URL(event.request.url).pathname===new URL("pwa-release.json",self.registration.scope).pathname)return;const req=event.request;if(req.method!=='GET'||!req.url.startsWith(BASE))return;event.respondWith((async()=>{const cache=await caches.open(CACHE);if(req.mode==='navigate'){const shell=await cache.match(new URL('./index.html',BASE));if(shell)return shell;}const cached=await cache.match(req);if(cached)return cached;try{return await fetch(req);}catch{return Response.error();}})());});

// Actualizar estos datos en cada publicación.
self.addEventListener('message',event=>{if(event.data?.type==='PWA_GET_RELEASE_NOTES'&&event.ports[0])event.ports[0].postMessage({"type":"PWA_RELEASE_NOTES","version":"1.0.11","notes":"Aviso comprobable de preparación sin conexión, recursos faltantes y funciones que requieren internet.","history":[["1.0.9","Agregamos Contacto y sugerencias para enviar ideas, consultas o informes de errores con el nombre y la versión de la aplicación."],["1.0.10","La búsqueda comprueba la última publicación, permite saltar versiones intermedias y muestra las novedades acumuladas disponibles antes de instalar. Se conservan los datos."],["1.0.11","Aviso comprobable de preparación sin conexión, recursos faltantes y funciones que requieren internet."]]});});

// Protocolo de comprobación de la caché de esta versión.
self.addEventListener('message',event=>{if(event.data?.type!=='PWA_OFFLINE_CHECK'||!event.ports[0])return;
event.waitUntil((async()=>{const port=event.ports[0];try{const missing=[];const cache=await caches.open(CACHE);for(const path of ASSETS){const u=new URL(path,self.registration.scope);const response=await cache.match(u.href);if(!response||!response.ok)missing.push(u.origin===self.location.origin?decodeURIComponent(u.pathname.slice(new URL(self.registration.scope).pathname.length))+u.search:u.href);}port.postMessage({version:"1.0.11",missing});}catch{port.postMessage({version:"1.0.11",error:true});}})());});
