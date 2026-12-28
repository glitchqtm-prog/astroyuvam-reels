"""Aday parcalari olcer (yalnizca okur): soz var mi, tempo, ses gucu. Sonuc yalniz gunluge yazilir."""
import os, subprocess, paylas, numpy as np, librosa
from faster_whisper import WhisperModel
M = WhisperModel('small', device='cpu', compute_type='int8')
for i in os.environ['IDLER'].split(','):
    if not i.strip().isdigit(): continue
    a = paylas.istek(i.strip(), get={'user_id': paylas.fb_uid()}, fb=True)
    u = a.get('download_url')
    if not u: print(i, a.get('title'), 'onizleme yok'); continue
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-t', '40', '-i', u, '-ac', '1', '-ar', '16000', '/tmp/a.wav'], check=True, timeout=90)
    y, sr = librosa.load('/tmp/a.wav', sr=16000)
    s, _ = M.transcribe(y.astype('float32'), vad_filter=False, condition_on_previous_text=False)
    s = list(s); t = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0])
    db = [round(20*np.log10(np.sqrt(np.mean(y[k:k+sr*4]**2))+1e-6)) for k in range(0, len(y)-sr*4+1, sr*4)]
    maj = librosa.feature.chroma_cqt(y=y, sr=sr).mean(1)
    print('OLC', i, a.get('title'), '|', a.get('display_artist'), '| tempo', round(t), '| parlaklik', round(float(librosa.feature.spectral_centroid(y=y, sr=sr).mean())), '| dB/4sn', db, '| soz', [(round(x.no_speech_prob, 2), round(x.avg_logprob, 2), x.text.strip()[:40]) for x in s][:4], flush=True)
