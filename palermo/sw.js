const CACHE = 'guias-palermo-v10';
// los audios van en un cajón aparte: así no se borran al publicar una versión nueva.
// Si se rehace un audio, cambiar el número aquí y en plantilla/js-reproductor.html
const AUDIO = 'palermoaudio-1';
// la lista de ficheros la reescribe generador/recursos-sw.py con lo que hay en img/
const RECURSOS = [
  './',
  'index.html',
  'manifest.webmanifest',
  'sitios.js',
  'audio/1-historia-palermo.mp3',
  'audio/2-historia-comida.mp3',
  'audio/3-monreale-catedral.mp3',
  'audio/4-monreale-pueblo.mp3',
  'audio/catalogo.js',
  'img/abatellis.jpg',
  'img/ballaro.jpg',
  'img/cala.jpg',
  'img/canti.jpg',
  'img/catedral.jpg',
  'img/cefalu.jpg',
  'img/comer.jpg',
  'img/cupulas.jpg',
  'img/eremiti.jpg',
  'img/fraunces.woff2',
  'img/icono-192.png',
  'img/icono-512.png',
  'img/mapa-pmo.jpg',
  'img/massimo.jpg',
  'img/mondello.jpg',
  'img/monreale-abside.jpg',
  'img/monreale-dentro.jpg',
  'img/monreale.jpg',
  'img/orto.jpg',
  'img/palatina.jpg',
  'img/pescado-capo.jpg',
  'img/platos/anelletti.jpg',
  'img/platos/arancina.jpg',
  'img/platos/biancomangiare.jpg',
  'img/platos/brioche-gelato.jpg',
  'img/platos/bucatini-broccoli.jpg',
  'img/platos/busiate.jpg',
  'img/platos/cafe.jpg',
  'img/platos/cannolo.jpg',
  'img/platos/caponata.jpg',
  'img/platos/cartoccio.jpg',
  'img/platos/cassata.jpg',
  'img/platos/cassatella.jpg',
  'img/platos/cous-cous.jpg',
  'img/platos/frittola.jpg',
  'img/platos/frutta-martorana.jpg',
  'img/platos/gambero-rosso.jpg',
  'img/platos/gelo-mellone.jpg',
  'img/platos/granita.jpg',
  'img/platos/involtini.jpg',
  'img/platos/iris.jpg',
  'img/platos/marsala.jpg',
  'img/platos/pane-cunzatu.jpg',
  'img/platos/pane-meusa.jpg',
  'img/platos/pane-panelle.jpg',
  'img/platos/parmigiana.jpg',
  'img/platos/pasta-norma.jpg',
  'img/platos/pasta-ricci.jpg',
  'img/platos/pasta-sarde.jpg',
  'img/platos/pesce-spada.jpg',
  'img/platos/polpo.jpg',
  'img/platos/quarume.jpg',
  'img/platos/sarde-beccafico.jpg',
  'img/platos/setteveli.jpg',
  'img/platos/sfincia.jpg',
  'img/platos/sfincione.jpg',
  'img/platos/spritz.jpg',
  'img/platos/stigghiola.jpg',
  'img/platos/vino-natural.jpg',
  'img/platos/zibibbo.jpg',
  'img/politeama.jpg',
  'img/portada-hero.jpg',
  'img/portada.jpg',
  'img/pupi.jpg',
  'img/vucciria.jpg',
  'img/zisa.jpg',
];


self.addEventListener('install', e => self.skipWaiting());

// La página pide activar la versión nueva sin esperar a cerrar todas las pestañas
self.addEventListener('message', e => {
  if (e.data && e.data.tipo === 'ACTIVAR_YA') self.skipWaiting();
});
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => (k.startsWith('guias-palermo-') && k !== CACHE) || (k.startsWith('palermoaudio-') && k !== AUDIO)).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
));

// Cache-first para lo nuestro: una vez guardado, funciona sin conexión.
// Los audios se piden por trozos (cabecera Range). Si están en la caché hay que
// servirlos troceados a mano, o el navegador no deja avanzar ni retroceder la pista.
// ignoreVary: GitHub manda «Vary: Accept-Encoding» y el reproductor pide sin comprimir; sin esto, lo guardado no aparece sin conexión.
async function desdeCache(peticion) {
  const guardado = await caches.match(peticion, {ignoreSearch: true, ignoreVary: true});
  const rango = peticion.headers.get('range');
  if (!guardado || !rango) return guardado;

  const datos = await guardado.arrayBuffer();
  const trozos = /bytes=(\d*)-(\d*)/.exec(rango);
  let ini = trozos && trozos[1] ? parseInt(trozos[1], 10) : 0;
  let fin = trozos && trozos[2] ? parseInt(trozos[2], 10) : datos.byteLength - 1;
  if (isNaN(ini) || ini >= datos.byteLength) ini = 0;
  if (isNaN(fin) || fin >= datos.byteLength) fin = datos.byteLength - 1;

  return new Response(datos.slice(ini, fin + 1), {
    status: 206,
    statusText: 'Partial Content',
    headers: {
      'Content-Type': guardado.headers.get('Content-Type') || 'application/octet-stream',
      'Content-Range': 'bytes ' + ini + '-' + fin + '/' + datos.byteLength,
      'Content-Length': String(fin - ini + 1),
      'Accept-Ranges': 'bytes'
    }
  });
}

// La página y el catálogo cambian; las fotos y los audios, no.
// Por eso van con estrategias distintas: si todo fuera cache-first, una vez
// guardada la web nunca se verían las actualizaciones.
function esContenidoVivo(peticion, url) {
  return peticion.mode === 'navigate' ||
         url.pathname.endsWith('/') ||
         url.pathname.endsWith('.html') ||
         url.pathname.endsWith('catalogo.js') ||
         url.pathname.endsWith('sitios.js');
}

function guarda(peticion, resp) {
  if (resp && resp.ok && resp.status === 200) {
    const copia = resp.clone();
    caches.open(CACHE).then(c => c.put(peticion, copia)).catch(() => {});
  }
  return resp;
}

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;

  if (esContenidoVivo(e.request, url)) {
    // Primero la red, para ver siempre la última versión. Si no hay cobertura,
    // se tira de lo guardado, que es justo lo que hace falta en el viaje.
    e.respondWith(
      fetch(e.request)
        .then(resp => guarda(e.request, resp))
        .catch(() => caches.match(e.request, {ignoreSearch: true, ignoreVary: true})
          .then(hit => hit || caches.match('index.html', {ignoreSearch: true, ignoreVary: true})))
    );
    return;
  }

  // Fotos, audios y demás: de la caché, que no cambian y pesan.
  e.respondWith(
    desdeCache(e.request).then(hit =>
      hit || fetch(e.request)
        .then(resp => guarda(e.request, resp))
        .catch(() => caches.match('index.html', {ignoreSearch: true, ignoreVary: true}))
    )
  );
});

// Descarga completa bajo demanda, informando del progreso.
self.addEventListener('message', async e => {
  if (!e.data || e.data.tipo !== 'GUARDAR') return;
  const cliente = e.source;
  const cache = await caches.open(CACHE);
  let hechos = 0;
  for (const r of RECURSOS) {
    try { if (r.endsWith('.mp3')) { if (!await caches.match(r)) await (await caches.open(AUDIO)).add(new Request(r, {cache: 'reload'})); } else await cache.add(new Request(r, {cache: 'reload'})); } catch (err) {}
    hechos++;
    cliente && cliente.postMessage({tipo: 'PROGRESO', hechos, total: RECURSOS.length});
  }
  cliente && cliente.postMessage({tipo: 'LISTO', total: RECURSOS.length});
});
