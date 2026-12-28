import json,urllib.request,urllib.parse
q='''[out:json][timeout:120];(nwr["amenity"~"restaurant|cafe|bar|fast_food|ice_cream|pub|marketplace|biergarten"]["name"](38.09,13.30,38.21,13.41);nwr["shop"~"pastry|bakery|deli|confectionery|cheese|wine|seafood|farm|spices|books|craft|gift|ceramics|pottery|chocolate|butcher"]["name"](38.09,13.30,38.21,13.41);nwr["tourism"~"museum|attraction|viewpoint|gallery"]["name"](38.09,13.30,38.21,13.41);nwr["historic"]["name"](38.10,13.34,38.13,13.38););out center tags;'''
for u in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']:
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'guia-viaje/1.0'}),timeout=150)); break
    except Exception as e: print(u,e)
out=[]
for e in d['elements']:
    t=e['tags']; c=e.get('center',e)
    out.append({'n':t['name'],'tipo':t.get('amenity') or t.get('shop') or t.get('tourism') or t.get('historic'),'dir':(t.get('addr:street','')+' '+t.get('addr:housenumber','')).strip(),'lat':c['lat'],'lon':c['lon'],'horas':t.get('opening_hours',''),'web':t.get('website') or t.get('contact:website','')})
out.sort(key=lambda x:x['n'])
open('osm-palermo.txt','w').write('\n'.join(json.dumps(x,ensure_ascii=False) for x in out))
print(len(out))
