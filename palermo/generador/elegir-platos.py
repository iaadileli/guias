#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Baja a img/platos/ la foto elegida de cada plato de «Qué hay que probar» ,
tras mirar las hojas de contacto de fotos-platos.json. Reutiliza thumb/baja/encoge de
elegir.py sin ejecutarlo. Créditos en datos-fuente/creditos-platos.json (montar.py los
pone en el pie, junto a los de las demás fotos)."""
import json, os, re, sys, time, urllib.parse
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
# funciones de elegir.py, sin disparar su bucle de descargas
fuente = open('generador/elegir.py').read().split('creditos = {}')[0].split('# con argumentos')[0]
exec(fuente)

# plato -> (clave en fotos-platos.json, índice elegido en su hoja de contacto, texto alternativo)
# dic-2026. Sin foto, porque ninguna candidata era el plato de verdad: quarume, rascature, bucatini con coliflor,
# involtini, pez espada, brioche con helado, setteveli y vino natural.
PLATOS = {
 'arancina':       ('arancina', 8, 'Una arancina en papel, con los tejados y las cúpulas de Palermo detrás'),
 'pane-panelle':   ('pane-panelle', 4, 'Bandeja de panelle recién fritas en un puesto, con los bollos al lado'),
 'sfincione':      ('sfincione', 4, 'Porción de sfincione, con la masa alta y esponjosa y el tomate por encima'),
 'pane-meusa':     ('pane-meusa', 2, 'Pani ca meusa en bollo con sésamo y un gajo de limón'),
 'stigghiola':     ('stigghiola', 2, 'Stigghiole asándose sobre las brasas'),
 'frittola':       ('frittola', 0, 'Un cucurucho de frittola en la mano, en el mercado de Ballarò, con una Vespa detrás'),
 'polpo':          ('polpo', 0, 'Pulpo cocido servido con aceite y limón'),
 'pane-cunzatu':   ('pane-cunzatu', 0, 'Pane cunzatu en un plato decorado, con tomate, queso y verduras por encima'),
 'pasta-sarde':    ('pasta-sarde', 0, 'Plato de pasta con le sarde servido en Palermo'),
 'pasta-norma':    ('pasta-norma', 3, 'Pasta alla Norma con berenjena, ricotta salata y albahaca'),
 'pasta-ricci':    ('pasta-ricci', 0, 'Espaguetis con erizo de mar y perejil'),
 'anelletti':      ('anelletti', 0, 'Plato de anelletti al horno con ragú'),
 'busiate':        ('busiate', 4, 'Busiate a la trapanesa con tomate y láminas de almendra'),
 'cous-cous':      ('cous-cous', 0, 'Cuscús de pescado con mejillones, servido en Trapani'),
 'sarde-beccafico':('sarde-beccafico', 0, 'Fila de sarde a beccafico, con naranja y laurel entre sardina y sardina'),
 'caponata':       ('caponata', 7, 'Fuente de caponata de berenjena'),
 'gambero-rosso':  ('gambero-rosso', 8, 'Caja de gambas rojas recién descargadas'),
 'parmigiana':     ('parmigiana', 9, 'Dos porciones de berenjenas a la parmesana con tomate y queso'),
 'cannolo':        ('cannolo', 6, 'Un cannolo con una guinda junto a un capuchino'),
 'cassata':        ('cassata', 6, 'Cassata siciliana vista desde arriba, con fruta confitada'),
 'granita':        ('granita', 6, 'Granita de almendra y chocolate con brioche'),
 'frutta-martorana':('frutta-martorana', 4, 'Bandejas de frutta martorana: mazapán con forma de fruta'),
 'iris':           ('iris', 2, 'Cuatro iris, bollos rebozados y fritos, en una cesta (versión de Catania)'),
 'cartoccio':      ('cartoccio', 0, 'Cartocci rellenos de ricotta y crema en una vitrina'),
 'sfincia':        ('sfincia', 6, 'Sfincia di San Giuseppe con crema de ricotta, pistacho y una guinda'),
 'gelo-mellone':   ('gelo-mellone', 0, 'Tartas de gelo di mellone decoradas con flores de jazmín'),
 'cassatella':     ('cassatella', 0, 'Cassatelle recién fritas con azúcar'),
 'biancomangiare': ('biancomangiare', 1, 'Biancomangiare con limón y pistacho en una cazuelita'),
 'marsala':        ('marsala', 0, 'Una botella de Marsala Vergine junto a una copa servida'),
 'spritz':         ('spritz', 9, 'Dos copas de spritz con rodajas de naranja'),
 'zibibbo':        ('zibibbo', 11, 'Racimo de uva moscatel de Alejandría, la del zibibbo'),
 'cafe':           ('cafe', 8, 'Una taza de café expreso visto desde arriba'),
}
cand = json.load(open('generador/datos-fuente/fotos-platos.json'))
os.makedirs('img/platos', exist_ok=True)
RUTA = 'generador/datos-fuente/creditos-platos.json'
cred = json.load(open(RUTA)) if os.path.exists(RUTA) else {}
for plato, (clave, idx, alt) in PLATOS.items():
    ruta = 'img/platos/%s.jpg' % plato
    c = cand[clave][idx]
    if os.path.exists(ruta) and cred.get(plato, {}).get('titulo') == c['t'][5:]:
        cred[plato]['alt'] = alt
        continue
    url, _, lic, autor = thumb(c['t'], 800)
    cd = 'generador/datos-fuente/cand/%s-%s.jpg' % (clave, idx)
    if os.path.exists(cd):
        import shutil; shutil.copy(cd, ruta)
    else:
        baja(url, ruta)
    w, h = encoge(ruta, 800)
    cred[plato] = {'titulo': c['t'][5:], 'licencia': lic, 'alt': alt,
                   'autor': re.sub(r'<[^>]+>', '', autor).strip()[:60],
                   'pagina': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(c['t'].replace(' ', '_'))}
    print('  %-13s %4d KB  %dx%d  [%s]' % (plato, os.path.getsize(ruta)//1024, w, h, lic))
    json.dump(cred, open(RUTA, 'w'), ensure_ascii=False, indent=1)
    time.sleep(3)
json.dump(cred, open(RUTA, 'w'), ensure_ascii=False, indent=1)
