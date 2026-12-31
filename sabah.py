#!/usr/bin/env python3
"""Sabah ayiklama (Umit 31.12.2026 21:17: 'tutmamis olanlar silinsin', ilk videodan ~1 saat once).
Yalniz plan.json'daki DENEME Reels'ler, yalniz DUN ve oncesi yayinlananlar. 3000 alti silinir, 20000 ustu 'normale al' diye isaretlenir, arasi bekler.
Kullanim: sabah.py (yalniz listeler) | sabah.py --sil"""
import datetime as dt, json, os, sys, urllib.error, urllib.parse, urllib.request
from paylas import istek, oku, yaz, TR, FB_API, FB_TOKEN
SIL = '--sil' in sys.argv; ESIK, UST, EN_COK = 3000, 20000, 4
p = {x['id']: x for x in oku('plan.json', [])}; d = oku('durum.json', {}); bugun = dt.datetime.now(TR).date(); r = []; n = 0; hata = False
for k, v in d.items():
    x = p.get(k) or {}
    if v.get('durum') != 'yayinda' or not v.get('media') or v.get('silindi') or x.get('deneme') is not True or x.get('normale_alindi') or x.get('sakla'): continue
    if dt.datetime.fromisoformat(v['zaman']).astimezone(TR).date() >= bugun: print('BUGUNUN', k); continue
    try:
        m = istek(v['media'], get={'fields': 'username,media_product_type'}); s = istek(f"{v['media']}/insights", get={'metric': 'views'})['data'][0]['values'][0]['value']
    except Exception as e: print('OKUNAMADI', k, str(e)[:160]); r.append([k, 'okunamadi']); continue
    if m.get('username') != 'astroyuvam' or m.get('media_product_type') != 'REELS' or not isinstance(s, int): print('ATLANDI', k); continue
    if s >= UST: print('NORMALE AL', k, s); r.append([k, 'normale al', s]); continue
    if s >= ESIK: print('BEKLER', k, s); r.append([k, 'bekler', s]); continue
    if not SIL or n >= EN_COK: print('SILINECEK', k, s); r.append([k, 'silinecek', s]); continue
    q = urllib.request.Request(f"{FB_API}/{v['media']}?" + urllib.parse.urlencode({'access_token': FB_TOKEN}), method='DELETE')
    try: urllib.request.urlopen(q, timeout=60).read(); n += 1; v['silindi'] = dt.datetime.now(TR).isoformat(timespec='seconds'); v['son_izlenme'] = s; yaz('durum.json', d); print('SILINDI', k, s); r.append([k, 'silindi', s])
    except urllib.error.HTTPError as e: hata = True; h = json.loads(e.read().decode() or '{}').get('error', {}); print('SILINEMEDI', k, s, h.get('code'), h.get('message', '')[:200]); r.append([k, 'silinemedi', s])
if SIL: yaz('sabah.json', {'zaman': dt.datetime.now(TR).isoformat(timespec='minutes'), 'sonuc': r})
sys.exit(1 if hata else 0)
