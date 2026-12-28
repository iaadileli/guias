#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compone el mapa de la guía: un MAPA DE VERDAD de fondo (teselas de
OpenStreetMap) con las zonas encima, cada una en su coordenada real.
Genera img/mapa-pmo.jpg y generador/plantilla/c3-mapa.html.
OSM es ODbL: la atribución «© OpenStreetMap» va en el pie del mapa."""
import math, os, time, urllib.request
from PIL import Image, ImageEnhance

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UA = 'guia-viaje/1.0 (uso personal, una sola composicion)'
ZOOM = 15
OESTE, ESTE = 13.334, 13.382
SUR, NORTE  = 38.1035, 38.1300

# zona -> (lat, lon, sección, título, subtítulo, destacada, dónde va la etiqueta)
ZONAS = [
 (38.1100541, 13.3583155, '#ballaro', 'CASA', 'Via Albergheria', 'casa', 'abajo'),
 (38.1121, 13.3613, '#ballaro',  'Ballarò',        'el mercado',              True,  'derecha'),
 (38.1109, 13.3535, '#ballaro',  'Palacio Real',   'Capilla Palatina',        False, 'izquierda'),
 (38.1143, 13.3560, '#capo',     'Catedral',       'y sus tejados',           False, 'izquierda'),
 (38.1157, 13.3615, '#capo',     'Quattro Canti',  'y la Martorana',          False, 'arriba'),
 (38.1186, 13.3535, '#capo',     'El Capo',        'mercado de mañana',       True,  'arriba'),
 (38.1202, 13.3573, '#capo',     'Teatro Massimo', 'la ópera',                False, 'derecha'),
 (38.1186, 13.3638, '#kalsa',    'Vucciria',       'para la noche',           True,  'arriba'),
 (38.1163, 13.3705, '#kalsa',    'La Kalsa',       'palacios y oratorios',    True,  'derecha'),
 (38.1203, 13.3680, '#kalsa',    'La Cala',        'el puerto viejo',         False, 'derecha'),
 (38.1121, 13.3735, '#kalsa',    'Jardín Botánico','',                        False, 'abajo'),
 (38.1249, 13.3565, '#politeama','Politeama',      'pastelerías y cenas',     True,  'arriba'),
 (38.1168, 13.3413, '#politeama','La Zisa',        'palacio árabe-normando',  False, 'arriba'),
 (38.1118, 13.3395, '#politeama','Capuchinos',     'las catacumbas',          False, 'abajo'),
]

def x_tile(lon, z): return (lon + 180.0) / 360.0 * 2**z
def y_tile(lat, z):
    r = math.radians(lat)
    return (1.0 - math.log(math.tan(r) + 1/math.cos(r)) / math.pi) / 2.0 * 2**z

x0f, x1f = x_tile(OESTE, ZOOM), x_tile(ESTE, ZOOM)
y0f, y1f = y_tile(NORTE, ZOOM), y_tile(SUR, ZOOM)
x0, x1 = math.floor(x0f), math.ceil(x1f)
y0, y1 = math.floor(y0f), math.ceil(y1f)
ancho_t, alto_t = x1 - x0, y1 - y0
print('teselas: %d x %d = %d (zoom %d)' % (ancho_t, alto_t, ancho_t * alto_t, ZOOM))

cache = 'generador/datos-fuente/teselas'
os.makedirs(cache, exist_ok=True)
lienzo = Image.new('RGB', (ancho_t * 256, alto_t * 256), '#e8eef6')
bajadas = 0
for tx in range(x0, x1):
    for ty in range(y0, y1):
        ruta = '%s/%d-%d-%d.png' % (cache, ZOOM, tx, ty)
        if not os.path.exists(ruta):
            url = 'https://tile.openstreetmap.org/%d/%d/%d.png' % (ZOOM, tx, ty)
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=30) as r, open(ruta, 'wb') as f:
                f.write(r.read())
            bajadas += 1
            time.sleep(0.4)
        lienzo.paste(Image.open(ruta).convert('RGB'), ((tx - x0) * 256, (ty - y0) * 256))
print('teselas descargadas ahora:', bajadas, '· el resto, de la caché')

# recorte exacto al trozo que interesa
izq   = round((x0f - x0) * 256)
arr   = round((y0f - y0) * 256)
der   = round((x1f - x0) * 256)
abajo = round((y1f - y0) * 256)
mapa = lienzo.crop((izq, arr, der, abajo))
W, H = mapa.size
print('mapa recortado: %dx%d px' % (W, H))

# se aclara y desatura para que las etiquetas se lean por encima
mapa = ImageEnhance.Color(mapa).enhance(0.55)
mapa = Image.blend(mapa, Image.new('RGB', mapa.size, 'white'), 0.28)
# el SVG escala la imagen al viewBox, así que se puede guardar más pequeña que el recorte:
# 1007 KB en el móvil de alguien que va andando por la calle no tienen sentido
ANCHO_FINAL = 1250
if mapa.width > ANCHO_FINAL:
    mapa = mapa.resize((ANCHO_FINAL, round(H * ANCHO_FINAL / W)), Image.LANCZOS)
mapa.save('img/mapa-pmo.jpg', 'JPEG', quality=80, optimize=True, progressive=True)
print('img/mapa-pmo.jpg · %d KB' % (os.path.getsize('img/mapa-pmo.jpg') // 1024))

# ---- coordenadas de cada zona dentro de la imagen
def a_pixel(lat, lon):
    return ((x_tile(lon, ZOOM) - x0f) * 256, (y_tile(lat, ZOOM) - y0f) * 256)

puntos = []
for lat, lon, dest, titulo, sub, destaca, donde in ZONAS:
    px, py = a_pixel(lat, lon)
    assert 0 <= px <= W and 0 <= py <= H, 'fuera del mapa: %s' % titulo
    puntos.append((px, py, dest, titulo, sub, destaca, donde))
    print('  %-24s %6.0f, %6.0f  (%s)' % (titulo, px, py, donde))

# ---------------------------------------------------------------- el SVG
def escapa(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

filas = []
for px, py, dest, titulo, sub, destaca, donde in puntos:
    r = 13 if destaca else 10
    if donde == 'arriba':
        tx, ty, sy, anclaje = px, py - 28, py - 8, 'middle'
    elif donde == 'abajo':
        tx, ty, sy, anclaje = px, py + 36, py + 56, 'middle'
    elif donde == 'izquierda':
        tx, ty, sy, anclaje = px - 21, py + 2, py + 22, 'end'
    else:                                     # derecha
        tx, ty, sy, anclaje = px + 21, py + 2, py + 22, 'start'
    ancho = 22 + 12.5 * len(titulo)
    if anclaje == 'middle':   rx = tx - ancho / 2
    elif anclaje == 'end':    rx = tx - ancho
    else:                     rx = tx
    ry = min(ty, py) - 20
    rh = max(sy, py) - ry + 12
    clase = ' casa' if destaca == 'casa' else (' destaca' if destaca else '')
    filas.append(
      '''    <a class="m-punto%s" href="%s" aria-label="Ir a %s">
      <rect class="m-toca" x="%.0f" y="%.0f" width="%.0f" height="%.0f" rx="10"/>
      <circle cx="%.0f" cy="%.0f" r="%d"/>
      <text class="m-tit" x="%.0f" y="%.0f" text-anchor="%s">%s</text>
      <text class="m-sub" x="%.0f" y="%.0f" text-anchor="%s">%s</text>
    </a>''' % (clase, dest, escapa(titulo.replace('·', 'y')),
                min(rx, px - r - 5), ry, max(ancho, 2 * r + 10), rh,
                px, py, r, tx, ty, anclaje, escapa(titulo), tx, sy, anclaje, escapa(sub)))

html = '''
<section id="mapa" class="etapa-sec">
  <div class="kicker">Para hacerse el mapa mental</div>
  <h2>Dónde está cada cosa</h2>
  <p class="intro">El casco viejo se cruza a pie en media hora. De casa a la Catedral hay un paseo corto,
  y al Teatro Massimo o a la Vucciria se va andando sin prisa. <strong>Pulsad una zona</strong> y os lleva a ella;
  Mondello y Monreale quedan fuera del plano.</p>

  <div class="mapa-wrap">
  <svg viewBox="0 0 %d %d" class="mapa-svg" role="img"
       aria-label="Mapa de Palermo con las zonas de la guía señaladas; cada una es un enlace a su apartado">
    <image class="m-base" href="img/mapa-pmo.jpg" xlink:href="img/mapa-pmo.jpg"
           x="0" y="0" width="%d" height="%d" preserveAspectRatio="xMidYMid slice"/>
%s
  </svg>
  </div>

  <div class="mapa-pie sans">
    <span><i class="m-ll casa"></i>casa</span>
    <span><i class="m-ll destaca"></i>las zonas de la guía</span>
    <span><i class="m-ll"></i>otros sitios que se nombran</span>
    <span class="mapa-pinchar"><b>👆 Pulsad en una zona</b> y os lleva a ella</span>
    <span class="mapa-credito">Mapa: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a></span>
  </div>

  <div class="cerca-invita sans"><b>📍 ¿Ya estáis en la calle?</b> El GPS os ordena por distancia los
    <span data-total-sitios>150</span> sitios de la guía y os dice cuáles están abiertos.
    <button class="cerca-btn" onclick="abrirCerca()">¿Qué tengo cerca?</button></div>
</section>
''' % (W, H, W, H, chr(10).join(filas))

open('generador/plantilla/c3-mapa.html', 'w').write(html)
print('generador/plantilla/c3-mapa.html · %d zonas sobre el mapa' % len(puntos))
