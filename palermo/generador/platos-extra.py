# -*- coding: utf-8 -*-
"""Fotos de los platos cuya busqueda_commons es un «File:» concreto: se piden por título."""
import json, os, urllib.parse, urllib.request
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = 'generador/datos-fuente/fotos-platos.json'
res = json.load(open(S))
P = {p['busqueda_commons']: p['clave'] for p in json.load(open('generador/datos-fuente/investigacion/platos.json')) if p['busqueda_commons'].startswith('File:')}
u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'titles': '|'.join(P), 'prop': 'imageinfo',
    'iiprop': 'url|size|extmetadata', 'iiurlwidth': 1100, 'format': 'json'})
d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'guia-viaje/1.0'}), timeout=60))
for x in d['query']['pages'].values():
    if 'imageinfo' not in x: print('no existe', x.get('title')); continue
    i = x['imageinfo'][0]
    res[P[x['title']]] = [{'t': x['title'], 'url': i['thumburl'], 'lic': i['extmetadata'].get('LicenseShortName', {}).get('value', '?'), 'w': i['width'], 'h': i['height'], 'apaisada': i['width'] >= i['height']}]
    print(P[x['title']], i['width'], i['height'])
json.dump(res, open(S, 'w'), ensure_ascii=False)
