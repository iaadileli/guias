#!/usr/bin/env python3
"""Monta index.html juntando las piezas de generador/plantilla/ (Palermo, dic-2026):
 - cada zona (plantilla/zonas/<z>.html) con sus huecos {{VER}} {{COMER}} {{TIENDAS}}
   rellenos con lo que deja construir.py
 - los créditos de las fotos en el pie, leídos de datos-fuente/creditos*.json"""
import json, re, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
P = 'generador/plantilla/'
ZONAS = ['ballaro', 'capo', 'kalsa', 'politeama', 'mondello', 'excursiones']
lee = lambda f: open(P + f).read() if os.path.exists(P + f) else ''

def zona(z):
    s = lee('zonas/%s.html' % z)
    for hueco, f in (('{{VER}}', '-ver'), ('{{COMER}}', '-comer')):
        assert hueco in s, 'falta %s en %s' % (hueco, z)
        s = s.replace(hueco, lee('zonas/%s%s.html' % (z, f)))
    return s

comer = lee('d3-comer.html')
for hueco, pieza in (('{{SITIOS}}', 'e-sitios.html'), ('{{ABRE}}', 'e-abre.html'),
                     ('{{PROBAR}}', 'e-probar.html'), ('{{PODIO}}', 'e-podio.html')):
    assert hueco in comer, 'falta ' + hueco
    comer = comer.replace(hueco, lee(pieza))
cab = lee('c1-cabecera.html').replace('{{ANTES}}', lee('e-antes.html')).replace('{{PLANES}}', lee('e-planes.html'))
partes = [lee(f) for f in ('head-nuevo.html', 'css-base.html', 'css-pmo.html', 'css-secciones.html', 'css-diseno.html', 'css-diseno2.html', 'css-guia.html', 'css-audio.html')] + [cab]
partes += [comer, lee('d2-callejera.html'), lee('c3-mapa.html')] + [zona(z) for z in ZONAS]
partes += [lee(f) for f in ('d1-escuchar.html', 'd5-transporte.html', 'd6-practico.html', 'd4-frases.html', 'd0-tiempo.html', 'd7-offline.html',
                            'd8-footer.html', 'js-tiempo.html', 'js-secciones.html', 'js-guia.html', '3-scripts.html')]
html = ''.join(partes).replace('{{REPRODUCTOR}}', lee('js-reproductor.html'))
assert '{{' not in html, 'queda un hueco sin rellenar: ' + html[html.index('{{'):html.index('{{') + 30]

# --- créditos de las fotos
c = {}
for f, pref in (('creditos.json', ''), ('creditos-platos.json', 'plato-')):
    ruta = 'generador/datos-fuente/' + f
    if os.path.exists(ruta):
        c.update({pref + k: v for k, v in json.load(open(ruta)).items()})
lis = '\n'.join(
    '    <li><a href="%s" target="_blank" rel="noopener">%s</a> · %s%s</li>'
    % (v['pagina'], v['titulo'], v['licencia'], (' · ' + v['autor']) if v.get('autor') else '')
    for v in c.values())
html, n = re.subn(r'(<ul id="creditos-fotos">)\s*(</ul>)', r'\1\n%s\n    \2' % lis.replace('\\', '\\\\'), html, count=1)
assert n == 1, 'no encontré dónde poner los créditos de las fotos'

html = html.replace('</style>\n<body>', '</style>\n</head>\n<body>', 1)
if not html.rstrip().endswith('</html>'):
    html = html.rstrip() + '\n</html>\n'
open('index.html', 'w').write(html)
print('index.html montado: %d KB · %d fichas · %d planes · créditos de %d fotos' % (len(html) // 1024, html.count('class="s-plega"'), html.count('plan-card'), len(c)))