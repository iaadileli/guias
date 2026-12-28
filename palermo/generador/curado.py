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
 ('Trattoria', [('Trattoria Ai Cascinari', 'cocina palermitana de manual'), ('Buatta Cucina Popolana', 'para probar los clásicos sentados'), ('Trattoria Calessino', 'de mediodía, junto al mercado')]),
 ('Pescado', [('Osteria Mercede', 'la carta cambia con el pescado del día'), ('Corona Trattoria', 'casa familiar; hay que reservar'), ('Aja Mola', 'la versión moderna, junto a la Cala')]),
 ('De pie', [('Pani ca\' Meusa Porta Carbone', 'el bocadillo de bazo, frente al puerto'), ('Friggitoria Chiluzzo', 'pane e panelle en la plaza'), ('Forno Storico Pietro Marino', 'sfincione, en vuestra calle')]),
 ('Cannolo', [('Pasticceria Cappello', 'el mejor situado en las catas; cierra el miércoles'), ('I Segreti del Chiostro', 'enorme y dentro de un convento'), ('Pasticceria Costa', 'junto a los Quattro Canti, hasta tarde')]),
 ('Brioche con helado', [('Cappadonia Gelati', 'el mejor helado de la ciudad'), ('Gelateria Da Ciccio (Adelfio)', 'popular, detrás de la estación'), ('Bar Marocco', 'enfrente de la Catedral')]),
 ('Cassata', [('Oscar 1965', 'la preferida de la crítica; lejos del centro'), ('Pasticceria Costa', 'la mejor sin salir del centro'), ('Bar Rosanero', 'en un bar de barrio')]),
 ('Una copa', [('Scecco Rampante', 'vino siciliano a un paseo de casa'), ('Taverna Azzurra', 'la taberna de la Vucciria'), ('Dal Barone', 'vino natural en el bordillo')]),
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

# ------------------------------------------------------------------ plan por días: 30-dic-2026 a 1-ene-2027
# Cada parada: hora, título, ref (nombre exacto de una ficha, o texto de búsqueda en Maps + coordenadas), texto, foto, aviso, teléfono.
# PLANES SUELTOS (como en la guía de Londres): ni horas ni orden, ellos eligen.
# d = qué tal va cada día (30, 31, 1): 1 va bien · 0 sin confirmar · -1 no se puede. s = sitios (nombre, ref de ficha o None, nota, tel, búsqueda, coordenadas)
PLANES_SUELTOS = [
 {'id': 'ballaro', 'g': 'comer pasear', 't': 'Picotear en Ballarò', 'c': 'El mercado, al lado de casa', 'dur': '1-2 h', 'f': 'ballaro',
  'x': 'El mercado más vivo de Palermo. Se cruza despacio y se pica algo frito o un trozo de sfincione caliente. Preguntad el precio antes de que lo preparen.',
  's': [('Mercado de Ballarò', 'Mercado de Ballarò', 'panelle, crocchè y frittola'), ('Forno Pietro Marino', 'Forno Storico Pietro Marino', 'sfincione, en vuestra calle'), ('Antonello', 'Antonello Street Food – Specialità Arancine', 'arancine')],
  'd': [(1, 'el mejor día'), (0, 'puede recoger antes'), (0, 'no contéis con el mercado')]},
 {'id': 'capo', 'g': 'comer pasear', 't': 'El mercado del Capo', 'c': 'Pescado, verdura y fritos', 'dur': '1 h', 'f': 'pescado-capo',
  'x': 'Más pequeño y más de barrio que Ballarò. Es cosa de mañana: hacia las dos ya han recogido.',
  's': [('Mercado del Capo', 'Mercado del Capo', 'de 7 a 14'), ('Isgrò al Capo', None, 'para sentarse a comer al lado', '', 'Isgrò al Capo, Via Mura di Porta Carini 68, Palermo', (38.1186, 13.3535))],
  'd': [(1, 'por la mañana'), (0, 'id pronto'), (0, 'no contéis con el mercado')]},
 {'id': 'callejeo', 'g': 'comer pasear', 't': 'Comer sin sentarse', 'c': 'Arancina, panelle, bazo y sfincione', 'dur': 'lo que aguantéis', 'f': 'platos/arancina',
  'x': 'Una pieza para los dos en cada sitio, y al siguiente. Hay siete puestos señalados: hacedlos todos o quedaos con dos.',
  's': [('Porta Carbone', "Pani ca' Meusa Porta Carbone", 'bocadillo de bazo, frente al puerto'), ('Friggitoria Chiluzzo', 'Friggitoria Chiluzzo', 'pane e panelle, hasta las cuatro'), ('Passìu', None, 'de todo un poco, y abre en fiestas', '+39 338 302 2335', 'Passìu, Via Bandiera 39, Palermo', (38.11850, 13.36117))],
  'd': [(1, 'todo abierto'), (0, 'Passìu, seguro: 12:45-23'), (0, 'Passìu, seguro: 12:45-23:30')], 'mas': ('#callejera', 'Los siete puestos')},
 {'id': 'trattoria', 'g': 'comer', 't': 'Una trattoria de las de siempre', 'c': 'Pasta con sardinas, anelletti, involtini', 'dur': '1-2 h', 'f': 'platos/anelletti',
  'x': 'Cocina palermitana sin adornos. Cualquiera de las cuatro vale; la primera es la mejor de la guía.',
  's': [('Ai Cascinari', 'Trattoria Ai Cascinari', 'la de manual', '+39 091 651 9804'), ('Buatta', 'Buatta Cucina Popolana', 'los clásicos, en el centro', '+39 091 322378'), ('Calessino', 'Trattoria Calessino', 'solo a mediodía, junto a Ballarò', '+39 324 956 6811'), ('Pane e Alivi', 'Osteria Pane e Alivi', 'abre el día 1', '+39 091 784 2934')],
  'd': [(1, 'Ai Cascinari, de noche; Pane e Alivi cierra'), (0, 'Ai Cascinari cierra; Buatta da menú de 130 €'), (1, 'Ai Cascinari 12:30-14:30; Pane e Alivi, comida y cena')], 'ojo': 'Reservad, sobre todo para el día 1.'},
 {'id': 'pescado', 'g': 'comer', 't': 'Un homenaje de pescado', 'c': 'Erizos, pez espada, sardinas', 'dur': '2 h', 'f': 'platos/pasta-ricci',
  'x': 'Más caro que una trattoria y merece la pena una vez. Preguntad qué ha entrado ese día y dejaos llevar.',
  's': [('Osteria Mercede', 'Osteria Mercede', 'la carta cambia con el pescado'), ('Corona', 'Corona Trattoria', 'casa familiar'), ('Aja Mola', 'Aja Mola', 'la versión moderna', '+39 091 729 6599')],
  'd': [(1, 'Aja Mola, solo de noche'), (0, 'Corona cierra; Aja Mola da menú de 130 €'), (0, 'Corona cierra; llamad a las otras')], 'ojo': 'Hay que reservar.'},
 {'id': 'cannoli', 'g': 'comer', 't': 'Cata de cannoli', 'c': 'Uno en cada sitio, y votáis', 'dur': '1-2 h', 'f': 'platos/cannolo',
  'x': 'El de I Segreti del Chiostro es enorme y se come en el claustro de un convento. Pedid que os lo rellenen al momento.',
  's': [('I Segreti del Chiostro', 'I Segreti del Chiostro', 'dentro de Santa Caterina'), ('Cannoli & Co.', 'Cannoli & Co.', 'rellenos al momento'), ('Costa', 'Pasticceria Costa', 'junto a los Quattro Canti'), ('Cappello', 'Pasticceria Cappello', 'el mejor en las catas')],
  'd': [(1, 'Cappello cierra los miércoles'), (1, 'Cannoli & Co., 10-21'), (1, 'Cannoli & Co., 10-24')]},
 {'id': 'brioche', 'g': 'comer', 't': 'Brioche con helado', 'c': 'Aquí se desayuna, se merienda y se cena', 'dur': 'media hora', 'f': 'platos/brioche-gelato',
  'x': 'Un bollo abierto y relleno de helado. Pistacho y ricotta son los sabores de aquí.',
  's': [('Cappadonia', 'Cappadonia Gelati', 'el mejor helado de la ciudad'), ('Da Ciccio', 'Gelateria Da Ciccio (Adelfio)', 'popular, detrás de la estación'), ('Bar Marocco', 'Bar Marocco', 'enfrente de la Catedral')],
  'd': [(1, ''), (0, 'mirad Maps'), (0, 'mirad Maps')]},
 {'id': 'copas', 'g': 'comer noche', 't': 'Vinos y Vucciria', 'c': 'Vino siciliano y plaza de noche', 'dur': 'la noche', 'f': 'vucciria',
  'x': 'Un vino tranquilo cerca de casa o directamente a la Vucciria, donde se bebe en la calle entre brasas y música.',
  's': [('Scecco Rampante', 'Scecco Rampante', 'vino de productores pequeños'), ('Taverna Azzurra', 'Taverna Azzurra', 'la taberna de la Vucciria'), ('Dal Barone', 'Dal Barone', 'vino natural en el bordillo')],
  'd': [(1, ''), (0, 'llamad o mirad Maps'), (0, 'llamad o mirad Maps')]},
 {'id': 'palatina', 'g': 'ver', 't': 'La Capilla Palatina', 'c': 'Mosaicos de oro y techo árabe', 'dur': '1 h', 'f': 'palatina',
  'x': 'Si solo entráis en un monumento, que sea este. Los miércoles se ve la capilla, pero no los aposentos reales. Hombros y rodillas cubiertos.',
  's': [('Palacio Real y Capilla Palatina', 'Palacio Real y Capilla Palatina', '15,50 € solo la capilla; 19 € con el palacio')],
  'd': [(1, 'última entrada, 16:30'), (0, 'última entrada, 16:30'), (-1, 'no contéis con ella')], 'web': 'https://www.federicosecondo.org/'},
 {'id': 'tejados', 'g': 'ver pasear', 't': 'Tejados y cúpulas', 'c': 'La Catedral y los Quattro Canti', 'dur': '2-3 h', 'f': 'catedral',
  'x': 'Subid a la azotea de la Catedral, o a las terrazas de Santa Caterina, y bajad andando a la plaza de las cúpulas rojas. Todo está junto.',
  's': [('Tejados de la Catedral', 'Catedral y sus tejados', '7 €'), ('Quattro Canti', 'Quattro Canti y Fontana Pretoria', 'gratis, y mejor de noche'), ('La Martorana', 'La Martorana', 'mosaicos, 4 €'), ('Santa Caterina', 'Santa Caterina: iglesia, claustro y terrazas', 'iglesia, 3 €; terrazas aparte')],
  'd': [(1, ''), (0, 'horario de siempre'), (1, 'Santa Caterina abre; los tejados, sin confirmar')]},
 {'id': 'eremiti', 'g': 'ver', 't': 'Un claustro y una iglesia de mármol', 'c': 'A dos pasos de casa', 'dur': '1 h 30 min', 'f': 'eremiti',
  'x': 'San Giovanni degli Eremiti tiene cinco cúpulas rojas y un jardín tranquilo. Casa Professa es lo contrario: ni un hueco sin mármol de colores.',
  's': [('San Giovanni degli Eremiti', 'San Giovanni degli Eremiti', '8 €'), ('Casa Professa', 'Iglesia del Gesù (Casa Professa)', '2 €')],
  'd': [(1, ''), (0, 'horario de siempre'), (1, 'San Giovanni, de 9 a 13')]},
 {'id': 'kalsa', 'g': 'ver pasear', 't': 'La Kalsa y el Triunfo de la Muerte', 'c': 'Palacios, estuco y un fresco enorme', 'dur': '2-3 h', 'f': 'abatellis',
  'x': 'El fresco del Palazzo Abatellis vale el paseo él solo. Alrededor quedan los oratorios de Serpotta, forrados de figuras de estuco blanco.',
  's': [('Palazzo Abatellis', 'Palazzo Abatellis', '10 €'), ('Oratorios de Serpotta', 'Oratorios de Serpotta: Santa Cita y Rosario', '6 € los dos'), ('Oratorio de San Lorenzo', 'Oratorio de San Lorenzo', '3 €')],
  'd': [(1, ''), (0, 'horario de siempre'), (0, 'Abatellis, 9-13:30 en festivos')]},
 {'id': 'massimo', 'g': 'ver', 't': 'Por dentro del Teatro Massimo', 'c': 'La ópera más grande de Italia', 'dur': '40 min', 'f': 'massimo',
  'x': 'Visita guiada al teatro donde acaba El padrino III. Las escaleras de fuera son gratis.',
  's': [('Teatro Massimo', 'Teatro Massimo', '14 €; menores de 26, 7 €')],
  'd': [(1, '9:30-18'), (0, 'horario de siempre'), (0, 'ese día hay concierto')]},
 {'id': 'pupi', 'g': 'ver', 't': 'Marionetas sicilianas', 'c': 'Caballeros de hojalata que se decapitan', 'dur': '1 h 30 min', 'f': 'pupi',
  'x': 'El teatro de pupi es de aquí. El museo tiene cientos; si hay función, quedaos, que se sigue sin saber italiano.',
  's': [('Museo de las Marionetas', 'Museo de las Marionetas y función de pupi', '5 €; con función, 10 €')],
  'd': [(1, '10-18; función a las 17, confirmadla'), (1, '10-18, sin función'), (-1, 'cierra')]},
 {'id': 'zisa', 'g': 'ver', 't': 'Las momias y el palacio árabe', 'c': 'Para quien le guste lo macabro', 'dur': '2 h', 'f': 'zisa',
  'x': 'Las catacumbas de los Capuchinos guardan miles de momias vestidas; impresiona de verdad. La Zisa, un palacio árabe-normando, queda cerca.',
  's': [('Catacumbas de los Capuchinos', 'Catacumbas de los Capuchinos', '5 €, sin fotos'), ('Castillo de la Zisa', 'Castillo de la Zisa', '8 €')],
  'd': [(1, ''), (0, 'horario de siempre'), (1, 'la Zisa, 9-13; catacumbas, desde las 15')]},
 {'id': 'mar', 'g': 'pasear', 't': 'Bajar al mar', 'c': 'El puerto viejo y el paseo marítimo', 'dur': '1 h', 'f': 'cala',
  'x': 'Corso Vittorio Emanuele abajo se acaba en el agua. Mejor con la última luz: anochece hacia las cinco.',
  's': [('La Cala y Foro Italico', 'La Cala, Porta Felice y Foro Italico', 'gratis, a cualquier hora')],
  'd': [(1, ''), (1, ''), (1, '')]},
 {'id': 'orto', 'g': 'pasear', 't': 'El Jardín Botánico', 'c': 'Un ficus del tamaño de una casa', 'dur': '1 h 30 min', 'f': 'orto',
  'x': 'Un rato de silencio cuando el centro canse. El ficus gigante echa raíces desde las ramas.',
  's': [('Jardín Botánico', 'Jardín Botánico', '8 €')],
  'd': [(1, '9-17'), (0, 'horario de siempre'), (-1, 'cierra')]},
 {'id': 'rai', 'g': 'noche', 't': 'Nochevieja en la plaza', 'c': 'El concierto de la RAI, en directo', 'dur': 'desde las 21', 'f': 'politeama',
  'x': 'L’Anno che verrà, en la plaza del Politeama. Es gratis, pero con entrada. Hay control de acceso y no se ha publicado a qué hora abren: id con tiempo y cenados.',
  's': [('Piazza Ruggero Settimo', None, 'delante del Politeama', '', 'Piazza Ruggero Settimo, Palermo', (38.12478, 13.35599))],
  'd': [(-1, ''), (1, 'solo esta noche'), (-1, '')], 'ojo': 'La vuelta a casa es una media hora andando por Via Maqueda. Los taxis, en Piazza Sturzo.', 'web': 'https://www.vivaticket.com/it/ticket/capodanno-2027-l-anno-che-verra/329595', 'mas': ('#antes', 'Cómo se consigue la entrada')},
 {'id': 'menu', 'g': 'noche comer', 't': 'Nochevieja sentados', 'c': 'Cena larga en vez de plaza', 'dur': 'la noche', 'f': 'comer',
  'x': 'Los dos dan menú de Nochevieja a 130 € por persona, sin vino.',
  's': [('Buatta', 'Buatta Cucina Popolana', 'cocina de siempre', '+39 091 322378'), ('Aja Mola', 'Aja Mola', 'pescado', '+39 091 729 6599')],
  'd': [(-1, ''), (1, 'solo esta noche'), (-1, '')], 'ojo': 'Solo con reserva.', 'web': 'https://ajamolapalermo.it/menu-capodanno-2026/'},
 {'id': 'concierto', 'g': 'noche', 't': 'Concierto de Año Nuevo', 'c': 'Orquesta y coro, el día 1', 'dur': '2 h', 'f': 'canti',
  'x': 'A las 18:30 en el Teatro Massimo, con orquesta y coro. A las 18, la Sinfónica Siciliana en el Politeama. Los dos son de pago.',
  's': [('Teatro Massimo', 'Teatro Massimo', '18:30'), ('Teatro Politeama', None, '18:00', '', 'Teatro Politeama Garibaldi, Palermo', (38.12478, 13.35599))],
  'd': [(-1, ''), (-1, ''), (1, 'solo esa tarde')], 'web': 'https://www.teatromassimo.it/'},
 {'id': 'monreale', 'g': 'fuera ver', 't': 'Monreale', 'c': 'La catedral de los mosaicos', 'dur': 'media jornada', 'f': 'monreale',
  'x': 'Más mosaico dorado que en ningún otro sitio de Sicilia, y un claustro de columnas labradas. Autobús 389 desde Piazza Indipendenza, cerca de casa: unos 35 minutos.',
  's': [('Catedral y claustro de Monreale', 'Monreale: catedral de los mosaicos y claustro', 'claustro, 8 €')],
  'd': [(1, 'cierra de 12:45 a 14'), (0, 'mirad misas y autobús'), (0, 'mirad misas y autobús')]},
 {'id': 'mondello', 'g': 'fuera pasear', 't': 'La playa de Mondello', 'c': 'Mar en invierno y pescado', 'dur': 'media jornada', 'f': 'mondello',
  'x': 'Arena blanca y casi vacía en diciembre. Autobús 806 desde la zona del Politeama.',
  's': [('Playa de Mondello', 'Playa de Mondello', 'autobús, 1,40 €')],
  'd': [(1, ''), (0, 'mirad el autobús de vuelta'), (0, 'mirad el autobús')]},
 {'id': 'cefalu', 'g': 'fuera', 't': 'Cefalù en tren', 'c': 'Pueblo, playa y una roca que se sube', 'dur': 'un día entero', 'f': 'cefalu',
  'x': 'La excursión más fácil. Os come uno de los tres días, así que solo si os apetece salir de la ciudad.',
  's': [('Cefalù', 'Cefalù', 'tren, 7,10 € por trayecto')],
  'd': [(1, ''), (0, 'mirad el tren de vuelta'), (0, 'mirad los trenes')]},
]
# Lo que pide reserva, por si les apetece. (id, título, texto, [(etiqueta, enlace)])
ANTES = [
 ('rai', 'Nochevieja en la plaza', 'Entrada gratis, <b>solo el lunes 28 de diciembre de 15:00 a 20:00</b>. Dos por persona. Cread antes la cuenta.', [('Vivaticket', 'https://www.vivaticket.com/it/ticket/capodanno-2027-l-anno-che-verra/329595')]),
 ('menu', 'Nochevieja sentados', 'Buatta, menú de 130 € por persona. Aja Mola da otro igual de precio.', [('Llamar', 'tel:+39091322378')]),
 ('cascinari', 'Comer en Ai Cascinari el día 1', 'De 12:30 a 14:30. Llamad antes del 31, que ese día cierra.', [('Llamar', 'tel:+390916519804')]),
 ('alivi', 'Cenar en Pane e Alivi el día 1', 'De 19 a 23:30, y también da comidas.', [('Llamar', 'tel:+390917842934')]),
 ('palatina', 'La Capilla Palatina', 'El miércoles 30 es el día más seguro.', [('Web oficial', 'https://www.federicosecondo.org/')]),
 ('concierto', 'Concierto de Año Nuevo', 'El día 1 a las 18:30, en el Teatro Massimo.', [('Entradas', 'https://www.teatromassimo.it/')]),
]
# Qué abre el 31 y el 1. (nombre, ref de ficha o búsqueda, texto 31, seguro, texto 1, seguro)
#   seguro: 1 = horario de fiesta publicado · 0 = horario de siempre, sin confirmar · -1 = cierra
ABRE_COMER = [
 ('Trattoria Ai Cascinari', 'Trattoria Ai Cascinari', 'cerrado', -1, '12:30-14:30', 1),
 ('Osteria Pane e Alivi', 'Osteria Pane e Alivi', '19-23', 0, '13-15:30 / 19-23:30', 1),
 ('Osteria Alivàru', 'Osteria Alivàru', 'cerrado', -1, '13-16', 1),
 ('Cannoli & Co.', 'Cannoli & Co.', '10-21', 1, '10-24', 1),
 ('Bisso Bistrot', 'Bisso Bistrot, Via Maqueda 172A', '9-18', 1, 'hasta las 23', 1),
 ('Osteria dei Vespri', 'Osteria dei Vespri, Palermo', '12:30-14:30 / 19-22:30', 1, '12:30-14:30 / 19-22:30', 1),
 ('Osteria Salutami a’ Nonna', 'Osteria Salutami a Nonna, Piazza Conte Federico 24', '12-15:30', 1, '12-15:30', 1),
 ('Isgrò al Capo', 'Isgrò al Capo, Via Mura di Porta Carini 68', '12:30-15 / 19:30-22', 1, '12:30-15', 1),
 ('L’Ottava Nota', "L'Ottava Nota, Via Butera 55", '19:30-23', 1, '12:30-15', 1),
 ('Osteria Maqueda', 'Osteria Maqueda, Via Maqueda 345', '12-24', 1, '12-24', 1),
 ('Passìu, comida callejera', 'Passìu, Via Bandiera 39', '12:45-23', 1, '12:45-23:30', 1),
 ('Buatta', 'Buatta Cucina Popolana', 'cena con menú, 130 €', 1, '12-24', 0),
 ('Aja Mola', 'Aja Mola', 'cena con menú, 130 €', 1, '12:30-15 / 19:30-23:30', 0),
 ('Forno Pietro Marino', 'Forno Storico Pietro Marino', '7:30-20', 0, '7:30-20', 0),
 ('Porta Carbone', "Pani ca' Meusa Porta Carbone", '8-23', 0, '8-23', 0),
 ('Cappadonia', 'Cappadonia Gelati', '10-23', 0, '10-23', 0),
 ('Pasticceria Costa', 'Pasticceria Costa', '8:30-23:30', 0, '8:30-24', 0),
 ('I Segreti del Chiostro', 'I Segreti del Chiostro', '10-17:30', 0, '10-17:30', 0),
 ('Trattoria Calessino', 'Trattoria Calessino', '11-16:30', 0, 'cerrado', -1),
 ('Corona Trattoria', 'Corona Trattoria', 'cerrado', -1, 'cerrado', -1),
]
ABRE_VER = [
 ('San Giovanni degli Eremiti', 'San Giovanni degli Eremiti', '9-19', 0, '9-13', 1),
 ('Castillo de la Zisa', 'Castello della Zisa, Palermo', '9-18:30', 0, '9-13', 1),
 ('Catacumbas de los Capuchinos', 'Catacumbas de los Capuchinos', '9-12:10 y desde las 15', 0, 'abre; id a las 15', 1),
 ('Santa Caterina y sus terrazas', 'Santa Caterina: iglesia, claustro y terrazas', '9-17', 0, 'abre', 1),
 ('Palazzo Abatellis', 'Palazzo Abatellis', '9-19', 0, '9-13:30 en festivos', 0),
 ('Teatro Massimo, visita', 'Teatro Massimo', '9:30-18', 0, '9:30-18', 0),
 ('Catedral y tejados', 'Catedral y sus tejados', '9:30-17', 0, 'misas; tejados, sin confirmar', 0),
 ('Capilla Palatina', 'Palacio Real y Capilla Palatina', '8:30-16:30', 0, 'no contéis con ella', -1),
 ('Museo de las Marionetas', 'Museo de las Marionetas y función de pupi', '10-18, sin función', 1, 'cerrado', -1),
 ('Jardín Botánico', 'Jardín Botánico', '9-17', 0, 'cerrado', -1),
]
# lo mismo, para el «¿Qué tengo cerca?»: solo lo publicado de verdad
FESTIVO_GPS = {
 'Trattoria Ai Cascinari': ('', '12:30-14:30'), 'Osteria Pane e Alivi': (None, '13-15:30 / 19-23:30'), 'Osteria Alivàru': ('', '13-16'),
 'Cannoli & Co.': ('10-21', '10-24'), 'Corona Trattoria': ('', ''), 'Trattoria Calessino': (None, ''),
 'San Giovanni degli Eremiti': (None, '9-13'), 'Jardín Botánico': (None, ''), 'Museo de las Marionetas y función de pupi': ('10-18', ''), 'Palacio Real y Capilla Palatina': (None, ''),
}
FOTO_PODIO = ['anelletti', 'pasta-ricci', 'sfincione', 'cannolo', 'brioche-gelato', 'cassata', 'vino-natural']
