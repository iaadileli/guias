#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye las piezas de la guía de Palermo (dic-2026).
Fuente única: datos-fuente/investigacion/*.json (con sus fuentes) + curado.py (decisiones).
Genera zonas/<zona>-{ver,comer,tiendas}.html, comer/leyenda.html, e-abre.html, e-probar.html
y sitios.js (el GPS: categoría, platos que se prueban en cada sitio y horario de los siete días)."""
import html, json, math, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curado as C
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
INV, P = 'generador/datos-fuente/investigacion/', 'generador/plantilla/'
os.makedirs(P + 'zonas', exist_ok=True); os.makedirs(P + 'comer', exist_ok=True)
def carga(f): return json.load(open(INV + f)) if os.path.exists(INV + f) else []
esc = lambda t: html.escape(str(t or ''), quote=False)

# ------------------------------------------------------------------ sellos
SVG = {
 'calle':   '<path d="M12 3 21 20H3z"/>',
 'mercado': '<path d="M3 4h18l1 6a3 3 0 0 1-5 1.5 3 3 0 0 1-5 0 3 3 0 0 1-5 0A3 3 0 0 1 2 10zM4 14h16v7H4z"/>',
 'dulce':   '<path d="M5 11a7 7 0 0 1 14 0zM4 13h16l-2.5 8h-11z"/>',
 'helado':  '<path d="M6 10a6 6 0 0 1 12 0zM7 12h10l-5 10z"/>',
 'cafe':    '<path d="M4 9h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16 10.5h1.5a2.5 2.5 0 0 1 0 5H16" fill="none" stroke="currentColor" stroke-width="2"/>',
 'vino':    '<path d="M7 3h10v5a5 5 0 0 1-4 4.9V19h3v2H8v-2h3v-6.1A5 5 0 0 1 7 8z"/>',
 'pescado': '<path d="M2 12c4-6 11-6 15-1l5-4v10l-5-4c-4 5-11 5-15-1z"/>',
 'leyenda': '<path d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5-5.8-3-5.8 3 1.1-6.5L2.6 9.4l6.5-.9z"/>',
 'capricho':'<path d="M6 3h12l4 6-10 12L2 9z"/>',
 'tienda':  '<path d="M5 8h14l-1 13H6z"/><path d="M9 10V6.5a3 3 0 0 1 6 0V10" fill="none" stroke="currentColor" stroke-width="2"/>',
 'barato':  '<path d="M11.5 2.5H20a1.5 1.5 0 0 1 1.5 1.5v8.5L12 21.5 2.5 12z"/>',
}
TITULO = {'calle': 'comida callejera', 'mercado': 'mercado', 'dulce': 'pastelería', 'helado': 'helado y granita',
          'cafe': 'café', 'vino': 'vino y copas', 'pescado': 'pescado', 'leyenda': 'casa histórica',
          'capricho': 'el capricho', 'tienda': 'para llevarse', 'barato': 'se come por menos de 15 €'}
COLOR = {'calle': '#b4471f', 'mercado': '#3d6b35', 'dulce': '#a63a6b', 'helado': '#1f7a8c', 'cafe': '#6b4a33',
         'vino': '#7a1f3d', 'pescado': '#23608f', 'leyenda': '#8a6a1f', 'capricho': '#4a3f8f',
         'tienda': '#5c5470', 'barato': '#2f6f4f'}
def cuerpo_sello(k): return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">%s</svg>' % SVG[k]
def sello(k): return '<span class="sello %s" title="%s">%s</span>' % (k, TITULO[k], cuerpo_sello(k))
NOTA = {3: 'imprescindible', 2: 'muy bueno', 1: 'correcto, o plan B'}
def estrellas(r):
    if not r: return ''
    return ('<span class="nota n%d" title="%d de 3: %s" aria-label="%d de 3 estrellas: %s">%s<i>%s</i></span>'
            % (r, r, NOTA[r], r, NOTA[r], '★' * r, '☆' * (3 - r)))
def consulta(x):
    d = x.get('direccion') or ''
    return urllib.parse.quote('%s, %s' % ((x.get('_q') or x['nombre']).split(' (')[0], d if 'palermo' in d.lower() or x['_zona'] == 'excursiones' else d + ', Palermo'))
def maps(x): return 'https://www.google.com/maps/search/?api=1&query=' + consulta(x)

# --------------------------------------------------------------- coordenadas
CACHE = 'generador/datos-fuente/coordenadas.json'
coords = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def geo(x):
    if x.get('lat') and x.get('lon'): return float(x['lat']), float(x['lon'])
    m = re.search(r'(38\.\d{4,}),\s*(13\.\d{4,})', x.get('notas') or '')
    if m: return float(m.group(1)), float(m.group(2))
    q = (x.get('direccion') or '').split('(')[0].split(' · ')[0].strip()
    if not q: return None
    if q not in coords:
        url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
            {'q': q if 'palermo' in q.lower() else q + ', Palermo', 'format': 'json', 'limit': 1, 'countrycodes': 'it'})
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'guia-viaje/1.0'}), timeout=20))
            coords[q] = [float(r[0]['lat']), float(r[0]['lon'])] if r else None
        except Exception as e:
            print('  geo falla', q, e); return None
        time.sleep(1.2); print('  geo %s → %s' % (q, coords[q]))
    return coords[q]
def km(a, b):
    r = math.pi / 180
    h = math.sin((b[0]-a[0])*r/2)**2 + math.cos(a[0]*r)*math.cos(b[0]*r)*math.sin((b[1]-a[1])*r/2)**2
    return 12742 * math.asin(math.sqrt(h))
def desde_casa(x):
    c = x['_c']
    if not c or x['_zona'] in ('excursiones', 'mondello'): return ''
    m = max(1, round(km(C.CASA, c) * 1.3 * 1000 / 75))
    return 'a unos %d min andando de casa' % m if m <= 45 else ''

# ------------------------------------------------------------------- datos
def con_curado(lista, tipo):
    out = []
    for x in lista:
        if (tipo, x['nombre']) in C.FUERA: continue
        x = dict(x); x.update(C.RETOQUE.get(x['nombre'], {}))
        x['_tipo'], x['_zona'] = tipo, x['zona']
        if x['_zona'] not in C.ZONAS: print('  ¡SIN ZONA!', x['nombre'], x['zona']); continue
        x['_c'] = geo(x)
        out.append(x)
    return out
REST, CALLE = con_curado(carga('restaurantes.json'), 'comer'), con_curado(carga('calle.json'), 'calle')
DULCE, BARES = con_curado(carga('dulce.json'), 'dulce'), con_curado(carga('bares.json'), 'bar')
TIENDAS, PLANES = con_curado(carga('tiendas.json'), 'tienda'), con_curado(carga('planes.json'), 'plan')
json.dump(coords, open(CACHE, 'w'), ensure_ascii=False, indent=1)
PLATOS = carga('platos.json')
NOMBRE_PLATO = {p['clave']: p['nombre'] for p in PLATOS}

def sellos_de(x):
    if '_sellos' in x: return x['_sellos']
    t, k = x['_tipo'], x.get('tipo')
    if t == 'plan': return []
    if t == 'tienda': return ['tienda']
    if t == 'bar': return ['vino']
    if t == 'dulce': return [{'heladeria': 'helado', 'cafe': 'cafe'}.get(k, 'dulce')]
    if t == 'calle': return ['mercado'] if k == 'mercado' else ['calle']
    s = [k] if k in ('pescado', 'capricho') else []
    if (x.get('precio') or '').strip() == '€': s.append('barato')
    return s

FOT = 'generador/datos-fuente/creditos-platos.json'
fotos = json.load(open(FOT)) if os.path.exists(FOT) else {}
EMO = {'calle': '🥙', 'comer': '🍝', 'dulce': '🍨', 'bar': '🍷', 'tienda': '🛍️'}
TIPO = {'calle': 'De pie', 'comer': 'Mesa', 'dulce': 'Dulce y café', 'bar': 'Copas', 'tienda': 'Para llevar'}
def li_sitio(x):
    datos = []
    if x.get('horario'): datos.append('🕐 ' + esc(C.horario_corto(x['horario'])))
    else: datos.append('🕐 sin horario fiable: miradlo en Maps')
    pr = ' · '.join(t for t in [x.get('precio'), x.get('precio_txt')] if t)
    if pr: datos.append('💶 ' + esc(pr))
    if x.get('reservar') and x['_tipo'] in ('comer', 'bar'): datos.append('📞 ' + esc(x['reservar']))
    casa = desde_casa(x)
    if casa: datos.append('🏠 ' + casa)
    if not x.get('verificado', True) and not x.get('_aviso'): x['_aviso'] = 'sin confirmar del todo: miradlo en Maps antes de ir'
    if x.get('_aviso'): datos.append('<b>⚠ %s</b>' % esc(x['_aviso']))
    k = next((k for k in x.get('prueba') or [] if k in fotos), None)
    mini = '<img class="s-mini" src="img/platos/%s.jpg" alt="" loading="lazy" width="64" height="64">' % k if k else '<span class="s-mini s-emo" aria-hidden="true">%s</span>' % EMO[x['_tipo']]
    linea = [TIPO[x['_tipo']], C.ZONAS[x['_zona']]['corto'][:1].upper() + C.ZONAS[x['_zona']]['corto'][1:]]
    if casa: linea.append(casa.replace('a unos ', '').replace(' andando de casa', ' a pie'))
    h = ['      <li data-t="%s" data-z="%s"><details class="s-plega"><summary>%s<span class="s-cab"><span class="nombre">%s</span>%s<small>%s</small></span></summary><div class="s-cuerpo">' % (
         x['_tipo'], x['_zona'], mini, esc(x['nombre']), estrellas(x.get('nota')) if x['_tipo'] != 'tienda' else '', esc(' · '.join(linea))),
         '        <p>%s</p>' % esc(' '.join(t for t in [x.get('que_es'), x.get('por_que')] if t))]
    if x.get('que_pedir'):
        h.append('        <span class="pedir"><b>%s</b> %s</span>' % ('Buscad' if x['_tipo'] == 'tienda' else 'Pedid', esc(x['que_pedir'])))
    datos.insert(0, '📌 ' + esc((x.get('direccion') or '').replace(', Palermo', '')))
    h.append('        <ul class="s-datos">%s</ul>' % ''.join('<li>%s</li>' % d for d in datos))
    enl = ['<a href="%s" target="_blank" rel="noopener">📍 Abrir en Maps</a>' % maps(x)]
    web = (x.get('web') or '').split(' ')[0]
    if web.startswith('http'): enl.append('<a href="%s" target="_blank" rel="noopener">🌐 Web</a>' % esc(web))
    h.append('        <div class="s-bot">' + ''.join(enl) + '</div></div></details></li>')
    return '\n'.join(h)
ORDEN = lambda x: (-(x.get('nota') or 0), x['nombre'])
def bloque(titulo, items, clase='comer'):
    if not items: return ''
    corte = 5 if len(items) > 6 else len(items)      # las listas largas enseñan los cinco mejores y pliegan el resto
    h = ['  <div class="%s">' % clase, '    <h3>%s</h3>' % titulo, '    <ul class="sitios">'] + [li_sitio(x) for x in items[:corte]] + ['    </ul>']
    if items[corte:]:
        h += ['    <details class="mas-sitios"><summary>Ver %d más</summary>' % len(items[corte:]), '    <ul class="sitios">'] + [li_sitio(x) for x in items[corte:]] + ['    </ul></details>']
    return '\n'.join(h + ['  </div>']) + '\n'

def plan_html(x, plegado):
    tit = esc(x['nombre'])
    sub = ' · '.join(t for t in [x.get('precio_eur'), x.get('duracion')] if t)
    h = ['      <p>%s</p>' % esc(' '.join(t for t in [x.get('que_es'), x.get('por_que')] if t))]
    datos = []
    if x.get('horario'): datos.append('🕐 ' + esc(C.horario_corto(x['horario'])))
    if sub: datos.append('🎟️ ' + esc(sub))
    if desde_casa(x): datos.append('🏠 ' + desde_casa(x))
    h.append('      <ul class="s-datos">%s</ul>' % ''.join('<li>%s</li>' % d for d in datos))
    if x.get('truco'): h.append('      <div class="tip">%s</div>' % esc(x['truco']))
    enl = ['<a href="%s" target="_blank" rel="noopener">📍 Abrir en Maps</a>' % maps(x)]
    web = (x.get('web') or '').split(' ')[0]
    if web.startswith('http'): enl.append('<a href="%s" target="_blank" rel="noopener">🌐 Web</a>' % esc(web))
    h.append('      <div class="s-bot">%s</div>' % ''.join(enl))
    if plegado:
        return '    <details class="plan-card plan-mas"><summary><h4>%s</h4><small>%s</small></summary>\n%s\n    </details>' % (tit, esc(x.get('duracion') or ''), '\n'.join(h))
    return '    <div class="dia plan-card"><h4>%s</h4>\n%s\n    </div>' % (tit, '\n'.join(h))

for z, d in C.ZONAS.items():
    planes = sorted([x for x in PLANES if x['_zona'] == z], key=lambda x: C.ORDEN_PLAN.get(x['nombre'], 50))
    ver = '  <h3 class="sub-h">No os lo perdáis</h3>\n  <div class="dias planes">\n%s\n  </div>\n' % '\n'.join(plan_html(x, False) for x in planes[:3])
    if planes[3:]: ver += '  <h3 class="sub-h">Si os sobra tiempo</h3>\n  <div class="planes-mas">\n%s\n  </div>\n' % '\n'.join(plan_html(x, True) for x in planes[3:])
    open(P + 'zonas/%s-ver.html' % z, 'w').write(ver)
    n = sum(1 for x in CALLE + REST + DULCE + BARES if x['_zona'] == z)
    open(P + 'zonas/%s-comer.html' % z, 'w').write('  <a class="ir-comer sans" href="#sitios" data-zona="%s">🍽️ Dónde comer aquí <span>%d sitios ›</span></a>\n' % (z, n))
lejos = lambda x: km(C.CASA, x['_c']) if x['_c'] else 99
todos = sorted(CALLE + REST + DULCE + BARES + TIENDAS, key=lambda x: (-(x.get('nota') or 0), lejos(x)))
open(P + 'e-sitios.html', 'w').write('    <ul class="sitios" id="listaSitios">\n' + '\n'.join(map(li_sitio, todos)) + '\n    </ul>\n')
print('e-sitios.html · %d fichas' % len(todos))

# ------------------------------------------------------------------- plan por días
POR_NOMBRE = {x['nombre']: x for x in PLANES + CALLE + REST + DULCE + BARES}
def enlaza(t):
    def f(m):
        n, _, txt = m.group(1).partition('|')
        return '<a class="mapa" href="%s" target="_blank" rel="noopener">%s</a>' % (maps(POR_NOMBRE[n]), txt or n)
    return re.sub(r'\[\[(.+?)\]\]', f, t)
linea, dias = ['  <ol class="linea-dias">'], []
for i, d in enumerate(C.DIAS_PLAN, 1):
    linea.append('    <li><a href="#dia%d"><b>%s · %s</b><span>%s</span></a></li>' % (i, d['n'], d['tit'], d['corto']))
    dias.append('  <article class="dia-plan" id="dia%d">\n    <div class="banner"><img loading="lazy" decoding="async" src="img/%s.jpg" alt="%s"><div class="pie">%s</div></div>\n    <h3>%s · %s</h3>\n    <p class="fechas-chip">Id %s</p>\n%s\n    <div class="tip">%s</div>\n  </article>' % (
        i, d['foto'], html.escape(d['pie']), d['pie'], d['n'], d['tit'], d['cuando'],
        '\n'.join('    <div class="momento"><b>%s</b><p>%s</p></div>' % (m, enlaza(t)) for m, t in d['partes']), d['ojo']))
open(P + 'e-linea.html', 'w').write('\n'.join(linea + ['  </ol>']) + '\n')
open(P + 'e-dias.html', 'w').write('\n'.join(dias) + '\n  <div class="tip"><b>Si llueve.</b> %s</div>\n' % enlaza(C.LLUVIA))

open(P + 'comer/leyenda.html', 'w').write('  <div class="leyenda-sellos">' + ''.join(
    '<span><i style="background:%s">%s</i>%s</span>' % (COLOR[k], cuerpo_sello(k), TITULO[k]) for k in SVG) +
  '<span><b class="nota n3">★★★</b> imprescindible · <b class="nota n2">★★<i>☆</i></b> muy bueno · '
  '<b class="nota n1">★<i>☆☆</i></b> correcto o plan B</span></div>\n')

# --------------------------------------------------------------- sitios.js
js, faltan = [], []
for x in CALLE + REST + DULCE + BARES + TIENDAS + PLANES:
    if x['_zona'] == 'excursiones': continue
    if not x['_c']: faltan.append(x['nombre']); continue
    s, ds = sellos_de(x), C.dias(x)
    js.append({'n': x['nombre'], 'z': (x.get('direccion') or '').split(', Palermo')[0], 'e': C.ZONAS[x['_zona']]['etiqueta'],
               'c': x['_tipo'], 's': s[0] if s else '', 'r': (x.get('nota') or 0) if x['_tipo'] not in ('plan', 'tienda') else 0,
               'la': round(x['_c'][0], 6), 'lo': round(x['_c'][1], 6), 'ap': 0, 'q': consulta(x),
               'p': [k for k in x.get('prueba') or [] if k in NOMBRE_PLATO],
               'h': [C.franjas(t) for t in ds] if ds and all(not t or C.franjas(t) for t in ds) else None})
open('sitios.js', 'w').write('const PLATOS=%s;\nconst SITIOS=%s;\n' % (
    json.dumps(NOMBRE_PLATO, ensure_ascii=False, separators=(',', ':')), json.dumps(js, ensure_ascii=False, separators=(',', ':'))))
print('sitios.js · %d sitios · %d con horario%s' % (len(js), sum(1 for j in js if j['h']), ' · SIN COORDENADAS: ' + ', '.join(faltan) if faltan else ''))

# ---------------------------------------------------------- quién abre cada día
filas = []
for x in sorted(REST, key=ORDEN):
    hs = C.abre(x)
    if (x.get('nota') or 0) < 2 or not hs: continue
    filas.append('      <tr><td class="ab-n"><a href="#%s">%s</a></td>%s</tr>' % (x['_zona'], esc(x['nombre']), ''.join(
        '<td class="%s">%s</td>' % ({'sí': 'ab-si', '—': 'ab-no'}.get(v, 'ab-medio'), v) for v in hs)))
open(P + 'e-abre.html', 'w').write('  <div class="tabla-wrap">\n    <table class="hoteles tabla-abre">\n      <thead><tr><th></th>%s</tr></thead>\n      <tbody>\n%s\n      </tbody>\n    </table>\n  </div>\n'
    % (''.join('<th>%s</th>' % d for d in C.DIAS), '\n'.join(filas)))
print('e-abre.html · %d filas' % len(filas))

# ---------------------------------------------------------------------- podio
TODOS = {x['nombre']: x for x in CALLE + REST + DULCE + BARES}
h = ['  <div class="podio">']
for (tit, tres), fk in zip(C.PODIO, C.FOTO_PODIO):
    h.append('    <div class="podio-col"><img src="img/platos/%s.jpg" alt="%s" loading="lazy" width="800" height="600"><div class="podio-cab">%s</div><ol>' % (fk, html.escape(fotos[fk]['alt']), tit))
    for n, t in tres:
        x = TODOS[n]
        h.append('      <li><a href="%s" target="_blank" rel="noopener"><b>%s</b></a> <small>%s · %s</small></li>' % (maps(x), esc(n.split(' (')[0]), t, C.ZONAS[x['_zona']]['corto']))
    h.append('    </ol></div>')
open(P + 'e-podio.html', 'w').write('\n'.join(h + ['  </div>']) + '\n')

# ----------------------------------------------------------------- qué probar
GRUPOS = [('calle', 'En la calle', 'De pie, con las manos y por muy poco dinero.'),
          ('pasta', 'Pasta', 'Los primeros de cualquier trattoria.'),
          ('segundos', 'Antipasti, verdura, pescado y carne', 'Lo que se pide para compartir y lo que va después.'),
          ('dulces', 'Dulces, helados y granita', 'Aquí Palermo juega en otra liga.'),
          ('bebida', 'Para beber', 'Con la comida, antes o después.')]
FOT = 'generador/datos-fuente/creditos-platos.json'
fotos = json.load(open(FOT)) if os.path.exists(FOT) else {}
orden_impr = {k: i for i, k in enumerate(C.IMPRESCINDIBLES)}
CHIP = {'calle': '🥙 En la calle', 'pasta': '🍝 Pasta', 'segundos': '🐟 Platos', 'dulces': '🍰 Dulces', 'bebida': '🍷 Beber'}
h = ['  <div class="chips sans" id="chipsProbar"><button class="activo" data-g="impr">⭐ Imprescindibles</button>' +
     ''.join('<button data-g="%s">%s</button>' % kv for kv in CHIP.items()) + '</div>', '  <div class="probar">']
for p in sorted(PLATOS, key=lambda p: (orden_impr.get(p['clave'], 99), list(CHIP).index(p['grupo']))):
    k = p['clave']
    en = sorted([x for x in CALLE + REST + DULCE + BARES if k in (x.get('prueba') or [])], key=ORDEN)[:3]
    img = ('<img src="img/platos/%s.jpg" alt="%s" loading="lazy" width="800" height="600">' % (k, html.escape(fotos[k]['alt'])) if k in fotos
           else '<span class="pr-emo" aria-hidden="true">%s</span>' % CHIP[p['grupo']].split(' ')[0])
    t = '<p>%s</p>' % esc(p['que_es'])
    if p.get('ojo'): t += '<p class="ojo">⚠ %s</p>' % esc(p['ojo'])
    if en: t += '<p class="donde"><b>Dónde:</b> %s</p>' % ' · '.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (maps(x), esc(x['nombre'])) for x in en)
    if any(k in j['p'] for j in js): t += '<button type="button" class="pr-gps sans" data-plato="%s">📍 El más cercano</button>' % k
    h.append('    <div class="probar-item" data-clave="%s" data-g="%s%s"><details><summary>%s<h4>%s</h4><small>%s%s</small></summary><div class="pr-t">%s</div></details><button type="button" class="pr-ok" aria-pressed="false">＋</button></div>'
             % (k, 'impr ' if k in orden_impr else '', p['grupo'], img, esc(p['nombre']), esc(p.get('nombre_es') or ''), ' · para valientes' if p.get('picante_o_raro') == 2 else '', t))
h.append('  </div>')
open(P + 'e-probar.html', 'w').write('\n'.join(h) + '\n')
print('e-probar.html · %d platos, %d con foto' % (len(PLATOS), sum(1 for p in PLATOS if p['clave'] in fotos)))
