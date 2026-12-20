"""Check both clocks at all shot boundaries and measure the continuous orbit."""
import math
import runpy
from pathlib import Path

film = Path(__file__).resolve().parents[1] / 'film'
ref = runpy.run_path(str(film / 'fps24/direct.py'))
new = runpy.run_path(str(film / 'fps60/direct.py'))
codes = [3, 4, 7, 12, 13, 14, 15, 10, 16, 11]
assert ref['bounds'] == new['bounds']
assert new['timings'] == [0, 270, 473, 675, 885, 1035, 1185, 1335, 1530, 2280, 2520]
assert ref['bounds'][-1] == 42 * 24
angles = []
for i, code in enumerate(codes):
    a, b = new['timings'][i:i+2]
    x, y = ref['bounds'][i:i+2]
    assert ref['frame'](x) == new['take'](a)[:4]
    assert ref['frame'](y - 1) == new['take'](b - 1)[:4]
    prev = -1
    for j in range(a, b):
        k, pos, target, lens, t = new['take'](j)
        assert k == code and x <= t < y and t > prev
        assert math.dist(pos, target) > 0 and lens > 0
        prev = t
        if code == 16:
            angles.append(math.atan2(pos[0], 15.75 - pos[1]))
delta = [math.remainder(b-a, math.tau) for a, b in zip(angles, angles[1:])]
assert len(angles) == 750 and min(delta) > 0
assert math.isclose(sum(delta), math.tau, abs_tol=1e-7)
print('10 shots, 1008 / 2520 frames, matching endpoints, 360° continuous orbit')
