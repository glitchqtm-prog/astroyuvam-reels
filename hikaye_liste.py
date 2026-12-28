"""Su an yayinda olan hikayeleri sayar (yalnizca okur)."""
from paylas import istek, uid
d = istek(f'{uid()}/stories', get={'fields': 'id,timestamp,media_type'}).get('data', [])
print('AKTIF HIKAYE:', len(d), [x['timestamp'] for x in d])
p = istek(uid(), get={'fields': 'username,follows_count,followers_count,media_count'})
print('AKTIF PROFIL:', p.get('username'), 'takip', p.get('follows_count'), 'takipci', p.get('followers_count'), 'gonderi', p.get('media_count'))
