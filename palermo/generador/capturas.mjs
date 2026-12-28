// Capturas de la página en marcha, para revisar el diseño mirándolo.
import { existsSync, mkdirSync } from 'node:fs';
import { spawn } from 'node:child_process';
import path from 'node:path';
const RAIZ = path.join(import.meta.dirname, '..');
const donde = [path.join(RAIZ,'node_modules/playwright/index.mjs')].find(existsSync);
const { chromium } = await import(donde);
const { createServer } = await import('node:net');
const puerto = await new Promise((res, rej) => { const s = createServer();
  s.on('error', rej); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const srv = spawn('python3', ['-m','http.server',String(puerto),'-d',RAIZ,'-b','127.0.0.1'], {stdio:'ignore'});
await new Promise(r => setTimeout(r, 700));
const URL = `http://127.0.0.1:${puerto}/index.html`;
const salida = path.join(RAIZ, 'generador/datos-fuente/capturas');
mkdirSync(salida, { recursive: true });

// en el Mac a veces no baja el «headless shell» (la CDN corta a los 30 s): se usa el
// Chromium completo en modo sin ventana, que es el mismo motor
const nav = await chromium.launch().catch(() => chromium.launch({ channel: 'chromium' }));
const V = ['inicio','dia1','dia2','dia3','callejera','comer','probar','sitios','abre','mapa','ballaro','transporte','practico','frases','tiempo'];
for (const [pre, vp, esc] of [['m', { width: 390, height: 844 }, 2], ['d', { width: 1280, height: 850 }, 1]]) {
  const p = await nav.newPage({ viewport: vp, deviceScaleFactor: esc });
  await p.goto(URL, { waitUntil: 'networkidle' });
  for (const v of V) {
    await p.evaluate(v => { location.hash = v; }, v); await p.waitForTimeout(350);
    await p.screenshot({ path: `${salida}/${pre}-${v}.png` });
    if (['inicio','dia1','dia2','dia3'].includes(v)) { await p.evaluate(() => scrollTo(0, 760)); await p.waitForTimeout(300); await p.screenshot({ path: `${salida}/${pre}-${v}2.png` }); await p.evaluate(() => scrollTo(0, 1500)); await p.waitForTimeout(300); await p.screenshot({ path: `${salida}/${pre}-${v}3.png` }); }
  }
  await p.evaluate(() => { location.hash = 'sitios'; }); await p.waitForTimeout(200); await p.click('#listaSitios > li summary'); await p.waitForTimeout(300); await p.screenshot({ path: `${salida}/${pre}-ficha.png` });
  await p.evaluate(() => { location.hash = 'probar'; document.documentElement.setAttribute('data-tema','oscuro'); }); await p.waitForTimeout(200); await p.click('.probar-item summary'); await p.waitForTimeout(300); await p.screenshot({ path: `${salida}/${pre}-plato.png` });
}
await nav.close(); srv.kill();
console.log('capturas en', salida);
