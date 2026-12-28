#!/usr/bin/env python3
"""Astro Yuvam - yeni yayinlanan kaydirmali/resimli gonderinin kapagini hikayeye koyar.
Gonderi nereden yayinlandiysa (site takvimi, telefon, bu depo) fark etmez: son gonderilere bakar.
Kullanim: hikaye.py hazirla  -> h/<gonderi>.jpg cizer (yayin yok) | hikaye.py yayinla [--deneme] -> resmi baglantiyla hikaye yapar."""
import datetime as dt, io, json, os, sys, time, urllib.request
from paylas import istek, oku, yaz, uid, bekle_hazir, TR, TOKEN, REPO, BRANCH

EN_GEC = 10 * 60        # dakika: bundan eski gonderi hikayeye konmaz
DOSYA = 'hikaye.json'

def ciz(kapak, cikti):
    """1080x1920: zemin kapagin kendi rengi, kapak ortada kart, ustte ve altta kisa yazi. Ust ve alt 250 px bos (Instagram dugmeleri)."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 1080, 1920
    k = Image.open(kapak).convert('RGB')
    kucuk = k.resize((60, 75)); kenar = [kucuk.getpixel((x, y)) for x in range(60) for y in range(75) if x in (0, 1, 58, 59) or y in (0, 1, 73, 74)]
    r = tuple(sorted(p[i] for p in kenar)[len(kenar) // 2] for i in range(3))
    acik = (r[0] * 299 + r[1] * 587 + r[2] * 114) / 1000 > 140
    zemin = tuple(int(c * (.93 if acik else 1) + (0 if acik else 14)) for c in r)
    s = Image.new('RGB', (W, H), zemin)
    en = 900; boy = round(k.height * en / k.width)
    if boy > 1230: boy = 1230; en = round(k.width * boy / k.height)
    x, y = (W - en) // 2, (H - boy) // 2
    golge = Image.new('L', (W, H), 0); ImageDraw.Draw(golge).rounded_rectangle((x + 6, y + 22, x + en - 6, y + boy + 22), 40, fill=95 if acik else 170)
    s.paste((0, 0, 0), (0, 0), golge.filter(ImageFilter.GaussianBlur(34)))
    m = Image.new('L', (en * 2, boy * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, en * 2 - 1, boy * 2 - 1), 72, fill=255)
    s.paste(k.resize((en, boy), Image.LANCZOS), (x, y), m.resize((en, boy), Image.LANCZOS))
    d = ImageDraw.Draw(s); f = lambda b: ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazitipi/Inter-SemiBold.otf'), b)
    renk = tuple(int(c * .32) for c in r) if acik else (244, 236, 220)
    def orta(t, yy, b): d.text(((W - d.textlength(t, font=f(b))) / 2, yy), t, font=f(b), fill=renk)
    orta('yeni gönderi', y - 84, 40)
    orta('devamı profilimizde', y + boy + 50, 40)
    s.save(cikti, 'JPEG', quality=90)

def dakika(m): return (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(m['timestamp'].replace('+0000', '+00:00'))).total_seconds() / 60

def yeniler():
    d = oku(DOSYA, {})
    L = istek(f'{uid()}/media', get={'fields': 'id,media_type,media_product_type,media_url,timestamp,children{media_url,media_type}', 'limit': 6})['data']
    o = []
    try: h = [s['timestamp'] for s in istek(f'{uid()}/stories', get={'fields': 'id,timestamp'}).get('data', [])]
    except Exception as e: h = []; print('hikaye listesi okunamadi', str(e)[:200])
    for m in L:
        if m['id'] in d or m.get('media_product_type') != 'FEED' or m['media_type'] not in ('CAROUSEL_ALBUM', 'IMAGE') or dakika(m) > EN_GEC: continue
        if any(s > m['timestamp'] for s in h):   # telefondan zaten hikaye konmus, ikinciyi atma
            print('hikaye zaten var, gecildi', m['id']); continue
        c = (m.get('children') or {}).get('data') or [m]
        if c[0].get('media_type', 'IMAGE') == 'IMAGE' and c[0].get('media_url'): o.append((m, c[0]['media_url']))
    return o

def main():
    if not TOKEN: sys.exit('IG_TOKEN yok')
    is_ = sys.argv[1]
    if is_ == 'hazirla':
        os.makedirs('h', exist_ok=True)
        for e in os.listdir('h'): os.remove('h/' + e)
        L = yeniler()
        if os.environ.get('DENEME') == '1' and not L:
            m = next(x for x in istek(f'{uid()}/media', get={'fields': 'id,media_type,media_product_type,timestamp,children{media_url}', 'limit': 12})['data'] if x['media_type'] == 'CAROUSEL_ALBUM')
            L = [(m, m['children']['data'][0]['media_url'])]
        for m, u in L:
            ciz(io.BytesIO(urllib.request.urlopen(u, timeout=60).read()), f"h/{m['id']}.jpg"); print('cizildi', m['id'], m['timestamp'])
        print('sayi', len(L)); return
    if is_ == 'yayinla':
        den = '--deneme' in sys.argv; d = oku(DOSYA, {}); hata = False
        for a in sorted(os.listdir('h')) if os.path.isdir('h') else []:
            i = a[:-4]
            if not a.endswith('.jpg') or (i in d and not den): continue
            try:
                kap = istek(f'{uid()}/media', {'media_type': 'STORIES', 'image_url': f'https://raw.githubusercontent.com/{REPO}/{BRANCH}/h/{a}'})['id']
                bekle_hazir(kap, 40, 5)
                if den: print('DENEME: hikaye hazirlandi, yayinlanmadi', kap); continue
                d[i] = {'zaman': dt.datetime.now(TR).isoformat(timespec='seconds'), 'hikaye': 'gonderildi'}; yaz(DOSYA, d)
                d[i]['hikaye'] = istek(f'{uid()}/media_publish', {'creation_id': kap})['id']; print('HIKAYEDE', i, d[i]['hikaye'])
            except Exception as e:
                hata = True; print('HATA', i, e)
                if i in d: d[i]['hata'] = str(e)[:300]
        yaz(DOSYA, d)
        if hata: sys.exit(1)

if __name__ == '__main__': main()
