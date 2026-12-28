# Palermo — cómo está hecha y qué falta

**Estado (28-dic-2026):** publicada en https://iaadileli.github.io/palermo/
Para Antonio y Álvaro. Sin fechas de viaje: los horarios van de lunes a domingo.

## Montar
1. `generador/datos-fuente/investigacion/*.json` — datos con fuentes y `verificado`.
2. `generador/curado.py` — decisiones: quién sale fuera, avisos, podio, imprescindibles, orden de planes.
3. `.venv/bin/python generador/construir.py` → `montar.py` → `recursos-sw.py`.
4. `node generador/revisar.mjs`, `node generador/probar-cerca.mjs`, `node generador/capturas.mjs` (y MIRAR las capturas).
5. Subir el nombre de la caché en `sw.js` en cada publicación.

## Decisiones
- **28-dic (v10), audios**: cuatro de unos 6 min (historia de Palermo, historia de su comida, catedral de Monreale, el pueblo), en Info › Escuchar, en la portada y en el plan de Monreale. Guiones en `generador/guiones/` (nombres italianos escritos como suenan), voz y catálogo con `python3 generador/audios.py`. Revisados por dos revisiones independientes; las leyendas se cuentan como leyendas. Se guardan en un cajón propio (`palermoaudio-1`): ojo: buscar en la caché siempre con `ignoreVary` (GitHub manda `Vary` y sin eso no sonaban sin conexión); si se rehace un audio, subir ese número en `sw.js` y en `js-reproductor.html`. Sin confirmar: si las luces de la catedral siguen con monedas y si el Belvedere está abierto entero (el audio lo advierte).
- **28-dic**: título «Nochevieja en Palermo» y debajo, en fino, «Para Antonio y Álvaro» (así lo pidió; nada más en la portada).
- **28-dic (v6)**: mini guía de uso (`js-guia.html`, `css-guia.html`), versión mínima del modo guía de la web de cocina: cinco pasos, una frase cada uno, web en negativo. Pedida «muy pequeña, muy general»: no ampliarla. Fotos de platos por Flickr con `platos-dic28.py`.
- **28-dic, PLANES SUELTOS (v5), petición expresa**: «no quiero que les guíes el viaje, sino que les des planes», como la guía de Londres. Fuera los tres días con horas y sus mapas; 23 planes en `PLANES_SUELTOS` de `curado.py`, sin orden ni horario, con filtro por tipo y por día en que se puede, y corazón «Nos apetece». No volver a poner itinerarios. Las notas de abajo sobre «días» y paradas quedan anuladas.
- **28-dic, segunda vuelta de diseño**: mapa numerado de cada día (`mapadia.py`), minutos andando entre paradas, tres paradas grandes con foto por día (`'gr': 1`) y el resto en texto, iconos SVG en vez de emojis, «Antes de ir» enseña lo siguiente por reservar. Estilos en `css-diseno2.html`. Sin foto queda solo rascature (en Commons y Flickr no hay ninguna libre).
- **28-dic, tercera versión, con fechas (30-dic a 1-ene)**: diseño cobalto y limón (`css-diseno.html`, Fraunces en `img/`), barra de cinco con GPS en el centro, «Ahora toca» en Inicio según la hora de Palermo (probar con `?hoy=2026-12-31T19:00`), `DIAS_PLAN` por paradas con hora, `ANTES` (reservas), `ABRE_COMER`/`ABRE_VER` y `FESTIVO_GPS` (qué abre el 31 y el 1) en `curado.py`. WebKit de Playwright se cuelga en este Mac: Safari, sin probar.
- **28-dic, rehecha por secciones** (la primera versión era una tira de fichas y no gustó): barra Inicio/Días/Comer/Probar/Ver/Info, solo se ve una sección a la vez (`js-secciones.html`, `css-secciones.html`), días contados en `curado.py` (`DIAS_PLAN`), sitios plegados con filtro por tipo y barrio.
- En la web pone «Via Albergheria», sin el número: es pública.
- Lo no confirmado lleva ⚠ en su ficha; heladerías cerradas por temporada, también.
- Horarios de los planes: los de invierno. En verano muchos se alargan.

## Pendiente
- Si hay fechas: ajustar horarios de temporada, tiempo y avisos (obras del tren hasta el 17-ene-2027, tarifa AMAT hasta el 10-ene-2027).
- Sin confirmar por teléfono: los locales con ⚠.
