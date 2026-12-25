#!/usr/bin/env python3
"""Gonderilerimizin yorumlarini OKUR (yazmaz, silmez). Kullanici adi alinmaz; cikti sifrelenip eklenti olarak verilir, depoya yazilmaz."""
import json, time, urllib.request, urllib.parse
from paylas import istek, TOKEN
def sayfa(u):
    r = urllib.request.Request(u, headers={'Authorization': 'Bearer ' + TOKEN})
    with urllib.request.urlopen(r, timeout=60) as c: return json.load(c)
u = istek('me', get={'fields': 'user_id'})['user_id']
M = istek(f'{u}/media', get={'fields': 'id,caption,timestamp,media_product_type,comments_count', 'limit': 70}).get('data', [])
C = []; hata = 0
for m in M:
    y = []
    try: j = istek(f"{m['id']}/comments", get={'fields': 'text,timestamp,like_count,parent_id', 'limit': 50})
    except Exception as e:
        hata += 1; print('hata', str(e)[:200]); continue
    for _ in range(60):
        y += [{'t': c.get('text'), 'z': c.get('timestamp'), 'b': c.get('like_count')} for c in j.get('data', [])]
        n = j.get('paging', {}).get('next')
        if not n: break
        time.sleep(.2)
        try: j = sayfa(n)
        except Exception: hata += 1; break
    C.append({'id': m['id'], 'bas': (m.get('caption') or '')[:80], 'tarih': m['timestamp'], 'tur': m.get('media_product_type'), 'sayi': m.get('comments_count'), 'y': y})
json.dump(C, open('/tmp/yorum.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('gonderi', len(C), 'yorum', sum(len(c['y']) for c in C), 'hata', hata)
