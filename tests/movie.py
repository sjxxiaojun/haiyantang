"""Validate the delivered file, including decoding, cadence, audio and cut points."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile

def read(*args):
    return subprocess.check_output(args)

path, fps, master = sys.argv[1:]
fps = int(fps)
d = json.loads(read('ffprobe','-v','error','-show_streams','-of','json',path))
v, a = d['streams']
w = {60:2560,24:1920}[fps]
assert (v['width'], v['height']) == (w, w//2)
assert v['codec_name'] == 'h264' and v['color_space'] == 'bt709'
assert int(v['nb_frames']) == fps * 42 and Fraction(v['avg_frame_rate']) == fps
assert float(v['duration']) == float(a['duration']) == 42
assert a['codec_name'] == 'aac' and (a['sample_rate'],a['channels']) == ('48000',2)
pts = sorted(map(int, read('ffprobe','-v','error','-select_streams','v:0',
                           '-show_entries','packet=pts','-of','csv=p=0',path).split()))
assert [p*Fraction(v['time_base']) for p in pts] == [Fraction(i,fps) for i in range(42*fps)]

def audio(p):
    return read('ffmpeg','-v','error','-i',p,'-map','0:a:0','-c','copy','-f','adts','-')
assert audio(master) == audio(path), 'The master AAC stream changed'
with tempfile.TemporaryDirectory(dir='.') as tmp:
    log = Path(tmp) / 'stats.txt'
    vf = f'scale=480:240:flags=bicubic,signalstats,metadata=mode=print:file={log}'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','6','-i',path,
                    '-filter_threads','3','-vf',vf,'-f','null','-'],check=True)
    diffs = [float(s.split('=')[1]) for s in log.read_text().splitlines() if 'YDIF=' in s]
assert len(diffs) == 42*fps and min(diffs[1:]) > 0, 'Missing or duplicated image'
cuts = sorted(sorted(range(1,len(diffs)),key=diffs.__getitem__)[-9:])
print(f"{w} × {w//2}, {fps} fps, {len(diffs)} frames, 42 s, original stereo AAC, no repeated frame")
print('Nine largest luminance changes:',cuts)
expected = ([270,473,675,885,1035,1185,1335,1530,2280] if fps == 60
            else [108,189,270,354,414,474,534,612,912])
if cuts != expected:
    print('Inspect the edit manually. Expected shot boundaries:',expected)
