"""
Equivalence test: the compiled ear (experiments/lib/ear.py) must match the
frozen reference ear (experiments/tests/reference_ear.py) on the same audio.

    python -m experiments.tests.test_ear
"""
import time

import numpy as np

from experiments.lib import ear
from experiments.lib.synth import SAMPLE_RATE, Articulation, add_noise, render
from experiments.tests import reference_ear as ref


def main():
    rng = np.random.default_rng(0)
    clips = []
    for i in range(60):
        a = Articulation.random(rng)
        x = ear.to_ear_rate(render(a, seed=i), SAMPLE_RATE)
        clips.append(add_noise(x, [None, 20, 10, 5, 0][i % 5], rng))

    ear.hear(clips[0], ear.EAR_SR)  # compile
    worst = {}
    for name, f_new, f_ref in [
        ('lpc_cepstrum', lambda x: ear.lpc_cepstrum(x, ear.EAR_SR),
         lambda x: ref.lpc_cepstrum(x, ref.EAR_SR)),
        ('estimate_f0', lambda x: ear.estimate_f0(x, ear.EAR_SR),
         lambda x: ref.estimate_f0(x, ref.EAR_SR)),
        ('hear', lambda x: ear.hear(x, ear.EAR_SR),
         lambda x: ref.hear(x, ref.EAR_SR)),
        ('mfcc', lambda x: ear.mfcc(x, ear.EAR_SR),
         lambda x: ref.mfcc(x, ref.EAR_SR)),
    ]:
        t = time.perf_counter(); new = [f_new(x) for x in clips]; t_new = time.perf_counter() - t
        t = time.perf_counter(); old = [f_ref(x) for x in clips]; t_old = time.perf_counter() - t
        err = max(float(np.max(np.abs(np.asarray(n) - np.asarray(o)) / (np.abs(o) + 1)))
                  for n, o in zip(new, old))
        assert err < 1e-8, f'{name}: max relative error {err}'
        print(f'PASS  {name:<13} max rel err {err:.1e}   '
              f'{1000 * t_new / len(clips):.2f} ms vs {1000 * t_old / len(clips):.2f} ms '
              f'({t_old / t_new:.1f}x)')


if __name__ == '__main__':
    main()
