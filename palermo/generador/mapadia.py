"""El mapa de cada día: teselas de OpenStreetMap (© OpenStreetMap, ODbL) con las paradas numeradas en su sitio."""
import math, os, time, urllib.request
from PIL import Image, ImageEnhance
Z, CACHE = 16, 'generador/datos-fuente/teselas'
tx = lambda lon: (lon + 180) / 360 * 2**Z * 256
def ty(lat):
    r = math.radians(lat); return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2**Z * 256
def tesela(x, y):
    f = '%s/%d-%d-%d.png' % (CACHE, Z, x, y)
    if not os.path.exists(f):
        q = urllib.request.Request('https://tile.openstreetmap.org/%d/%d/%d.png' % (Z, x, y), headers={'User-Agent': 'guia-viaje/1.0'})
        open(f, 'wb').write(urllib.request.urlopen(q, timeout=30).read()); time.sleep(.4)
    return Image.open(f).convert('RGB')
def svg(dia, puntos, casa, nombres):
    P = [(tx(lo), ty(la)) for la, lo in puntos]; c = (tx(casa[1]), ty(casa[0])); T = P + [c]
    x0, x1, y0, y1 = min(p[0] for p in T), max(p[0] for p in T), min(p[1] for p in T), max(p[1] for p in T)
    m = 70; w, h = x1 - x0 + 2 * m, y1 - y0 + 2 * m          # proporción fija 4:3
    if w / h > 4 / 3: h = w * 3 / 4
    else: w = h * 4 / 3
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ox, oy = cx - w / 2, cy - h / 2
    ruta = 'img/mapa-dia%d.jpg' % dia
    a, b, e, f = int(ox // 256), int(oy // 256), int((ox + w) // 256) + 1, int((oy + h) // 256) + 1
    L = Image.new('RGB', ((e - a) * 256, (f - b) * 256))
    for i in range(a, e):
        for j in range(b, f): L.paste(tesela(i, j), ((i - a) * 256, (j - b) * 256))
    L = L.crop((round(ox - a * 256), round(oy - b * 256), round(ox - a * 256 + w), round(oy - b * 256 + h)))
    L = Image.blend(ImageEnhance.Color(L).enhance(.4), Image.new('RGB', L.size, 'white'), .3).resize((1000, 750), Image.LANCZOS)
    L.save(ruta, 'JPEG', quality=80, optimize=True, progressive=True)
    k = 1000 / w; V = [((x - ox) * k, (y - oy) * k) for x, y in P]; cs = ((c[0] - ox) * k, (c[1] - oy) * k)
    pin = [list(v) for v in V]
    for _ in range(300):                                     # que los números no se tapen entre sí ni tapen la casa
        for i in range(len(pin)):
            for q in [pin[j] for j in range(len(pin)) if j != i] + [cs]:
                dx, dy = pin[i][0] - q[0], pin[i][1] - q[1]; dd = math.hypot(dx, dy) or .1
                if dd < (104 if q is cs else 74):
                    if dd < 1: dx, dy, dd = math.cos(i), math.sin(i), 1
                    pin[i][0] += dx / dd * 3; pin[i][1] += dy / dd * 3
        for p in pin: p[0] = min(960, max(40, p[0])); p[1] = min(710, max(40, p[1]))
    lin = ' '.join('%.0f,%.0f' % v for v in [cs] + V)
    out = ['  <svg class="mapa-dia" viewBox="0 0 1000 750" role="group" aria-label="Mapa con las paradas del día">', '    <image class="m-base" href="%s" width="1000" height="750"/>' % ruta, '    <polyline points="%s"/>' % lin]
    for v, p in zip(V, pin):
        if math.hypot(v[0] - p[0], v[1] - p[1]) > 12: out.append('    <path class="md-guia" d="M%.0f %.0fL%.0f %.0f"/>' % (*v, *p))
    out.append('    <g class="md-casa"><rect x="%.0f" y="%.0f" width="116" height="48" rx="24"/><text x="%.0f" y="%.0f">Casa</text></g>' % (cs[0] - 58, cs[1] - 24, cs[0], cs[1] + 10))
    for n, (p, t) in enumerate(zip(pin, nombres), 1):
        out.append('    <a href="#p%d-%d" aria-label="%d. %s"><circle cx="%.0f" cy="%.0f" r="34"/><text x="%.0f" y="%.0f">%d</text></a>' % (dia, n, n, t, *p, p[0], p[1] + 12, n))
    return '\n'.join(out + ['  </svg>', '  <p class="md-cred">Tocad un número para ver la parada. Mapa © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a></p>']) + '\n'
