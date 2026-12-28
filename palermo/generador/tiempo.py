#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""El tiempo en Palermo: los próximos siete días (el JS los refresca al abrir la web) y la
media real de cada mes en 2016-2025 (archivo de Open-Meteo), porque la guía no lleva fechas."""
import collections, datetime, json, os, statistics, urllib.request
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT, LON, TZ = 38.1157, 13.3615, 'Europe%2FRome'
CIELO = {0:('☀️','despejado'), 1:('🌤️','casi despejado'), 2:('⛅','nubes y claros'), 3:('☁️','nublado'),
         45:('🌫️','niebla'), 48:('🌫️','niebla helada'),
         51:('🌦️','llovizna'), 53:('🌦️','llovizna'), 55:('🌧️','llovizna fuerte'),
         56:('🌧️','llovizna helada'), 57:('🌧️','llovizna helada'),
         61:('🌦️','lluvia floja'), 63:('🌧️','lluvia'), 65:('🌧️','lluvia fuerte'),
         66:('🌧️','lluvia helada'), 67:('🌧️','lluvia helada'),
         71:('🌨️','nieve'), 73:('🌨️','nieve'), 75:('🌨️','nieve fuerte'), 77:('🌨️','granizo menudo'),
         80:('🌦️','chubascos'), 81:('🌧️','chubascos'), 82:('🌧️','chubascos fuertes'),
         85:('🌨️','chubascos de nieve'), 86:('🌨️','chubascos de nieve'),
         95:('⛈️','tormenta'), 96:('⛈️','tormenta con granizo'), 99:('⛈️','tormenta con granizo')}
SEMANA = ['lunes','martes','miércoles','jueves','viernes','sábado','domingo']
MESES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto',
         'septiembre','octubre','noviembre','diciembre']

def pide(url): return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'guia-viaje/1.0'}), timeout=60))
d = pide('https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&daily=weather_code,temperature_2m_max,temperature_2m_min,'
         'precipitation_probability_max,wind_speed_10m_max&timezone=%s&forecast_days=7' % (LAT, LON, TZ))['daily']
filas = []
for i, f in enumerate(d['time']):
    x = datetime.date.fromisoformat(f); e, t = CIELO.get(d['weather_code'][i], ('🌡️', 'variable')); ll = d['precipitation_probability_max'][i] or 0
    filas.append('    <div class="t-dia%s" data-t="%s"><div class="t-cuando"><b>%s %d</b><span>de %s</span></div><div class="t-icono" aria-hidden="true">%s</div>'
      '<div class="t-cielo">%s</div><div class="t-grados"><b>%d°</b><span>%d°</span></div><div class="t-lluvia">💧 %d%%</div><div class="t-viento">💨 %d km/h</div></div>'
      % (' mojado' if ll >= 50 else '', f, SEMANA[x.weekday()], x.day, MESES[x.month-1], e, t, round(d['temperature_2m_max'][i]), round(d['temperature_2m_min'][i]), ll, round(d['wind_speed_10m_max'][i])))
a = pide('https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s&start_date=2016-01-01&end_date=2025-12-31'
         '&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=%s' % (LAT, LON, TZ))['daily']
mx, mn, ll = (collections.defaultdict(list) for _ in range(3))
for f, u, v, p in zip(a['time'], a['temperature_2m_max'], a['temperature_2m_min'], a['precipitation_sum']):
    if u is None: continue
    m = int(f[5:7]); mx[m].append(u); mn[m].append(v); ll[m].append((p or 0) >= 1)
meses = ''.join('<tr><td><b>%s</b></td><td>%d°</td><td>%d°</td><td>%d</td></tr>\n' % (MESES[m-1], round(statistics.mean(mx[m])), round(statistics.mean(mn[m])), round(sum(ll[m]) / 10)) for m in range(1, 13))
hoy = datetime.date.today()
open('generador/plantilla/d0-tiempo.html', 'w').write('''
<section id="tiempo" class="etapa-sec">
  <div class="kicker">Qué meter en la maleta</div>
  <h2>El tiempo</h2>
  <p class="intro">Los próximos siete días en Palermo. Se actualiza al abrir la guía.</p>
  <div class="tiempo-rejilla" id="tiempoRejilla">
%s
  </div>
  <div class="t-pie sans"><span id="tiempoSello">Predicción del %d de %s</span></div>
  <details class="bcard-plega"><summary>Cómo es cada mes</summary>
    <div class="tabla-wrap"><table class="hoteles"><thead><tr><th>Mes</th><th>Máxima</th><th>Mínima</th><th>Días de lluvia</th></tr></thead><tbody>
%s</tbody></table></div>
    <p class="presu-nota">Media real de 2016 a 2025 (Open-Meteo). Día de lluvia: 1 mm o más.</p>
  </details>
</section>
''' % ('\n'.join(filas), hoy.day, MESES[hoy.month-1], meses))
print('d0-tiempo.html ·', len(filas), 'días')
print(meses)
