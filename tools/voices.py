"""Record the spoken lines of the campaign (js/missions.js) as voice/<id>.mp3 and list them in js/voices.js.

    pip install kokoro-onnx soundfile            (Python 3.10 or later; ffmpeg must be installed)
    python3 tools/voices.py <folder with kokoro-v1.0.onnx and voices-v1.0.bin> [--all]

The two model files: https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
The voices are made by Kokoro-82M (Apache 2.0). A line that is already recorded is left alone unless --all is given, so after a change to the
script only the new lines are made. A line without a recording is read by the browser's own voice. "Commander {name}" is spoken as "Commander".
"""
import hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHO = 'brandt|sami|kadlec|lund|echo'
SR = 24000
RADIO = 'highpass=f=220,lowpass=f=5200,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,equalizer=f=2200:t=q:w=1:g=3'
ECHO = 'highpass=f=120,lowpass=f=4200,aecho=0.8:0.6:70|190:0.35|0.22,acompressor=threshold=-20dB:ratio=3'
# character: blend of voices, language, speed, pitch, sound of the line
VOICES = {
    'brandt': ({'bf_emma': .6, 'bf_isabella': .4}, 'en-gb', .98, .93, RADIO),
    'sami': ({'am_puck': .5, 'am_michael': .5}, 'en-us', 1.04, 1, RADIO),
    'kadlec': ({'af_kore': .6, 'af_bella': .4}, 'en-us', 1, .88, RADIO),
    'lund': ({'bf_lily': .6, 'af_nicole': .4}, 'en-gb', .95, 1, RADIO),
    'echo': ({'bf_emma': .35, 'am_michael': .65}, 'en-gb', .86, .84, ECHO)}
# how to say what is written differently
SAY = [('Commander {name}', 'Commander'), ('0600', 'oh six hundred'), ('\u2019', "'"), ('Marshal', 'Marshall')]


def line_id(who, text):
    """the same as voxId in js/campaign.js: FNV-1a of 'who|text' as written in missions.js"""
    h = 0x811c9dc5
    for b in (who + '|' + text).encode('utf-16-le')[::2]:  # low byte of every character
        h = (h ^ b) * 0x01000193 & 0xffffffff
    return '%08x' % h


def lines():
    """{mission: [(who, text)]}, in the order of the script"""
    src = open(os.path.join(ROOT, 'js', 'missions.js'), encoding='utf-8').read()
    unesc = lambda s: re.sub(r'\\(u[0-9a-f]{4}|.)', lambda m: chr(int(m[1][1:], 16)) if len(m[1]) > 1 else m[1], s, flags=re.I)
    parts = re.split(r"\{key:'(\w+)',no:", src)
    out = {}
    for key, body in zip(parts[1::2], parts[2::2]):
        L = out[key] = []
        for m in re.finditer(r"'(%s)',(?:'((?:[^'\\]|\\.)*)'|\[((?:'(?:[^'\\]|\\.)*',?)+)\])" % WHO, body):
            for t in [m[2]] if m[2] is not None else re.findall(r"'((?:[^'\\]|\\.)*)'", m[3]):
                if ' ' in t and (m[1], unesc(t)) not in L: L.append((m[1], unesc(t)))
    return out


def main():
    folder, every = sys.argv[1], '--all' in sys.argv
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(folder, 'kokoro-v1.0.onnx'), os.path.join(folder, 'voices-v1.0.bin'))
    style = {w: sum(k.get_voice_style(v) * a for v, a in V[0].items()) for w, V in VOICES.items()}
    os.makedirs(os.path.join(ROOT, 'voice'), exist_ok=True)
    script = lines()

    def record(job):
        who, text = job
        _, lang, speed, pitch, sound = VOICES[who]
        dst = os.path.join(ROOT, 'voice', line_id(who, text) + '.mp3')
        if every or not os.path.exists(dst):
            for a, b in SAY: text = text.replace(a, b)
            a, _ = k.create(text, voice=style[who], speed=speed / pitch, lang=lang)
            with tempfile.NamedTemporaryFile(suffix='.wav') as f:
                sf.write(f.name, a, SR)
                af = f'asetrate={int(SR * pitch)},aresample={SR},{sound},loudnorm=I=-17:TP=-2,aresample={SR}'
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-af', af, '-ac', '1', '-b:a', '56k', '-map_metadata', '-1', dst], check=True)
        sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst]))
        return line_id(who, text_of(job)), [round(sec, 2), hashlib.sha1(open(dst, 'rb').read()).hexdigest()[:8]]

    text_of = lambda job: job[1]
    jobs = list(dict.fromkeys(j for L in script.values() for j in L))
    with ThreadPoolExecutor(2) as ex: rec = dict(ex.map(record, jobs))
    if len(rec) != len(jobs): sys.exit('two lines have the same id')
    for f in os.listdir(os.path.join(ROOT, 'voice')):
        if f.endswith('.mp3') and f[:-4] not in rec: os.remove(os.path.join(ROOT, 'voice', f))
    with open(os.path.join(ROOT, 'js', 'voices.js'), 'w') as f:
        f.write("'use strict';\n/* made by tools/voices.py. VOX: recorded line -> [seconds, version]; VOX_MIS: mission -> its lines */\n")
        f.write('const VOX=' + json.dumps(rec, separators=(',', ':')) + ';\n')
        f.write('const VOX_MIS=' + json.dumps({m: [line_id(*j) for j in L] for m, L in script.items()}, separators=(',', ':')) + ';\n')
    print(len(jobs), 'lines,', round(sum(r[0] for r in rec.values())), 'seconds')


if __name__ == '__main__': main()
