"""Baska hesaplarin son gonderilerinin izlenme, begeni, yorum sayisi (resmi Business Discovery, yalnizca okur, resim indirmez)."""
import os, paylas
A = 'id,caption,media_type,media_product_type,timestamp,like_count,comments_count,view_count,permalink'
for ad in os.environ['HESAPLAR'].split(','):
    ad = ad.strip(); son = ''; L = []; n = int(os.environ.get('ADET') or 100); prof = {}; F = A
    while len(L) < n:
        try: j = paylas.istek(paylas.fb_uid(), get={'fields': f'business_discovery.username({ad}){{followers_count,media_count,media.limit(50){son}{{{F}}}}}'}, fb=True)
        except Exception as e:
            if F is A and 'view_count' in str(e): F = A.replace('view_count,', ''); continue
            print('HATA', ad, str(e)[:160], flush=True); break
        b = j['business_discovery']; prof = b; m = b.get('media', {}); d = m.get('data', []); L += d
        c = m.get('paging', {}).get('cursors', {}).get('after')
        if not d or not c: break
        son = f'.after({c})'
    print('HS', ad, prof.get('followers_count'), prof.get('media_count'), len(L), flush=True)
    for x in L: print('RK', ad, x['timestamp'][:16], 'R' if x.get('media_product_type') == 'REELS' else x['media_type'][0], x.get('view_count'), x.get('like_count'), x.get('comments_count'), x['permalink'].split('/')[-2], '|', (x.get('caption') or '')[:80].replace('\n', ' '), flush=True)
