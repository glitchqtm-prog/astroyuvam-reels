"""Baska hesaplarin herkese acik gonderilerinin tarih, begeni, yorum sayisini ve kapak basligini okur (resmi Business Discovery). Hicbir sey yayinlamaz."""
import os, json, subprocess, urllib.request, paylas
F = 'id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink,media_url,children{media_url}'
S = {}
for ad in os.environ['HESAPLAR'].split(','):
    ad = ad.strip(); son = ''; L = []; n = int(os.environ.get('ADET') or 150); prof = {}
    while len(L) < n:
        try: j = paylas.istek(paylas.fb_uid(), get={'fields': f'business_discovery.username({ad}){{followers_count,media_count,media.limit(40){son}{{{F}}}}}'}, fb=True)
        except Exception as e: print(ad, 'HATA', str(e)[:300]); break
        b = j['business_discovery']; prof = {k: b.get(k) for k in ('followers_count', 'media_count')}; m = b.get('media', {}); d = m.get('data', []); L += d
        c = m.get('paging', {}).get('cursors', {}).get('after')
        if not d or not c: break
        son = f'.after({c})'
    os.makedirs('/tmp/kp', exist_ok=True)
    for x in L:
        u = x.pop('media_url', None); ch = (x.pop('children', None) or {}).get('data', []); x['slayt'] = len(ch); u = (ch[0].get('media_url') if ch else None) or u
        if u and x['media_type'] != 'VIDEO':
            try:
                urllib.request.urlretrieve(u, '/tmp/kp/a.jpg'); en = ''
                for f in ('-colorspace Gray -blur 0x2 -auto-threshold OTSU', '-channel G -separate -blur 0x2 -auto-threshold OTSU', '-channel R -separate -blur 0x2 -auto-threshold OTSU', '-colorspace Gray -blur 0x2 -auto-threshold OTSU -negate'):
                    t = subprocess.run(f'convert /tmp/kp/a.jpg -resize 900x {f} /tmp/kp/b.png && tesseract /tmp/kp/b.png - -l eng --psm 6 2>/dev/null', shell=True, capture_output=True, text=True).stdout; w = [k for k in t.split() if sum(c.isalpha() for c in k) >= 3]; t = ' '.join(t.split())[:200]
                    if sum(map(len, w)) > sum(len(k) for k in en.split() if sum(c.isalpha() for c in k) >= 3): en = t
                x['kapak'] = en
            except Exception as e: x['kapak'] = 'okunamadi ' + str(e)[:60]
    S[ad] = {**prof, 'gonderiler': L}; print(ad, prof, len(L))
json.dump(S, open('rakip.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for ad, v in S.items():
    for x in v['gonderiler']: print('RK', ad, x['timestamp'][:16], x['media_type'][0], x.get('like_count'), x.get('comments_count'), x['permalink'].split('/')[-2], '|', (x.get('kapak') or '')[:150], '|', (x.get('caption') or '')[:70].replace('\n', ' '), flush=True)
