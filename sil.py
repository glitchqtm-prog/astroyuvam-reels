"""Verilen Reels'leri Instagram'dan siler (yalniz elle baslatilir). Once goruntulenme sayisini okur; 3000 ve ustunu ASLA silmez (Umit 31.12.2026 17:37 onayladi: ertesi sabah 3 binin altindaki deneme silinir)."""
import os, sys, urllib.request, urllib.parse, json
from paylas import istek, FB_API, FB_TOKEN
if os.environ['IDLER'].strip() == 'kontrol':   # yalniz okur: anahtarin izinleri ve suresi (anahtarin kendisi yazilmaz)
    import paylas, datetime as dt
    p = istek('me/permissions', fb=True); print('IZIN', sorted(x['permission'] for x in p['data'] if x['status'] == 'granted'), 'RED', [x['permission'] for x in p['data'] if x['status'] != 'granted'])
    d = istek('debug_token', get={'input_token': FB_TOKEN}, fb=True)['data']; t = lambda k: d.get(k) and dt.datetime.fromtimestamp(d[k]).isoformat(' ', 'minutes')
    print('SURE', d.get('is_valid'), d.get('application'), d.get('type'), 'biter', t('expires_at'), 'veri', t('data_access_expires_at')); print('KAPSAM', [(g['scope'], len(g.get('target_ids') or [])) for g in d.get('granular_scopes', [])]); print('HESAP', bool(paylas.fb_uid()))
    sys.exit(0)
for i in [a.strip() for a in os.environ['IDLER'].split(',') if a.strip()]:
    assert i.isdigit()
    m = istek(i, get={'fields': 'media_product_type,username,caption,permalink'}); 
    v = istek(f'{i}/insights', get={'metric': 'views'})['data'][0]['values'][0]['value']
    if m.get('username') != 'astroyuvam' or m.get('media_product_type') != 'REELS' or v >= 3000: print('ATLANDI', i, v); continue
    if os.environ.get('SIL') != 'evet': print('SILINECEK', i, v, m['permalink'], m['caption'][:50]); continue
    q = urllib.request.Request(f'{FB_API}/{i}?' + urllib.parse.urlencode({'access_token': FB_TOKEN}), method='DELETE')
    try: print('SILINDI', i, v, urllib.request.urlopen(q, timeout=60).read().decode()[:200])
    except urllib.error.HTTPError as e:
        h = json.loads(e.read().decode() or '{}').get('error', {}); print('OLMADI', i, h.get('code'), h.get('message', '')[:250])
