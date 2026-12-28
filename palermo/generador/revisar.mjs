#!/usr/bin/env node
// Revisión de la web CON LA PÁGINA EN MARCHA, no leyendo el HTML.
// Lo que se lee en el fichero no dice nada de lo que pasa cuando el JS pinta.
// Uso:  node generador/revisar.mjs            (levanta un servidor local y revisa)
//       node generador/revisar.mjs <url>      (revisa una url ya servida)
import { existsSync } from 'node:fs';
import { spawn } from 'node:child_process';
import path from 'node:path';

const RAIZ = path.join(import.meta.dirname, '..');
const CANDIDATOS = [
  path.join(RAIZ, 'node_modules/playwright/index.mjs'),
];
const donde = CANDIDATOS.find(existsSync);
if (!donde) {
  console.error('Falta Playwright:  npm i -D playwright && npx playwright install chromium');
  process.exit(2);
}
const { chromium, webkit } = await import(donde);
// MOTOR=webkit node generador/revisar.mjs  → lo más parecido al Safari del iPad
const MOTOR = process.env.MOTOR === 'webkit' ? webkit : null;
if (MOTOR) console.log('Revisando con WebKit (Safari)');

// --- servidor local, para que el service worker y los fetch se comporten como en producción
let servidor = null, URL_BASE = process.argv[2];
if (!URL_BASE) {
  // Un puerto fijo es una trampa: si queda un servidor huérfano de otra guía,
  // spawn falla en silencio y se acaba revisando la web equivocada. Se busca
  // un puerto libre y además se comprueba que lo servido es ESTA carpeta.
  const { createServer } = await import('node:net');
  const libre = () => new Promise((res, rej) => {
    const s = createServer();
    s.on('error', rej);
    s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); });
  });
  const puerto = await libre();
  servidor = spawn('python3', [path.join(import.meta.dirname, 'servidor.py'), String(puerto), RAIZ],
                   { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 700));
  URL_BASE = `http://127.0.0.1:${puerto}/index.html`;
  const { readFileSync } = await import('node:fs');
  const mio = readFileSync(path.join(RAIZ, 'index.html'), 'utf8');
  const servido = await fetch(URL_BASE).then(r => r.text()).catch(() => '');
  if (servido.length !== mio.length) {
    console.error(`El servidor local no está sirviendo ${RAIZ}. Revisión abortada.`);
    if (servidor) servidor.kill();
    process.exit(2);
  }
}
const fin = (c) => { if (servidor) servidor.kill(); process.exit(c); };

const fallos = [], avisos = [];
const mal   = (m) => { fallos.push(m); console.log('  ⚠ ' + m); };
const ojo   = (m) => { avisos.push(m); console.log('  · ' + m); };
const bien  = (m) => console.log('  ✓ ' + m);
const grupo = (t) => console.log('\n' + t);

// en el Mac a veces no baja el «headless shell» (la CDN corta a los 30 s): se usa el
// Chromium completo en modo sin ventana, que es el mismo motor
const nav = MOTOR ? await MOTOR.launch()
  : await chromium.launch().catch(() => chromium.launch({ channel: 'chromium' }));
const ctx = await nav.newContext({ serviceWorkers: 'allow' });
const p = await ctx.newPage();
const errores = [], fallidos = [];
p.on('pageerror', e => errores.push(e.message.slice(0, 120)));
p.on('console', m => { if (m.type() === 'error') errores.push('consola: ' + m.text().slice(0, 120)); });
p.on('requestfailed', r => fallidos.push(r.url().split('/').pop()));
p.on('response', r => { if (r.status() >= 400) fallidos.push(r.status() + ' ' + r.url().split('/').pop()); });

await p.goto(URL_BASE, { waitUntil: 'networkidle' });

grupo('RECURSOS');
fallidos.length ? mal(`${fallidos.length} recursos no cargan: ` + [...new Set(fallidos)].slice(0,6).join(', '))
                : bien('todos los recursos cargan');
const imgs = await p.evaluate(() => ({
  total: document.images.length,
  rotas: [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src.split('/').pop()),
  sinAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
  sinLazy: [...document.images].filter(i => i.loading !== 'lazy').length,
}));
imgs.rotas.length ? mal('imágenes rotas: ' + imgs.rotas.join(', ')) : bien(`${imgs.total} imágenes, todas cargan`);
imgs.sinAlt ? mal(`${imgs.sinAlt} imágenes sin alt`) : bien('todas con alt');
if (imgs.sinLazy > 2) ojo(`${imgs.sinLazy} imágenes sin carga diferida`);

grupo('ESTRUCTURA Y ENLACES');
const est = await p.evaluate(() => {
  const enlaces = [...document.querySelectorAll('a[href]')];
  const internos = enlaces.map(a => a.getAttribute('href')).filter(h => h.startsWith('#') && h.length > 1);
  return {
    anidados: document.querySelectorAll('.tip .madrugador, .madrugador .tip').length,
    rotos: [...new Set(internos)].filter(h => { try { return !document.querySelector(h); } catch { return true; } }),
    vacios: enlaces.filter(a => { const h = a.getAttribute('href'); return !h || h === '#' || h === 'javascript:void(0)'; }).length,
    sinNoopener: enlaces.filter(a => a.target === '_blank' && !/noopener/.test(a.rel)).length,
    externos: enlaces.filter(a => /^https?:/.test(a.getAttribute('href') || '')).length,
    sitios: document.querySelectorAll('.sitios > li').length,
    repes: (() => { const n = [...document.querySelectorAll('.sitios > li .nombre')].map(e => e.textContent.trim());
                    return [...new Set(n.filter((x, i) => n.indexOf(x) !== i))]; })(),
    secciones: document.querySelectorAll('section[id]').length,
    navRoto: [...document.querySelectorAll('nav a[href^="#"]')]
               .map(a => a.getAttribute('href')).filter(h => { try { return !document.querySelector(h); } catch { return true; } }),
  };
});
est.anidados ? mal(`${est.anidados} bloques anidados donde no deben`) : bien('ningún bloque mal anidado');
est.rotos.length ? mal('enlaces internos rotos: ' + est.rotos.join(', ')) : bien('enlaces internos, todos existen');
est.navRoto.length ? mal('el menú apunta a secciones que no existen: ' + est.navRoto.join(', ')) : bien('el menú lleva a todas sus secciones');
est.vacios ? mal(`${est.vacios} enlaces sin destino`) : bien(`${est.externos} enlaces externos con destino`);
est.sinNoopener ? ojo(`${est.sinNoopener} enlaces a otra pestaña sin rel="noopener"`) : bien('los enlaces externos, con noopener');
est.repes.length ? mal('sitios repetidos: ' + est.repes.join(', ')) : bien(`${est.sitios} sitios de comer, ninguno repetido`);

grupo('QUÉ HAY QUE PROBAR');
const probar = await p.evaluate(() => {
  const c = [...document.querySelectorAll('#probar .pr-ok')];
  if (!c.length) return { n: 0 };
  const cuenta = () => document.querySelector('#probarCuenta span').textContent;
  const antes = cuenta(); c[0].click(); const despues = cuenta();
  const guardado = Object.keys(localStorage).some(k => /palermo|pmo/.test(k)); c[0].click();
  return { n: c.length, antes, despues, guardado, podio: document.querySelectorAll('.podio li').length };
});
probar.n && probar.antes !== probar.despues && probar.guardado ? bien(`${probar.n} platos, se tachan y se guardan («${probar.despues}»)`)
  : mal('la lista de platos no funciona: ' + JSON.stringify(probar));

grupo('BUSCADOR, TEMA Y «QUÉ TENGO CERCA»');
const buscador = await p.$('input[type="search"], #buscar, .buscador input');
if (!buscador) ojo('no encuentro el buscador');
else {
  await buscador.fill('arancina');
  await p.waitForTimeout(500);
  const r = await p.evaluate(() => {
    const caja = document.querySelector('.res-buscar, #resultados, .buscador-res');
    return { visible: !!caja && caja.offsetHeight > 0, n: caja ? caja.querySelectorAll('li, a').length : 0 };
  });
  r.visible && r.n ? bien(`el buscador responde (${r.n} resultados para «arancina»)`) : mal('el buscador no devuelve resultados');
  await buscador.fill('');
}
const tema = await p.evaluate(() => {
  const b = document.querySelector('[id*="tema"], .tema, button[title*="scuro"], button[title*="tema"]');
  if (!b) return null;
  const antes = document.documentElement.dataset.tema || '';
  b.click();
  const despues = document.documentElement.dataset.tema || '';
  const fondo = getComputedStyle(document.body).backgroundColor;
  b.click();
  return { antes, despues, fondo };
});
tema ? (tema.antes !== tema.despues ? bien(`el tema cambia (${tema.antes || 'claro'} → ${tema.despues})`)
                                    : mal('el botón de tema no cambia nada'))
     : ojo('no encuentro el botón de tema');
const cerca = await p.evaluate(() => typeof SITIOS !== 'undefined'
  ? { n: SITIOS.length, aprox: SITIOS.filter(s => s.ap).length, sinCoord: SITIOS.filter(s => !s.la || !s.lo).length }
  : null);
cerca ? (cerca.sinCoord ? mal(`${cerca.sinCoord} sitios sin coordenadas`)
                        : bien(`${cerca.n} sitios geolocalizados (${cerca.aprox} con el centro de su zona)`))
      : ojo('no hay datos de «qué tengo cerca»');

grupo('SELLOS Y TABLA DE HORARIOS');
// el sello de «lleva décadas» heredaba la caja .leyenda del mapa y salía gigante:
// esto no se ve leyendo el CSS, hay que medirlo en la página
const sellos = await p.evaluate(() => {
  const s = [...document.querySelectorAll('.sitios .sello')];
  const grandes = s.filter(e => { const r = e.getBoundingClientRect(); return r.width > 26 || r.height > 26; })
                   .map(e => e.className);
  const tipos = {};
  s.forEach(e => { const k = e.className.replace('sello ', ''); tipos[k] = (tipos[k] || 0) + 1; });
  return { total: s.length, grandes: [...new Set(grandes)], tipos };
});
sellos.grandes.length ? mal('sellos con el tamaño descuadrado: ' + sellos.grandes.join(', '))
                      : bien(`${sellos.total} sellos, todos a su tamaño (${Object.keys(sellos.tipos).join(', ')})`);

// la tabla de «quién abre el finde» es el dato más accionable: ninguna celda vacía
const abre = await p.evaluate(() => {
  const filas = [...document.querySelectorAll('.tabla-abre tbody tr')];
  // Varias tablas con distinto número de columnas; cada fila
  // tiene que tener tantas celdas como su cabecera y ninguna vacía
  const malas = filas.filter(tr => {
                       const cols = tr.closest('table').querySelectorAll('thead th').length;
                       const tds = [...tr.querySelectorAll('td')];
                       return tds.length !== cols || tds.some(td => !td.innerText.trim());
                     }).map(tr => tr.querySelector('.ab-n')?.innerText || tr.innerText.slice(0, 40));
  const anclas = [...document.querySelectorAll('.tabla-abre .ab-n a')]
                   .map(a => a.getAttribute('href')).filter(h => !document.querySelector(h));
  return { filas: filas.length, malas, anclas };
});
abre.malas.length ? mal('filas incompletas en la tabla de horarios: ' + abre.malas.join(', '))
                  : bien(`${abre.filas} filas en las tablas de horarios, todas completas`);
abre.anclas.length ? mal('la tabla de horarios enlaza a secciones que no existen: ' + abre.anclas.join(', ')) : null;

// los accesos rápidos flotantes: en Nerja uno apuntaba a una sección de otra guía
const rapidos = await p.evaluate(() => {
  const b = [...document.querySelectorAll('#rapido .rap-item')].map(x => x.dataset.a);
  return b.filter(a => a.startsWith('#') && !document.querySelector(a));
});
rapidos.length ? mal('accesos rápidos que no llevan a ningún sitio: ' + rapidos.join(', '))
               : bien('los accesos rápidos llevan todos a su sección');

grupo('SECCIONES, UNA A UNA');
const ids = await p.evaluate(() => [...document.querySelectorAll('main section[data-v]')].map(s => s.id));
const medir = (oscuro) => p.evaluate((oscuro) => {
  const lum = c => { const m = c.match(/[\d.]+/g).slice(0, 3).map(Number).map(v => { v /= 255; return v <= .03928 ? v/12.92 : ((v+.055)/1.055)**2.4; }); return .2126*m[0]+.7152*m[1]+.0722*m[2]; };
  const cont = el => { let f = el, fo; do { fo = getComputedStyle(f).backgroundColor; f = f.parentElement; } while (f && /, 0\)|transparent/.test(fo)); const a = lum(getComputedStyle(el).color), b = lum(fo); return (Math.max(a,b)+.05)/(Math.min(a,b)+.05); };
  const vis = [...document.querySelectorAll('main section[data-v]')].filter(s => s.offsetHeight).map(s => s.id);
  const bajos = [...document.querySelectorAll('main section.activa p, main section.activa li, main section.activa small, main section.activa a, main section.activa button, main section.activa h2, main section.activa h3, main section.activa h4, .subnav a, .tabs a')]
    .filter(e => e.offsetHeight && e.textContent.trim() && !e.closest('.puertas, .banner') && cont(e) < (parseFloat(getComputedStyle(e).fontSize) >= 18.6 ? 3 : 4.2)).map(e => (e.className || e.tagName) + ' ' + cont(e).toFixed(1));
  const chicos = [...document.querySelectorAll('main section.activa button, main section.activa .s-bot a, .subnav a, .tabs a')].filter(e => e.offsetHeight && e.getBoundingClientRect().height < 40).map(e => e.className || e.textContent);
  return { vis, desborda: document.documentElement.scrollWidth > innerWidth + 1, bajos: [...new Set(bajos)].slice(0, 5), chicos: [...new Set(chicos)].slice(0, 5), alto: document.documentElement.scrollHeight };
}, oscuro);
await p.setViewportSize({ width: 390, height: 844 });
let malas = 0;
for (const tema of ['claro', 'oscuro']) {
  await p.evaluate(t => document.documentElement.setAttribute('data-tema', t), tema);
  for (const id of ids) {
    await p.evaluate(i => { location.hash = i; }, id); await p.waitForTimeout(60);
    const plegado = (await medir()).alto;
    await p.evaluate(() => document.querySelectorAll('main section.activa details').forEach(d => d.open = true)); await p.waitForTimeout(60);
    const r = await medir();
    await p.evaluate(() => document.querySelectorAll('main section.activa details').forEach(d => d.open = false));
    if (r.vis.length !== 1 || r.vis[0] !== id) { malas++; mal(`#${id}: se ven ${r.vis.join(', ') || 'ninguna'}`); }
    if (r.desborda) { malas++; mal(`#${id} se desborda en móvil`); }
    if (r.bajos.length) { malas++; mal(`#${id} (${tema}) contraste bajo: ${r.bajos.join(' · ')}`); }
    if (tema === 'claro' && r.chicos.length) { malas++; mal(`#${id} botones pequeños: ${r.chicos.join(' · ')}`); }
    if (tema === 'claro') console.log(`    ${id}: ${(plegado / 844).toFixed(1)} pantallas de móvil`);
  }
}
if (!malas) bien(`${ids.length} secciones: se ve solo una cada vez, sin desbordes y legibles en claro y oscuro`);
await p.evaluate(() => document.documentElement.setAttribute('data-tema', 'claro'));
// filtros, buscador que salta de sección y botón atrás
await p.evaluate(() => { location.hash = 'ballaro'; }); await p.waitForTimeout(80);
await p.click('#ballaro .ir-comer'); await p.waitForTimeout(120);
const fz = await p.evaluate(() => ({ h: location.hash, z: document.querySelector('#selZona').value, n: [...document.querySelectorAll('#listaSitios > li')].filter(l => l.offsetHeight).map(l => l.dataset.z) }));
fz.h === '#sitios' && fz.z === 'ballaro' && fz.n.length && fz.n.every(z => z === 'ballaro') ? bien('«Dónde comer aquí» filtra por el barrio') : mal('filtro por barrio: ' + JSON.stringify(fz));
await p.evaluate(() => { location.hash = 'planes'; }); await p.waitForTimeout(120);
await p.goBack(); await p.waitForTimeout(120); await p.goBack(); await p.waitForTimeout(120);
(await p.evaluate(() => document.querySelector('#ballaro').offsetHeight)) ? bien('el botón atrás vuelve a la sección anterior') : mal('el botón atrás no vuelve');
await p.fill('#buscar', 'cappadonia'); await p.waitForTimeout(150); await p.click('#resultados a'); await p.waitForTimeout(400);
(await p.evaluate(() => { const n = [...document.querySelectorAll('.nombre')].find(x => /Cappadonia/.test(x.textContent)); const r = n.getBoundingClientRect(); return n.closest('details').open && r.top > 0 && r.bottom < innerHeight; })) ? bien('el buscador salta a la ficha y la abre') : mal('el buscador no lleva a la ficha');

grupo('EL VIAJE, CON EL RELOJ CAMBIADO');
for (const [h, espera] of [['2026-12-28T13:00', /Nochevieja en la plaza.*Vivaticket/s], ['2026-12-28T21:00', /Elegid lo que/], ['2026-12-30T09:00', /miércoles 30.*Planes para hoy/s], ['2026-12-31T13:20', /jueves 31/], ['2027-01-01T13:00', /viernes 1/], ['2027-01-02T10:00', /De vuelta/]]) {
  const q = await nav.newPage({ viewport: { width: 390, height: 844 } });
  await q.goto(URL_BASE + '?hoy=' + h); await q.waitForTimeout(500);
  const t = await q.evaluate(() => document.querySelector('#ahora').textContent);
  espera.test(t) ? bien(h + ' → ' + t) : mal(h + ' → ' + t);
  if (h.startsWith('2027-01-01')) { await q.click('#ahora a'); await q.waitForTimeout(150);
    const v = await q.evaluate(() => [...document.querySelectorAll('.plan')].filter(x => x.offsetHeight).map(x => x.dataset.d.split(' ')[2]));
    v.length > 9 && !v.includes('-1') ? bien('«Planes para hoy» quita los que ese día no se pueden (' + v.length + ')') : mal('planes del día 1: ' + v); }
  await q.close();
}
grupo('PLANES');
await p.evaluate(() => { location.hash = 'inicio'; }); await p.waitForTimeout(100); await p.click('#inicio [data-plan="noche"]'); await p.waitForTimeout(150);
const pn = await p.evaluate(() => ({ h: location.hash, g: [...document.querySelectorAll('.plan')].filter(x => x.offsetHeight).map(x => x.dataset.g) }));
pn.h === '#planes' && pn.g.length && pn.g.every(g => g.includes('noche')) ? bien('la portada lleva a los planes de ese tipo (' + pn.g.length + ')') : mal('filtro de planes: ' + JSON.stringify(pn));
await p.click('#pl-copas .pl-ok'); await p.click('#chipsPlan [data-g="mios"]');
(await p.evaluate(() => [...document.querySelectorAll('.plan')].filter(x => x.offsetHeight).map(x => x.id).join())) === 'pl-copas' ? bien('«Nos apetece» guarda y enseña solo los elegidos') : mal('«Nos apetece» no filtra');
await p.click('#chipsPlan [data-g=""]');
const cort = await p.evaluate(() => [...document.querySelectorAll('.pl-t h4, .pl-t small, .pl-t em')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > e.closest('.plan').getBoundingClientRect().right).map(e => e.textContent));
cort.length ? mal('textos cortados en los planes: ' + cort.join(' | ')) : bien('ningún título de plan sale cortado');
const horas = await p.evaluate(() => document.querySelectorAll('.parada, [data-dia-fecha]').length); horas ? mal('quedan restos del plan por días') : bien('no queda nada del plan por días');

grupo('MINI GUÍA DE USO');
for (const [w, h, tema] of [[390, 844, 'claro'], [390, 664, 'oscuro'], [844, 390, 'claro'], [1280, 850, 'claro']]) {
  const q = await nav.newPage({ viewport: { width: w, height: h } }); await q.goto(URL_BASE); await q.waitForTimeout(300);
  await q.evaluate(t => document.documentElement.setAttribute('data-tema', t), tema);
  await q.click('#gmAbre'); const malos = []; let n = 0;
  for (; n < 5; n++) { await q.waitForTimeout(150);
    if (process.env.FOTOS) await q.screenshot({ path: `${process.env.FOTOS}/g-${w}x${h}-${n}.png` });
    const m = await q.evaluate(() => { const c = document.querySelector('.gm-c').getBoundingClientRect(), k = document.querySelector('.gm-marco').getBoundingClientRect(); const e = [];
      if (c.top < 0 || c.bottom > innerHeight || c.left < 0 || c.right > innerWidth) e.push('se sale'); if (k.height < 40 || k.top > innerHeight - 30) e.push('marco fuera'); if (Math.min(c.bottom, k.bottom) - Math.max(c.top, k.top) > 4 && Math.min(c.right, k.right) - Math.max(c.left, k.left) > 4) e.push('se tapan'); return e.join(); });
    if (m) malos.push((n + 1) + ' ' + m); await q.click('.gm-si'); }
  await q.waitForTimeout(100); if (await q.evaluate(() => document.querySelectorAll('.gm-c, .gm-pieza').length || location.hash !== '#inicio')) malos.push('no se cierra');
  malos.length ? mal(`mini guía ${w}x${h}: ${malos.join(' | ')}`) : bien(`mini guía ${w}x${h}: cinco pasos y se cierra`); await q.close();
}

grupo('AUDIOS');
{
  const cx = await nav.newContext({ viewport: { width: 390, height: 844 } }), q = await cx.newPage(); q.setDefaultTimeout(15000);
  await q.goto(URL_BASE.replace('127.0.0.1', 'localhost')); await q.waitForFunction(() => navigator.serviceWorker.controller); await q.reload(); await q.waitForTimeout(400);
  const est = () => q.evaluate(() => { const a = document.getElementById('plAudio'); return { t: a.currentTime, p: a.paused, d: a.duration, son: document.querySelectorAll('#escuchar .sonando').length, src: a.src.split('/').pop() }; });
  await q.click('#inicio .au-ini'); await q.waitForTimeout(200);
  const n = await q.evaluate(() => [...document.querySelectorAll('#escuchar .pista')].filter(e => e.offsetHeight).length);
  n === 4 ? bien('la portada lleva a los cuatro audios') : mal('audios a la vista: ' + n);
  for (let i = 0; i < 4; i++) { await q.locator('#escuchar .pista').nth(i).click(); await q.waitForTimeout(1500); const e = await est(); const cat = await q.evaluate(i => AUDIOS[i].d, i);
    !e.p && e.t > .3 && e.son === 1 && Math.abs(e.d - cat) < 2 && cat >= 240 && cat <= 480 ? bien(`suena ${e.src} (${Math.floor(e.d / 60)}:${String(Math.floor(e.d % 60)).padStart(2, '0')})`) : mal('audio ' + i + ': ' + JSON.stringify(e)); }
  if (process.env.FOTOS) await q.screenshot({ path: process.env.FOTOS + '/audio-390.png' });
  // guardados primero: el http.server de Python no sirve trozos (Range) y sin ellos no se puede avanzar
  await q.click('#bajarAudios button'); await q.waitForFunction(() => /^✓/.test(document.querySelector('#bajarAudios button').textContent), null, { timeout: 60000 }).catch(() => mal('no se guardan'));
  await q.click('#plX'); await q.reload(); await q.waitForTimeout(500); await q.evaluate(() => { location.hash = 'escuchar'; }); await q.locator('#escuchar .pista').nth(3).click(); await q.waitForTimeout(1200);
  await q.evaluate(() => { const b = document.getElementById('plBarra'); b.value = 500; b.dispatchEvent(new Event('input')); b.dispatchEvent(new Event('change')); }); await q.waitForTimeout(700);
  const med = await est(); Math.abs(med.t - med.d / 2) < 5 ? bien('la barra salta a la mitad') : mal('barra: ' + JSON.stringify(med));
  await q.click('#plAtras'); await q.waitForTimeout(400); (await est()).t < med.t - 10 ? bien('«−15 s» retrocede') : mal('no retrocede');
  await q.click('#plX'); const tapa = await q.evaluate(() => getComputedStyle(document.getElementById('player')).visibility); await q.waitForTimeout(400);
  (await est()).p ? bien('al cerrar, se calla') : mal('sigue sonando al cerrar');
  await q.reload(); await q.waitForTimeout(600); await cx.setOffline(true); await q.reload(); await q.waitForTimeout(600);
  await q.evaluate(() => { location.hash = 'escuchar'; }); await q.waitForTimeout(200);
  await q.locator('#escuchar .pista').nth(3).click(); await q.waitForTimeout(1500); const off = await est();
  !off.p && off.t > 60 ? bien('sin conexión suena y sigue por donde iba') : mal('sin conexión: ' + JSON.stringify(off));
  /^✓/.test(await q.textContent('#bajarAudios button')) ? bien('recuerda que están guardados') : mal('olvida que están guardados');
  await q.locator('#plX').click(); await cx.setOffline(false);
  await q.evaluate(() => { location.hash = 'pl-monreale'; }); await q.waitForTimeout(300); await q.locator('#pl-monreale .pista').first().click(); await q.waitForTimeout(1200);
  (await est()).src.startsWith('3-') ? bien('en el plan de Monreale están los suyos') : mal('plan de Monreale sin audio');
  if (process.env.FOTOS) await q.screenshot({ path: process.env.FOTOS + '/audio-plan.png' });
  await q.fill('#buscar', 'historia'); await q.waitForTimeout(200); await q.click('#resultados a:has-text("Historia de Palermo")'); await q.waitForTimeout(1200); const bu = await est();
  bu.src.startsWith('1-') && !bu.p && await q.evaluate(() => document.querySelector('#escuchar').offsetHeight > 0) ? bien('el buscador encuentra los audios') : mal('buscador de audios: ' + JSON.stringify(bu));
  await cx.close();
  // el caso del avión: guardar SIN haberlos escuchado antes, quitar la conexión y darle al play
  const av = await nav.newContext(), v = await av.newPage(); v.setDefaultTimeout(60000);
  await v.goto(URL_BASE.replace('127.0.0.1', 'localhost')); await v.waitForFunction(() => navigator.serviceWorker.controller); await v.evaluate(() => { location.hash = 'escuchar'; });
  await v.click('#bajarAudios button'); await v.waitForFunction(() => /^✓/.test(document.querySelector('#bajarAudios button').textContent));
  await v.reload(); await v.waitForTimeout(700); await av.setOffline(true); await v.reload(); await v.waitForTimeout(700); let suenan = 0;
  for (let i = 0; i < 4; i++) { await v.locator('#escuchar .pista').nth(i).click(); await v.waitForTimeout(1500); if (await v.evaluate(() => !plAudio.paused && plAudio.currentTime > .3)) suenan++; }
  suenan === 4 ? bien('en modo avión, recién guardados, suenan los cuatro') : mal('en modo avión solo suenan ' + suenan);
  await av.close();
}

grupo('CONSOLA');
errores.length ? mal('errores de JavaScript: ' + [...new Set(errores)].slice(0,4).join(' | '))
               : bien('sin errores de JavaScript');

await nav.close();
console.log(`\n${fallos.length ? '⚠ ' + fallos.length + ' FALLO(S)' : '✓ todo correcto'}` +
            (avisos.length ? ` · ${avisos.length} aviso(s)` : ''));
fin(fallos.length ? 1 : 0);
