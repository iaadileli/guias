# Encargo común (guía de Palermo, 28-dic-2026)

Guía web en español para dos amigos adultos que van a Palermo. **La comida es lo principal.** Se alojan en
Via Albergheria (barrio Albergheria/Ballarò, 38.1100, 13.3583). NO hay fechas de viaje: horarios de lunes a domingo.
Tono: cercano, de «vosotros», castellano de España, frases concretas (nada de «una experiencia inolvidable»).

## Reglas
- NO INVENTAR. Lo que no se confirme se deja en "" y se dice en `notas`. Cada ficha con sus URL en `fuentes`.
- Comprobar que el sitio SIGUE ABIERTO en 2026 (reseñas o noticias recientes, web, Instagram). Si hay duda, `verificado: false` y explicarlo en `notas`. En Palermo cierran y se mudan muchos.
- Contrastar cruzando fuentes: Gambero Rosso, Guía Michelin (Bib Gourmand), Slow Food / Osterie d'Italia, Dissapore, Puntarella Rossa, Cronache di Gusto, Palermo Today, Balarm, Eater, reseñas recientes. Evitar trampas para turistas.
- `../osm-palermo.txt` (una línea JSON por local, úsalo con grep) tiene 1.331 locales de OpenStreetMap con lat/lon, calle y a veces horario: saca de ahí las coordenadas. Si no está, lat/lon null (no preguntes a Nominatim, lo hago yo).
- `zona`: exactamente uno de: ballaro (Albergheria, Ballarò, Palacio Real, Corso Tukory, estación) · kalsa (Kalsa, Vucciria, Piazza Marina, La Cala) · capo (Il Capo, Catedral, Teatro Massimo, Quattro Canti) · politeama (Politeama, Libertà, Borgo Vecchio, Via Dante, Zisa, Notarbartolo) · mondello (Mondello, Sferracavallo, Arenella, Addaura, costa) · excursiones
- `horario`: UNA cadena con este formato exacto: `lun cerrado · mar 12:30-15 / 19:30-23 · mié … · jue … · vie … · sáb … · dom …` (los siete días). Si no hay horario fiable: "".
- `precio`: € (menos de 15 € por persona), €€ (15-35), €€€ (más de 35). `precio_txt`: precios concretos con fuente si los hay.
- `nota`: 3 imprescindible, 2 muy bueno, 1 correcto o plan B. Sé exigente: como mucho un tercio con 3.
- `prueba`: lista con las claves de lo que se va a probar allí, SOLO si consta que lo hacen bien. Claves:
  arancina, pane-panelle, sfincione, pane-meusa, stigghiola, frittola, quarume, polpo, pane-cunzatu, rascature,
  pasta-sarde, pasta-norma, pasta-ricci, anelletti, bucatini-broccoli, sarde-beccafico, caponata, involtini, busiate, pesce-spada, gambero-rosso, parmigiana, cous-cous,
  cannolo, cassata, brioche-gelato, granita, frutta-martorana, iris, setteveli, cartoccio, sfincia, gelo-mellone, cassatella, biancomangiare,
  marsala, vino-natural, spritz, zibibbo, cafe

## Campos de cada ficha (comer, calle, dulce, tiendas)
{"nombre","tipo","zona","direccion" (calle y número, Palermo),"lat","lon","que_es" (1-2 frases),"por_que" (1 frase),"que_pedir","prueba":[],"precio","precio_txt","horario","reservar","web","nota","verificado":true/false,"abierto_2026":"en qué te basas","notas","fuentes":[]}

Escribe tu JSON (una lista válida; compruébalo con python3 -m json.tool) en la carpeta donde está este fichero y devuelve solo: cuántas fichas, las dudas importantes, y los cierres o mudanzas que hayas descubierto.
