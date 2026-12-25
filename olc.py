#!/usr/bin/env python3
"""Astro Yuvam Instagram olcumu: yalnizca OKUR, hicbir sey yayinlamaz ya da degistirmez.
Gunluk takipci kazanci/kaybi, erisim ve son gonderilerin sayilarini olcum.json'a yazar."""
import json, datetime as dt, time
from paylas import istek, TR
def al(yol, **g):
    try: return istek(yol, get=g)
    except Exception as e: return {'hata': str(e)[:260]}
def toplam(j):
    o = {}
    for m in j.get('data', []):
        v = m.get('total_value', {})
        if 'breakdowns' in v:
            for b in v['breakdowns']:
                for r in b.get('results', []): o['/'.join(r['dimension_values'])] = r['value']
        elif 'value' in v: o[m['name']] = v['value']
        elif m.get('values'): o[m['name']] = m['values'][-1].get('value')
    return o or ({'hata': j['hata']} if 'hata' in j else {})
S = {'zaman': dt.datetime.now(TR).isoformat(timespec='minutes')}
S['hesap'] = al('me', fields='user_id,username,followers_count,follows_count,media_count')
u = S['hesap'].get('user_id', 'me')
bugun = dt.datetime.now(TR).replace(hour=0, minute=0, second=0, microsecond=0)
S['gunler'] = []
for i in range(29, -1, -1):
    a = bugun - dt.timedelta(days=i); b = a + dt.timedelta(days=1); k = dict(period='day', metric_type='total_value', since=int(a.timestamp()), until=int(min(b, dt.datetime.now(TR)).timestamp()))
    g = {'gun': a.date().isoformat()}
    g.update(toplam(al(f'{u}/insights', metric='follows_and_unfollows', breakdown='follow_type', **k)))
    g.update(toplam(al(f'{u}/insights', metric='reach,views,profile_views,total_interactions', **k)))
    S['gunler'].append(g); time.sleep(.3)
S['takipci_gunluk'] = al(f'{u}/insights', metric='follower_count', period='day', since=int((bugun - dt.timedelta(days=29)).timestamp()), until=int(dt.datetime.now(TR).timestamp()))
M = al(f'{u}/media', fields='id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink', limit=70)
S['gonderiler'] = []
for m in M.get('data', []):
    r = {'id': m['id'], 'tarih': m['timestamp'], 'tur': m.get('media_product_type'), 'bicim': m.get('media_type'), 'bas': (m.get('caption') or '')[:70].replace('\n', ' '), 'begeni': m.get('like_count'), 'yorum': m.get('comments_count'), 'adres': m.get('permalink')}
    x = toplam(al(f"{m['id']}/insights", metric='reach,views,saved,shares,follows,profile_visits')) if m.get('media_product_type') == 'FEED' else toplam(al(f"{m['id']}/insights", metric='reach,views,saved,shares,ig_reels_avg_watch_time'))
    r.update(x); S['gonderiler'].append(r); time.sleep(.2)
if 'hata' in M: S['gonderi_hata'] = M['hata']
json.dump(S, open('olcum.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(S['hesap'], ensure_ascii=False)); print('gun', len(S['gunler']), 'gonderi', len(S['gonderiler']))
