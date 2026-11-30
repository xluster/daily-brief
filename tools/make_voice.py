#!/usr/bin/env python3
"""Fabrique kettlebell/voix.js : une phrase = un MP3 en base64 (synthèse Piper, voix fr_FR siwis, CC BY 4.0).

Usage : python3 tools/make_voice.py lignes.json modele.onnx
  lignes.json : la liste renvoyée par window.KB_LINES() dans la page (console du navigateur).
  modele.onnx : voix Piper fr siwis medium (le .onnx.json doit être à côté).
Les phrases déjà présentes dans voix.js sont reprises telles quelles ; seules les nouvelles sont synthétisées.
Les phrases qui ne sont plus utilisées sont retirées. Nécessite piper-tts (pip) et ffmpeg.
"""
import base64, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'kettlebell', 'voix.js')
HEAD = '/* Voix des séances : phrases enregistrées (synthèse Piper, voix fr_FR siwis, CC BY 4.0). Fichier généré par tools/make_voice.py. */\n'

def main(lines_path, model):
    lines = json.load(open(lines_path, encoding='utf-8'))
    old = {}
    if os.path.exists(OUT):
        m = re.search(r'window\.KB_VOIX=(\{.*\});?\s*$', open(OUT, encoding='utf-8').read(), re.S)
        if m: old = json.loads(m.group(1))
    out, made = {}, 0
    with tempfile.TemporaryDirectory() as tmp:
        wav, mp3 = os.path.join(tmp, 'a.wav'), os.path.join(tmp, 'a.mp3')
        for k in lines:
            if k in old: out[k] = old[k]; continue
            subprocess.run([sys.executable, '-m', 'piper', '-m', model, '-f', wav], input=k.encode('utf-8'), check=True, capture_output=True)
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-ac', '1', '-ar', '22050', '-b:a', '40k', mp3], check=True)
            out[k] = base64.b64encode(open(mp3, 'rb').read()).decode('ascii'); made += 1
            print('+', k)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(HEAD + 'window.KB_VOIX=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(f'{len(out)} phrases, {made} nouvelles, {len(set(old) - set(out))} retirées')

if __name__ == '__main__':
    main(*sys.argv[1:3])
