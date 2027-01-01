#!/usr/bin/env python3
"""Astro Yuvam - planlanan videolari ve kaydirmali gonderileri (tur: "kaydirma", gorseller g/<id>/) Instagram'da yayinlar (varsayilan deneme reelsi; plan.json'da deneme:false olan normal Reels).
Anahtar yalnizca GitHub gizli alanindan (IG_TOKEN) okunur, hicbir yere yazilmaz."""
import json, os, subprocess, sys, time, datetime as dt, urllib.request, urllib.parse, urllib.error

API = os.environ.get('IG_API', 'https://graph.instagram.com/v26.0')
TR = dt.timezone(dt.timedelta(hours=3))
ONDEN = 55          # dakika: bu kadar icindeki yayina simdiden hazirlan
GEC = 180           # dakika: bundan fazla gecikmis olan yayinlanmaz, 'atlandi' yazilir
DENEME = 3
TOKEN = os.environ.get('IG_TOKEN', '').strip()
FB_API = os.environ.get('FB_API', 'https://graph.facebook.com/v26.0')
FB_TOKEN = os.environ.get('FB_TOKEN', '').strip()   # yalnizca muzikli Reels icin (Instagram Audio API, Facebook ile giris ister)
REPO = os.environ.get('GITHUB_REPOSITORY', '')
BRANCH = os.environ.get('GITHUB_REF_NAME', 'main')

def istek(yol, veri=None, get=None, fb=False):
    p = dict(get or {}); tok = FB_TOKEN if fb else TOKEN
    u = f'{FB_API if fb else API}/{yol}' + ('?' + urllib.parse.urlencode(p) if p else '')
    d = urllib.parse.urlencode(veri).encode() if veri is not None else None
    r = urllib.request.Request(u, data=d, headers={'Authorization': 'Bearer ' + tok})
    try:
        with urllib.request.urlopen(r, timeout=90) as c:
            return json.load(c)
    except urllib.error.HTTPError as e:
        g = e.read().decode('utf-8', 'replace').replace(tok or '\0', '***')
        raise RuntimeError(f'{e.code}: {g[:600]}') from None

def oku(p, y):
    try:
        with open(p, encoding='utf-8') as f: return json.load(f)
    except FileNotFoundError: return y

def yaz(p, v):
    with open(p, 'w', encoding='utf-8') as f: json.dump(v, f, ensure_ascii=False, indent=1)

def zaman(x): return dt.datetime.fromisoformat(f"{x['tarih']}T{x['saat']}:00").replace(tzinfo=TR)

_UID = None
def uid():
    global _UID
    if not _UID: _UID = istek('me', get={'fields': 'user_id'})['user_id']
    return _UID

_FBU = None
def fb_uid():
    """Facebook anahtarinin gordugu sayfalar icinden yalniz astroyuvam'i secer."""
    global _FBU
    if not _FBU:
        if not FB_TOKEN: raise RuntimeError('muzikli Reels icin FB_TOKEN gerekli')
        for s in istek('me/accounts', get={'fields': 'instagram_business_account{id,username}', 'limit': 100}, fb=True).get('data', []):
            i = s.get('instagram_business_account') or {}
            if i.get('username') == 'astroyuvam': _FBU = i['id']
        if not _FBU: raise RuntimeError('Facebook anahtari astroyuvam hesabini gormuyor')
    return _FBU

def bekle_hazir(kap, tur=40, ara=15, fb=False):
    for _ in range(tur):
        s = istek(kap, get={'fields': 'status_code,status'}, fb=fb)
        if s.get('status_code') == 'FINISHED': return kap
        if s.get('status_code') in ('ERROR', 'EXPIRED'): raise RuntimeError('islenemedi: ' + str(s.get('status')))
        time.sleep(ara)
    raise RuntimeError('10 dakikada hazir olmadi')

def slaytlar(x):
    """Kaydirmali gonderinin gorselleri: g/<id>/01.jpg, 02.jpg ... (2-20 adet, JPEG)."""
    f = sorted(a for a in os.listdir(f"g/{x['id']}") if a.endswith('.jpg'))
    if not 2 <= len(f) <= 20: raise RuntimeError(f'slayt sayisi uygun degil: {len(f)}')
    return f

def hazirla_kaydirma(x):
    kok = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/g/{x['id']}"
    cocuk = [istek(f'{uid()}/media', {'image_url': f'{kok}/{a}', 'is_carousel_item': 'true'})['id'] for a in slaytlar(x)]
    for c in cocuk: bekle_hazir(c, 60, 5)
    kap = istek(f'{uid()}/media', {'media_type': 'CAROUSEL', 'children': ','.join(cocuk), 'caption': x['aciklama']})['id']
    return bekle_hazir(kap, 60, 5)

def hazirla(x):
    if x.get('tur') == 'kaydirma': return hazirla_kaydirma(x)
    v = {'media_type': 'REELS',
         'video_url': f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/v/{x['id']}.mp4",
         'caption': x['aciklama'],
         }
    if x.get('deneme', True): v['trial_params'] = json.dumps({'graduation_strategy': 'SS_PERFORMANCE'})
    else:                                      # normal Reels ancak denemede tutmussa: Umit 31.12.2026 'deneme olarak atacaktin, tutani normale alacaktik'
        if not (x.get('denemede_tuttu') or dogrudan(x)): raise RuntimeError('normal Reels engellendi: once deneme olarak paylasilir, plana denemede_tuttu yazilmadan normal cikmaz')
        v['share_to_feed'] = 'true'
    if x.get('kapak'): v['cover_url'] = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{x['kapak']}"
    else: v['thumb_offset'] = str(x.get('kapak_ms', 0))
    if x.get('ai', True): v['is_ai_generated'] = 'true'
    fb = bool(x.get('muzik'))
    if fb:                                       # Instagram'in kendi kutuphanesinden parca; anlatimin altinda kalir
        m = x['muzik']; ses, vid = int(m.get('ses', 12)), int(m.get('video', 100))
        if not (str(m['id']).isdigit() and 1 <= ses <= (100 if x.get('sessiz') else 40) and 60 <= vid <= 100): raise RuntimeError('muzik ayari uygun degil')
        v['audio_configuration'] = json.dumps({'audio_id': str(m['id']), 'audio_volume': ses, 'video_volume': vid})
    return bekle_hazir(istek(f'{fb_uid() if fb else uid()}/media', v, fb=fb)['id'], fb=fb)

def hikaye_baslat():
    """Yeni gonderinin kapagini hikayeye koyan isi baslatir. Basaramazsa yayini bozmaz; zamanli is yine bakar."""
    r = subprocess.run(['gh', 'workflow', 'run', 'hikaye.yml', '-R', REPO, '--ref', BRANCH, '-f', 'deneme=false'], capture_output=True, text=True)
    print('hikaye isi', 'basladi' if r.returncode == 0 else 'baslamadi: ' + r.stderr[:200]); return r.returncode == 0

def dogrudan(x):
    """Umit'in tek tek, kendi sozuyle 'bunu denemesiz normal paylas' dedigi video. Alana sozu ve tarihi aynen yazilir."""
    return x.get('deneme') is False and len(str(x.get('umit_dogrudan_normal') or '')) > 30 and len(x.get('talep') or []) >= 3

def zayif(x):
    """29.12.2026 onlemi: talebi olculmemis Reels yayina giremez. plan.json'da 'talep': [en az 3 olcum: baglanti/hesap + izlenme],
    'en_yuksek': en az 500000 olmali (konu-secimi.md kapisi)."""
    if x.get('tur') in ('hikaye', 'kaydirma') or x['tarih'] < '2026-12-30': return False
    if dogrudan(x): return False
    if x.get('deneme') is True and x.get('umit') and len(x.get('talep') or []) >= 3: return False   # Umit videoyu izleyip DENEME icin acikca onayladi
    return len(x.get('talep') or []) < 3 or int(x.get('en_yuksek') or 0) < 500000

def main():
    deneme = os.environ.get('SADECE_KONTROL') == '1'
    if not TOKEN:
        print('IG_TOKEN henuz eklenmemis, bekleniyor.')
        sys.exit(1 if deneme else 0)
    if deneme:
        b = istek('me', get={'fields': 'user_id,username,account_type'})
        print('Bagli hesap:', b.get('username'), b.get('account_type'))
        if b.get('username') != 'astroyuvam': sys.exit('Yanlis hesap bagli.')
        k = istek(f'{uid()}/content_publishing_limit', get={'fields': 'quota_usage,config'})
        print('Kota:', json.dumps(k.get('data')))
        i = os.environ.get('KONTROL_ID', '').strip()
        if i:
            x = next(a for a in oku('plan.json', []) if a['id'] == i)
            print('Hazirlik denemesi (yayinlanmaz):', hazirla(x))
        return
    plan, durum = oku('plan.json', []), oku('durum.json', {})
    simdi = dt.datetime.now(TR); sirada = []
    for x in plan:
        if x.get('onay') is False: continue        # Umit'in onayi bekleniyor, yayinlanmaz
        if zayif(x): print('OLCUSUZ KONU, yayinlanmaz:', x['id']); continue
        d = durum.get(x['id'], {})
        if d.get('durum') in ('yayinda', 'atlandi', 'supheli', 'iptal'): continue
        fark = (zaman(x) - simdi).total_seconds() / 60
        if fark < -GEC: durum[x['id']] = {**d, 'durum': 'atlandi', 'not': 'saati gecti'}; continue
        if d.get('hata', 0) >= DENEME: continue
        if fark <= ONDEN: sirada.append(x)
    hata = False
    for x in sorted(sirada, key=zaman)[:1]:
        d = durum.setdefault(x['id'], {})
        if x.get('tur') == 'hikaye':               # gonderi site takviminden cikiyor; biz yalniz hikayesini koyariz
            bekle = (zaman(x) - dt.datetime.now(TR)).total_seconds()
            if bekle > 0: time.sleep(bekle)
            if hikaye_baslat(): d.update(durum='yayinda', zaman=dt.datetime.now(TR).isoformat(timespec='seconds'))
            else: d.update(hata=d.get('hata', 0) + 1, son_hata='hikaye isi baslamadi'); hata = True
            continue
        try:
            kap = hazirla(x)
            bekle = (zaman(x) - dt.datetime.now(TR)).total_seconds()
            if bekle > 0: time.sleep(bekle)
        except Exception as e:
            d.update(hata=d.get('hata', 0) + 1, son_hata=str(e)[:500]); hata = True
            print('HATA', x['ad'], e); yaz('durum.json', durum); continue
        try:
            f = bool(x.get('muzik')); m = istek(f'{fb_uid() if f else uid()}/media_publish', {'creation_id': kap}, fb=f)['id']
            d.update(durum='yayinda', media=m, zaman=dt.datetime.now(TR).isoformat(timespec='seconds'))
            print('YAYINDA', x['ad'], m)
            if x.get('tur') == 'kaydirma': hikaye_baslat()
            if os.path.exists(f"v/{x['id']}.mp4"): os.remove(f"v/{x['id']}.mp4")
        except Exception as e:
            # yayin istegi gitti ama cevap belirsizse ikinci kez yayinlamamak icin kapsayiciya bak
            try: s = istek(kap, get={'fields': 'status_code'}, fb=bool(x.get('muzik'))).get('status_code')
            except Exception: s = None
            if s == 'PUBLISHED': d.update(durum='yayinda', not_='cevap gec geldi')
            elif s in ('FINISHED', 'ERROR', 'EXPIRED'): d.update(hata=d.get('hata', 0) + 1, son_hata=str(e)[:500])
            else: d.update(durum='supheli', son_hata=str(e)[:500])
            hata = True; print('HATA', x['ad'], s, e)
    yaz('durum.json', durum)
    if hata: open('HATA_VAR', 'w').close()

if __name__ == '__main__': main()
