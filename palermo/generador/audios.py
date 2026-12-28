#!/usr/bin/env python3
"""Audios de Palermo: generador/guiones/*.txt -> audio/*.mp3 + audio/catalogo.js (edge-tts, voz AlvaroNeural).
Los nombres italianos van en el guion como suenan. Solo rehace los guiones tocados.
Si se rehace un audio ya publicado, subir AUDIO en sw.js y en plantilla/3-scripts.html."""
import json, os, subprocess, time
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIOS = [  # id, título, para qué, sitio, foto
    ('1-historia-palermo', 'Historia de Palermo', 'De los fenicios a hoy', 'avion', 'canti'),
    ('2-historia-comida', 'Historia de su comida', 'De dónde sale lo que vais a probar', 'avion', 'platos/arancina'),
    ('3-monreale-catedral', 'La catedral de Monreale', 'Para escuchar allí, mirando arriba', 'monreale', 'monreale-dentro'),
    ('4-monreale-pueblo', 'Monreale, el pueblo', 'Lo que hay alrededor de la catedral', 'monreale', 'monreale-abside')]
os.makedirs('audio', exist_ok=True); sal = []
for i, t, d, s, f in AUDIOS:
    g, m = 'generador/guiones/%s.txt' % i, 'audio/%s.mp3' % i
    if not os.path.exists(m) or os.path.getmtime(g) > os.path.getmtime(m):
        for n in range(6):  # el servicio falla a ratos
            try:
                r = subprocess.run(['edge-tts', '--voice', 'es-ES-AlvaroNeural', '--rate=-5%', '--file', g, '--write-media', m + '.tmp'], stderr=subprocess.DEVNULL, timeout=420)
                if r.returncode == 0: break
            except subprocess.TimeoutExpired: pass
            print('  reintento', i, flush=True); time.sleep(30)
        else: raise SystemExit('sin voz: ' + i)
        assert os.path.getsize(m + '.tmp') > 500000; os.replace(m + '.tmp', m)
    seg = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', m]))
    assert 240 <= seg <= 480, (i, seg)
    sal.append(dict(id=i, t=t, x=d, s=s, f=f, d=round(seg), mb=round(os.path.getsize(m) / 1e6, 1))); print(i, '%d:%02d' % divmod(round(seg), 60), sal[-1]['mb'], 'MB')
open('audio/catalogo.js', 'w').write('const AUDIOS=' + json.dumps(sal, ensure_ascii=False, separators=(',', ':')) + ';\n')
