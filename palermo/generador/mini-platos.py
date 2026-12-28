# Hojas de contacto rápidas de los platos, con miniaturas de 330 px y varios platos por hoja.
import json, os, re, subprocess, textwrap, time
from PIL import Image, ImageDraw, ImageFont
D = 'generador/datos-fuente/'
d = json.load(open(D + 'fotos-platos.json')); f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 12)
c = []
for k, v in d.items():
    for n, x in enumerate(v[:10 if k not in ('cafe', 'spritz', 'zibibbo') else 14]):
        r = D + 'mini/%s-%d.jpg' % (k, n); g = D + 'cand/%s-%d.jpg' % (k, n)
        if not os.path.exists(r):
            if os.path.exists(g) and os.path.getsize(g) > 9000: r = g
            else:
                u = re.sub(r'/\d+px-', '/330px-', x['url'])
                for i in range(3):
                    subprocess.run(['curl', '-sL', '-A', 'guia-viaje/1.0', '--max-time', '30', '-o', r, u])
                    try: Image.open(r).verify(); break
                    except Exception: time.sleep(4)
        try: im = Image.open(r).convert('RGB')
        except Exception: print('no', k, n); os.path.exists(r) and 'mini' in r and os.remove(r); continue
        im.thumbnail((210, 160)); c.append((k, n, im, x['t'][5:]))
for h in range(0, len(c), 42):
    im = Image.new('RGB', (6*215, 7*205), 'white'); dr = ImageDraw.Draw(im)
    for i, (k, n, m, t) in enumerate(c[h:h+42]):
        x, y = i % 6*215, i//6*205; im.paste(m, (x, y)); dr.text((x+2, y+162), '%s [%d]\n%s' % (k, n, t[:32]), fill='black', font=f)
    im.save(D + 'hojas/platos-%d.jpg' % (h//42)); print(h//42)
