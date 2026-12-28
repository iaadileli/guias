# -*- coding: utf-8 -*-
"""Mis decisiones sobre la investigación (dic-2026). Los datos están en
datos-fuente/investigacion/*.json con sus fuentes; aquí solo se decide qué entra y cómo se marca."""
import re
CASA = (38.1100541, 13.3583155)   # Via Albergheria

ZONAS = {
 'ballaro':   {'corto': 'Ballarò', 'etiqueta': 'Ballarò y el Palacio Real'},
 'capo':      {'corto': 'el Capo y la Catedral', 'etiqueta': 'el Capo, la Catedral y el Massimo'},
 'kalsa':     {'corto': 'la Kalsa y la Vucciria', 'etiqueta': 'la Kalsa y la Vucciria'},
 'politeama': {'corto': 'el Politeama', 'etiqueta': 'el Politeama y la Zisa'},
 'mondello':  {'corto': 'Mondello y la costa', 'etiqueta': 'Mondello y la costa'},
 'excursiones': {'corto': 'las excursiones', 'etiqueta': 'fuera de Palermo'},
}
# (tipo, nombre): duplicados entre listas, cerrados o sin nada que confirme que siguen
FUERA = {('bar', 'Moltivolti'), ('bar', 'CiCala'), ('tienda', 'I Segreti del Chiostro'), ('tienda', 'Pasticceria Costa'),
 ('tienda', 'Enoteca Picone'), ('tienda', 'Mercado del Capo'), ('tienda', 'Taller de pupi de la familia Argento'),
 ('tienda', 'Cittacotte'), ('plan', 'Teatro de pupi de la familia Argento'), ('dulce', 'Don Peppinu')}
_INV = 'a finales de diciembre de 2026 estaba cerrada, seguramente por temporada: miradla en Maps'
RETOQUE = {
 'BarConi': {'_aviso': _INV}, 'Belli Freschi': {'_aviso': _INV}, 'Gelateria Al Cassaro': {'_aviso': _INV},
 'Antichi Sapori Palermitani': {'zona': 'kalsa', '_aviso': 'lejos del centro, en la costa sureste: en autobús o taxi'},
 'Pasticceria Da Josè': {'_aviso': 'a unos 3 km del centro'},
 'Moltivolti': {'web': ''},          # su web lleva spam de casinos (dic-2026)
 'Enoteca Picone': {'_aviso': 'la entrada está, por obras, en Via Rosario Riolo 6'},
 'Panificio Pietro Bonaccorso': {'_aviso': 'no hemos podido confirmar que siga abriendo como siempre: miradlo en Maps'},
 "L'Acerba Osteria Dinamica": {'_aviso': 'las fuentes no coinciden ni en la dirección ni en el horario: llamad antes'},
 # coordenadas que el buscador no daba o daba mal
 'Trapani y Erice': {'lat': 38.0174, 'lon': 12.5140},
 'Cefalù': {'lat': 38.0398, 'lon': 14.0236},
 'Segesta': {'lat': 37.9410, 'lon': 12.8439},
 'Castellammare del Golfo y Scopello': {'lat': 38.0704, 'lon': 12.8182},
 'Reserva del Zingaro': {'lat': 38.0704, 'lon': 12.8182},
 'Bodegas Florio, en Marsala': {'lat': 37.7866, 'lon': 12.4464},
 'Mercado de Borgo Vecchio': {'lat': 38.1233, 'lon': 13.3617},
 "Rocky Basile (pane ca' meusa de la Vucciria)": {'lat': 38.1170, 'lon': 13.3639},
 'Oratorios de Serpotta: Santa Cita y Rosario': {'lat': 38.1205, 'lon': 13.3629},
}
ORDEN_PLAN = {n: i for i, n in enumerate(['Palacio Real y Capilla Palatina', 'Iglesia del Gesù (Casa Professa)', 'San Giovanni degli Eremiti',
 'Catedral y sus tejados', 'Quattro Canti y Fontana Pretoria', 'La Martorana', 'Santa Caterina: iglesia, claustro y terrazas', 'San Cataldo', 'Teatro Massimo',
 'Palazzo Abatellis', 'Oratorios de Serpotta: Santa Cita y Rosario', 'La Cala, Porta Felice y Foro Italico', 'Palazzo Butera', 'Jardín Botánico',
 'Museo de las Marionetas y función de pupi', 'Playa de Mondello', 'Catacumbas de los Capuchinos', 'Castillo de la Zisa',
 'Monreale: catedral de los mosaicos y claustro', 'Cefalù'])}
IMPRESCINDIBLES = ['arancina', 'pane-panelle', 'sfincione', 'pane-meusa', 'stigghiola', 'polpo', 'pasta-sarde', 'anelletti',
                   'sarde-beccafico', 'caponata', 'cannolo', 'cassata', 'brioche-gelato', 'marsala']
PODIO = [
 ('🥙 De pie', [('Pani ca\' Meusa Porta Carbone', 'el bocadillo de bazo, frente al puerto'), ('Friggitoria Chiluzzo', 'pane e panelle en la plaza'), ('Forno Storico Pietro Marino', 'sfincione, en vuestra calle')]),
 ('🍝 Trattoria', [('Trattoria Ai Cascinari', 'cocina palermitana de manual'), ('Buatta Cucina Popolana', 'para probar los clásicos sentados'), ('Trattoria Calessino', 'de mediodía, junto al mercado')]),
 ('🐟 Pescado', [('Osteria Mercede', 'la carta cambia con el pescado del día'), ('Corona Trattoria', 'casa familiar; hay que reservar'), ('Aja Mola', 'la versión moderna, junto a la Cala')]),
 ('🥖 Cannolo', [('Pasticceria Cappello', 'el mejor situado en las catas; cierra el miércoles'), ('I Segreti del Chiostro', 'enorme y dentro de un convento'), ('Pasticceria Costa', 'junto a los Quattro Canti, hasta tarde')]),
 ('🍰 Cassata', [('Oscar 1965', 'la preferida de la crítica; lejos del centro'), ('Pasticceria Costa', 'la mejor sin salir del centro'), ('Bar Rosanero', 'en un bar de barrio')]),
 ('🍨 Brioche con helado', [('Cappadonia Gelati', 'el mejor helado de la ciudad'), ('Gelateria Da Ciccio (Adelfio)', 'popular, detrás de la estación'), ('Bar Marocco', 'enfrente de la Catedral')]),
 ('🍷 Una copa', [('Scecco Rampante', 'vino siciliano a un paseo de casa'), ('Taverna Azzurra', 'la taberna de la Vucciria'), ('Dal Barone', 'vino natural en el bordillo')]),
]

DIAS = ['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom']
def dias(x):
    """«lun cerrado · mar 12:30-15 / 19:30-23 · …» -> 7 textos ('' = cerrado), o None si falta alguno."""
    h, out = x.get('horario') or '', []
    for d in DIAS:
        m = re.search(r'(?:^|·)\s*%s\s+([^·]*)' % d, h)
        if not m: return None
        t = re.sub(r'\([^)]*\)', '', m.group(1)).strip()
        out.append('' if t.lower().startswith('cerr') else t)
    return out

def franjas(t):
    v = []
    for a, am, b, bm in re.findall(r'(\d{1,2})(?::(\d\d))?\s*[-–]\s*(\d{1,2})(?::(\d\d))?', t):
        a, b = int(a) * 60 + int(am or 0), int(b) * 60 + int(bm or 0)
        v.append([a, b if b > a else b + 1440])
    return v

def abre(x):
    ds = dias(x)
    if not ds: return None
    out = []
    for t in ds:
        f = franjas(t)
        if not t: out.append('—')
        elif not f: out.append('?')
        else:
            dia = any(a < 15 * 60 for a, b in f)
            noche = any(b >= 20 * 60 + 30 for a, b in f)
            out.append('sí' if dia and noche else ('noche' if noche else 'mediodía'))
    return out

def horario_corto(h):
    """Junta días seguidos con el mismo horario: «lun-vie 9-14 · sáb 9-13 · dom cerrado»."""
    ds = dias({'horario': h})
    if not ds: return h
    out, i = [], 0
    while i < 7:
        j = i
        while j + 1 < 7 and ds[j + 1] == ds[i]: j += 1
        d = 'todos los días' if (i, j) == (0, 6) else (DIAS[i] if i == j else '%s%s%s' % (DIAS[i], ' y ' if j == i + 1 else '-', DIAS[j]))
        out.append('%s %s' % (d, ds[i] or 'cerrado')); i = j + 1
    return ' · '.join(out)
