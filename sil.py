"""Verilen Reels'leri Instagram'dan siler (yalniz elle baslatilir). Once goruntulenme sayisini okur; 1000 ve ustunu ASLA silmez."""
import os, sys, urllib.request, urllib.parse, json
from paylas import istek, FB_API, FB_TOKEN
for i in [a.strip() for a in os.environ['IDLER'].split(',') if a.strip()]:
    assert i.isdigit()
    m = istek(i, get={'fields': 'media_product_type,username,caption,permalink'}); 
    v = istek(f'{i}/insights', get={'metric': 'views'})['data'][0]['values'][0]['value']
    if m.get('username') != 'astroyuvam' or m.get('media_product_type') != 'REELS' or v >= 1000: print('ATLANDI', i, v); continue
    if os.environ.get('SIL') != 'evet': print('SILINECEK', i, v, m['permalink'], m['caption'][:50]); continue
    q = urllib.request.Request(f'{FB_API}/{i}?' + urllib.parse.urlencode({'access_token': FB_TOKEN}), method='DELETE')
    try: print('SILINDI', i, v, urllib.request.urlopen(q, timeout=60).read().decode()[:200])
    except urllib.error.HTTPError as e:
        h = json.loads(e.read().decode() or '{}').get('error', {}); print('OLMADI', i, h.get('code'), h.get('message', '')[:250])
