"""
Hillenbrand, Getty, Clark & Wheeler 1995 (JASA 97:3099) vowel data, as
distributed with permission at github.com/santiagobarreda/hillenbrand_et_al_1995
(MIT licence). Files are read as plain numbers from
experiments/data/hillenbrand1995/.

bigdata.dat: per token, duration (ms), f0 and F1-F3 at "steady state", and
F1-F3 at 10%, 20%, ..., 80% of vowel duration (0 = not measurable).
iddata.dat: labels from 20 listeners per token.
"""
from pathlib import Path

import numpy as np

DIR = Path(__file__).resolve().parents[1] / 'data' / 'hillenbrand1995'
VOWELS = ['iy', 'ih', 'ei', 'eh', 'ae', 'ah', 'aw', 'oa', 'oo', 'uw', 'uh', 'er']
TIMES = np.arange(1, 9) / 10.0          # 10% .. 80%


def load(group='m'):
    '''Tokens of one talker group ('m', 'w', 'b', 'g') with complete tracks:
    list of dict(name, talker, vowel, dur_s, f0, steady (3,), track (8, 3)).'''
    out = []
    for line in (DIR / 'bigdata.dat').read_text().splitlines():
        parts = line.split()
        if len(parts) != 30 or not parts[0][:1] == group or not parts[0][1:3].isdigit():
            continue
        name = parts[0]
        v = name[3:5]
        v = 'ei' if v == 'ey' else v
        nums = np.array([float(x) for x in parts[1:]])
        steady, track = nums[2:5], nums[5:].reshape(8, 3)
        if v not in VOWELS or np.any(steady == 0) or np.any(track == 0) or nums[1] == 0:
            continue
        out.append(dict(name=name, talker=name[:3], vowel=v, dur_s=nums[0] / 1000,
                        f0=nums[1], steady=steady, track=track))
    return out


def human_id(group='m'):
    '''Listener percent-correct per token name (without extension).'''
    out = {}
    for line in (DIR / 'iddata.dat').read_text().splitlines():
        parts = line.split()
        if parts and parts[0][:1] == group and parts[0].endswith('.w'):
            try:
                out[parts[0][:-2]] = float(parts[1])
            except ValueError:
                pass
    return out
