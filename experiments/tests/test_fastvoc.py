"""
Equivalence test: experiments/lib/fastvoc.py must reproduce pynktrombone's
Voc sample-for-sample given the same aspiration noise.

    python -m experiments.tests.test_fastvoc
"""
import time

import numpy as np

from pynktrombone.voc import Voc  # import voc first: package has a circular import
import pynktrombone.glottis as glottis_mod
from experiments.lib.fastvoc import BLOCK, synthesize, tract_targets

# (tongue_index, tongue_diameter, lips, velum, freq, tenseness) per segment;
# segments change mid-render, and include a lip closure + release so the
# transient (plosive burst) path is exercised.
SCENARIOS = {
    'held vowel': [(20, 2.5, 1.2, 0.01, 140, 0.6)] * 6,
    'nasal, high pitch': [(14, 3.2, 0.8, 0.35, 240, 0.75)] * 6,
    'changing over time': [(12, 2.1, 1.5, 0.01, 110, 0.5)] * 3
                          + [(28, 3.4, 0.4, 0.2, 200, 0.8)] * 3,
    'lip closure + release': [(20, 2.5, 1.2, 0.01, 140, 0.6)] * 3
                             + [(20, 2.5, 0.0, 0.01, 140, 0.6)] * 6
                             + [(20, 2.5, 1.2, 0.01, 140, 0.6)] * 6,
}


def reference(segments, noise, sr):
    it = iter(noise)
    glottis_mod.random = lambda: next(it)  # glottis draws noise via random()
    voc = Voc(sr)
    out = []
    for ti, td, lips, vel, f, tn in segments:
        voc.set_tract_parameters(trachea=0.6, epiglottis=1.1, velum=vel,
                                 tongue_index=ti, tongue_diameter=td, lips=lips)
        voc.set_glottis_parameters(enable=True, frequency=f)
        voc.tenseness = tn
        out.append(voc.play_chunk())
    return np.concatenate(out)


def fast(segments, noise, sr):
    targets = np.stack([tract_targets(ti, td, lips) for ti, td, lips, *_ in segments])
    col = lambda k: np.array([s[k] for s in segments], dtype=float)
    return synthesize(targets, col(3), col(4), col(5), noise, sr)


def main():
    for sr in (8000, 48000):
        for name, segs in SCENARIOS.items():
            noise = np.random.default_rng(0).random(len(segs) * BLOCK)
            t = time.time(); ref = reference(segs, noise, sr); t_ref = time.time() - t
            fast(segs, noise, sr)  # warm-up / compile
            t = time.time(); got = fast(segs, noise, sr); t_fast = time.time() - t
            err = np.max(np.abs(ref - got))
            assert err < 1e-9, f'{name} @ {sr}: max abs error {err}'
            print(f'PASS  {name:<22} sr={sr:<5} max|err|={err:.1e}  '
                  f'speedup {t_ref / t_fast:,.0f}x')


if __name__ == '__main__':
    main()
