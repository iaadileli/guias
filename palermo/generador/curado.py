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
DIAS_PLAN = [
 {'fecha': '2026-12-30', 'n': '30', 'mes': 'dic', 'sem': 'Miércoles', 'tit': 'Vuestro barrio y los mosaicos de oro', 'corto': 'Ballarò, la Capilla Palatina y cena siciliana',
  'foto': 'ballaro', 'entrada': 'Un miércoles normal, con todo abierto: es el día del mercado. Si llegáis por la tarde, empezad por la Capilla, que cierra la puerta a las 16:30.',
  'paradas': [
   {'h': '10:00', 't': 'Sfincione para desayunar', 'ref': 'Forno Storico Pietro Marino', 'x': 'En vuestra calle, en el número 10. Una porción caliente: masa gruesa, tomate, cebolla y anchoa.', 'f': 'platos/sfincione', 'k': 'comer'},
   {'h': '10:30', 't': 'Mercado de Ballarò', 'ref': 'Mercado de Ballarò', 'x': 'Cruzadlo despacio y picad algo frito: panelle, crocchè. Preguntad el precio antes de que lo preparen.', 'f': 'ballaro', 'k': 'comer', 'gr': 1},
   {'h': '12:00', 't': 'Casa Professa', 'ref': 'Iglesia del Gesù (Casa Professa)', 'x': 'Una iglesia forrada de mármoles de colores, al lado del mercado. Media hora.', 'k': 'ver'},
   {'h': '13:00', 't': 'Comida en Calessino', 'ref': 'Trattoria Calessino', 'x': 'De mediodía y sin ceremonia. Calamar a la plancha o la pasta del día. El viernes cierra, así que es hoy.', 'f': 'platos/caponata', 'k': 'comer', 'tel': '+39 324 956 6811'},
   {'h': '15:00', 't': 'Capilla Palatina', 'ref': 'Palacio Real y Capilla Palatina', 'x': 'Lo más impresionante de Palermo: mosaicos dorados y techo árabe. Los miércoles no se ven los aposentos reales, solo la capilla.', 'f': 'palatina', 'gr': 1, 'k': 'ver', 'ojo': 'Última entrada a las 16:30. Hombros y rodillas cubiertos.'},
   {'h': '18:30', 't': 'Una copa en Scecco Rampante', 'ref': 'Scecco Rampante', 'x': 'Vino de productores sicilianos pequeños, a un paseo de casa.', 'f': 'platos/vino-natural', 'k': 'comer'},
   {'h': '20:30', 't': 'Cena en Buatta', 'ref': 'Buatta Cucina Popolana', 'x': 'Los clásicos de aquí, sentados: bucatini con sardinas e hinojo, anelletti, sarde a beccafico.', 'f': 'platos/anelletti', 'gr': 1, 'k': 'comer', 'tel': '+39 091 322378', 'ojo': 'Reservad.'}],
  },
 {'fecha': '2026-12-31', 'n': '31', 'mes': 'dic', 'sem': 'Jueves', 'tit': 'Mercado, tejados y Nochevieja en la plaza', 'corto': 'El Capo, la Catedral y el concierto de la RAI',
  'foto': 'politeama', 'entrada': 'Mañana de mercado y vistas, siesta, y a la calle. Hoy muchos sitios cierran antes: no dejéis la comida para tarde.',
  'paradas': [
   {'h': '9:00', 't': 'Mercado del Capo', 'ref': 'Mercado del Capo', 'x': 'Pescado, verdura y fritos recién hechos. Id pronto: a mediodía recogen, y en Nochevieja quizá antes.', 'f': 'pescado-capo', 'gr': 1, 'k': 'comer'},
   {'h': '10:30', 't': 'Tejados de la Catedral', 'ref': 'Catedral y sus tejados', 'x': 'Se sube a la azotea y se ve la ciudad entera. La entrada de solo tejados cuesta 7 €.', 'f': 'catedral', 'k': 'ver', 'gr': 1},
   {'h': '11:45', 't': 'Quattro Canti y las cúpulas rojas', 'ref': 'La Martorana', 'x': 'El cruce barroco, la fuente Pretoria, los mosaicos de la Martorana y San Cataldo. Está todo junto.', 'f': 'cupulas', 'k': 'ver'},
   {'h': '13:00', 't': 'Comida en Bisso Bistrot', 'ref': None, 'q': 'Bisso Bistrot, Via Maqueda 172A, Palermo', 'c': (38.11579, 13.36131), 'x': 'En los mismos Quattro Canti. Hoy cierra a las 18, así que solo vale para comer.', 'f': 'canti', 'k': 'comer', 'tel': '+39 328 131 4595', 'sello': 'Horario de fiesta publicado'},
   {'h': '15:00', 't': 'Cannolo en un convento', 'ref': 'I Segreti del Chiostro', 'x': 'La dulcería del monasterio de Santa Caterina. El cannolo es enorme: uno para los dos, en el claustro.', 'f': 'platos/cannolo', 'gr': 1, 'k': 'comer'},
   {'h': '18:00', 't': 'Cenar algo pronto', 'ref': None, 'q': 'Passìu, Via Bandiera 39, Palermo', 'c': (38.11850, 13.36117), 'x': 'Passìu, comida callejera hasta las 23, os queda de camino. En la plaza ya no se cena.', 'f': 'platos/arancina', 'k': 'comer', 'tel': '+39 338 302 2335', 'sello': 'Horario de fiesta publicado'},
   {'h': '19:30', 't': 'L’Anno che verrà, en el Politeama', 'ref': None, 'q': 'Piazza Ruggero Settimo, Palermo', 'c': (38.12478, 13.35599), 'x': 'La Nochevieja de la RAI, en directo desde las 21 en la plaza. Id con tiempo: hay control en las entradas y no se ha publicado a qué hora abren.', 'f': 'politeama', 'k': 'ver', 'ojo': 'Es gratis, pero hace falta entrada con código QR.'}],
  'extra': """<div class="dos-planes"><div><h4>¿Os quedáis sin entrada?</h4><p>Cenad sentados. <b>Buatta</b> y <b>Aja Mola</b> dan menú de Nochevieja a 130 € por persona, sin vino. Reservad ya.</p><div class="s-bot"><a href="tel:+39091322378">Buatta</a><a href="tel:+390917296599">Aja Mola</a><a href="https://ajamolapalermo.it/menu-capodanno-2026/" target="_blank" rel="noopener">Ver el menú</a></div></div>
    <div><h4>Volver a casa</h4><p>Andando, una media hora por Via Maqueda, casi todo recto. Al llegar a Ballarò, por las calles con luz. La parada de tren Politeama está cerrada hasta el día 1 a las 9, y los taxis se cogen en Piazza Sturzo.</p></div></div>"""},
 {'fecha': '2027-01-01', 'n': '1', 'mes': 'ene', 'sem': 'Viernes', 'tit': 'Año Nuevo sin prisa', 'corto': 'Un claustro, comida de trattoria y el mar',
  'foto': 'cala', 'entrada': 'Abre poco, pero lo bueno está cerca de casa. Lo único que no podéis improvisar hoy es la comida: reservadla ya.',
  'paradas': [
   {'h': '10:00', 't': 'Desayuno dulce', 'ref': 'Cannoli & Co.', 'x': 'Cannoli rellenos al momento en Via Maqueda. Hoy tiene puesto que abre de 10 a 24.', 'f': 'platos/cannolo', 'k': 'comer', 'sello': 'Horario de fiesta publicado'},
   {'h': '11:15', 't': 'San Giovanni degli Eremiti', 'ref': 'San Giovanni degli Eremiti', 'x': 'Cinco cúpulas rojas y un claustro con jardín, a dos pasos de casa.', 'k': 'ver', 'sello': 'Abre de 9 a 13'},
   {'h': '12:45', 't': 'Comida en Ai Cascinari', 'ref': 'Trattoria Ai Cascinari', 'x': 'La mejor trattoria de la guía, y hoy da comidas de 12:30 a 14:30. Bucatini con sardinas e involtini de pez espada.', 'f': 'platos/pasta-sarde', 'gr': 1, 'k': 'comer', 'tel': '+39 091 651 9804', 'sello': 'Horario de fiesta publicado', 'ojo': 'Llamad antes del 31, que ese día cierra.'},
   {'h': '15:30', 't': 'Paseo junto al mar', 'ref': 'La Cala, Porta Felice y Foro Italico', 'x': 'El puerto viejo y el paseo marítimo con la última luz. Anochece hacia las cinco.', 'f': 'cala', 'k': 'ver'},
   {'h': '18:00', 't': 'Brioche con helado', 'ref': 'Cappadonia Gelati', 'x': 'El mejor helado de la ciudad. Sin horario de fiesta publicado: miradlo en Maps antes de ir.', 'f': 'platos/brioche-gelato', 'gr': 1, 'k': 'comer'},
   {'h': '20:00', 't': 'Cena en Pane e Alivi', 'ref': 'Osteria Pane e Alivi', 'x': 'Hoy abre de 19 a 23:30. Si está lleno, Bisso Bistrot da cenas hasta las 23.', 'f': 'platos/busiate', 'k': 'comer', 'tel': '+39 091 784 2934', 'sello': 'Horario de fiesta publicado'}],
  'extra': """<div class="dos-planes"><div><h4>Si os va lo macabro</h4><p>Las <b>Catacumbas de los Capuchinos</b>, con miles de momias vestidas, abren hoy desde las 15. Quedan a unos 20 minutos de Ai Cascinari, hacia el lado contrario del mar: o una cosa o la otra, o taxi.</p></div><div><h4>Concierto de Año Nuevo</h4><p>A las 18:30 en el <b>Teatro Massimo</b>, con orquesta y coro. Y a las 18, la Sinfónica Siciliana en el Politeama. Los dos son de pago.</p><div class="s-bot"><a href="https://www.teatromassimo.it/" target="_blank" rel="noopener">Entradas del Massimo</a></div></div>
    <div><h4>Lo que se come hoy</h4><p><b>Lasagne cacate</b>, con ragú y ricotta: el plato de Año Nuevo en Palermo. De estas fechas son también el <b>buccellato</b>, un roscón relleno de higo, y las lentejas de medianoche.</p></div></div>"""},
]
# Antes de ir: lo que se reserva. (id, título, texto, [(etiqueta, enlace)])
ANTES = [
 ('rai', 'Entradas para Nochevieja', 'Gratis, <b>solo el lunes 28 de diciembre de 15:00 a 20:00</b>. Dos por persona. Cread antes la cuenta.', [('Vivaticket', 'https://www.vivaticket.com/it/ticket/capodanno-2027-l-anno-che-verra/329595')]),
 ('cascinari', 'Comida del día 1: Ai Cascinari', 'De 12:30 a 14:30. Lo más urgente después de las entradas.', [('Llamar', 'tel:+390916519804')]),
 ('buatta', 'Cena del 30: Buatta', 'O la del 31, si no conseguís entrada.', [('Llamar', 'tel:+39091322378')]),
 ('alivi', 'Cena del 1: Pane e Alivi', 'Abre de 19 a 23:30.', [('Llamar', 'tel:+390917842934')]),
 ('palatina', 'Entrada de la Capilla Palatina', 'Para el miércoles 30 por la tarde.', [('Web oficial', 'https://www.federicosecondo.org/')]),
 ('movil', 'Guardar la guía en el móvil', 'Funciona sin datos, con el GPS incluido.', [('Guardar', '#offline')]),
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
