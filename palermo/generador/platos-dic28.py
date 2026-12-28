#!/usr/bin/env python3
"""Registra las fotos de platos encontradas en Flickr y Commons el 28-dic-2026 (python platos-dic28.py <carpeta con las originales>).
`parecida` = el plato es ese, pero no está hecho en Palermo: la ficha lo dice."""
import json, os, sys
from PIL import Image, ImageOps, ImageEnhance
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = sys.argv[1] + '/'
F = {  # clave: (caja izq, arr, der, aba en fracción, brillo, alt, título, licencia, autor, página, parecida)
 'quarume': ((.0, .05, 1, 1), 1, 'Un quarumaro de Palermo saca la casquería humeante de la olla', 'Quarumi', 'CC BY-NC-SA 2.0', 'Giuseppe Romano', 'https://www.flickr.com/photos/samp60/5187307372/', False),
 'pesce-spada': ((.02, 0, .98, 1), 1, 'Rodaja de pez espada dorada con hierbas, ajo y limón', 'Swordfish', 'CC BY-SA 2.0', 'Dana L. Brown', 'https://www.flickr.com/photos/danalbrown/48938287266/', True),
 'setteveli': ((.34, .12, 1, .92), 1.5, 'Porción de tarta setteveli, con capas de chocolate y crema', 'Dolci.Ombre', 'CC BY-NC-SA 2.0', 'Francesco (merosss)', 'https://www.flickr.com/photos/merosss/5803516395/', True),
 'bucatini-broccoli': ((0, .12, 1, .72), 1.03, 'Pasta larga con coliflor, anchoa y pan rallado tostado', 'Spaghetti with Cauliflower and Anchovy Breadcrumbs', 'CC BY 2.0', 'Beck', 'https://www.flickr.com/photos/beckayork/6240477142/', True),
 'involtini': ((.02, .2, 1, 1), 1, 'Rollitos de ternera empanados y dorados', 'Veal involtini-01.jpg', 'CC BY 2.0', 'angusf', 'https://commons.wikimedia.org/wiki/File:Veal_involtini-01.jpg', True),
}
R = 'generador/datos-fuente/creditos-platos.json'; c = json.load(open(R))
for k, (b, br, alt, tit, lic, aut, pag, par) in F.items():
    f = next(f for f in (T + 'y-%s.jpg' % k, T + 'z-%s.jpg' % k) if os.path.exists(f) and os.path.getsize(f) > 20000)
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); w, h = im.size
    im = ImageOps.fit(im.crop((round(b[0]*w), round(b[1]*h), round(b[2]*w), round(b[3]*h))), (800, 600), Image.LANCZOS)
    ImageEnhance.Brightness(im).enhance(br).save('img/platos/%s.jpg' % k, quality=82, optimize=True, progressive=True)
    c[k] = {'titulo': tit, 'licencia': lic, 'alt': alt, 'autor': aut, 'pagina': pag, **({'parecida': True} if par else {})}
json.dump(c, open(R, 'w'), ensure_ascii=False, indent=1)
