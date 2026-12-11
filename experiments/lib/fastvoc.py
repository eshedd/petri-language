"""
Numba port of the pynktrombone Voc (glottis + tract + nose + transients).

Sample-for-sample equivalent to pynktrombone/voc.py when given the same
aspiration-noise sequence (see experiments/tests/test_fastvoc.py), but
compiled, and driven by per-block control arrays so articulation, pitch and
tenseness can change over time.

Controls are given per block of BLOCK samples (the original's control rate):
    targets  (B, 44)  target tract diameters, see tract_targets()
    velum    (B,)     velum target (nasal opening)
    freq     (B,)     glottal frequency, Hz
    tense    (B,)     glottal tenseness, 0..1
    noise    (B*BLOCK,)  uniform [0, 1) draws for aspiration noise

Glottal frequency/tenseness changes take effect at the next glottal period,
as in the original.
"""
import math

import numpy as np
from numba import njit

BLOCK = 512
N = 44
NOSE_LEN = 28
NOSE_START = 17
TIP_START = 32
LIP_START = 39
EPIGLOTTIS_START = 6
MAX_TRANSIENTS = 4


@njit(cache=True)
def _move_towards(current, target, amt_up, amt_down):
    if current < target:
        return min(current + amt_up, target)
    return max(current - amt_down, target)


@njit(cache=True)
def _glottis_setup(freq, tenseness, st):
    '''st: [waveform_length, Te, epsilon, shift, delta, E0, alpha, omega]'''
    Rd = 3 * (1 - tenseness)
    st[0] = 1.0 / freq
    if Rd < 0.5:
        Rd = 0.5
    if Rd > 2.7:
        Rd = 2.7
    Ra = -0.01 + 0.048 * Rd
    Rk = 0.224 + 0.118 * Rd
    Rg = (Rk / 4) * (0.5 + 1.2 * Rk) / (0.11 * Rd - Ra * (0.5 + 1.2 * Rk))
    Ta = Ra
    Tp = 1.0 / (2 * Rg)
    Te = Tp + Tp * Rk
    epsilon = 1.0 / Ta
    shift = math.exp(-epsilon * (1 - Te))
    delta = 1 - shift
    rhs = ((1.0 / epsilon) * (shift - 1) + (1 - Te) * shift) / delta
    lower = -(Te - Tp) / 2 + rhs
    upper = -lower
    omega = math.pi / Tp
    s = math.sin(omega * Te)
    y = -math.pi * s * upper / (Tp * 2)
    alpha = math.log(y) / (Tp / 2 - Te)
    E0 = -1 / (s * math.exp(alpha * Te))
    st[1] = Te
    st[2] = epsilon
    st[3] = shift
    st[4] = delta
    st[5] = E0
    st[6] = alpha
    st[7] = omega


# Loss constants of the original Pink Trombone
GLOTTAL_REFLECTION = 0.75
LIP_REFLECTION = -0.85
WALL_DAMPING = 0.999   # per half-sample step, applied to both waves


def synthesize(targets, velum, freq, tense, noise, sr, source=None,
               glottal_reflection=GLOTTAL_REFLECTION,
               lip_reflection=LIP_REFLECTION, wall_damping=WALL_DAMPING,
               init_at_target=False):
    '''
    Render audio from per-block controls (see module docstring). If
    `source` is given (length n_blocks*BLOCK), it replaces the glottal
    source sample-for-sample. Used to measure the tract's impulse response.
    If `init_at_target`, the tract and velum start at the first block's
    targets instead of the original's rest shape (no movement transient).
    '''
    use_ext = source is not None
    ext = np.asarray(source, dtype=np.float64) if use_ext else np.zeros(1)
    return _synthesize(targets, velum, freq, tense, noise, float(sr), ext,
                       use_ext, float(glottal_reflection),
                       float(lip_reflection), float(wall_damping),
                       bool(init_at_target))


@njit(cache=True)
def _synthesize(targets, velum, freq, tense, noise, sr, ext, use_ext,
                glottal_reflection, lip_reflection, wall_damping,
                init_at_target):
    n_blocks = targets.shape[0]
    out = np.zeros(n_blocks * BLOCK)
    T = 1.0 / sr
    block_time = BLOCK / sr
    movement_speed = 15.0

    # ---- glottis state (initialized with defaults, as in Glottis.__init__)
    gst = np.zeros(8)
    _glottis_setup(140.0, 0.6, gst)
    time_in_waveform = 0.0

    # ---- tract state
    diameter = np.zeros(N)
    for i in range(N):
        if i < 7 * N / 44 - 0.5:
            diameter[i] = 0.6
        elif i < 12 * N / 44:
            diameter[i] = 1.1
        else:
            diameter[i] = 1.5
    if init_at_target:
        for i in range(N):
            diameter[i] = targets[0, i]
    R = np.zeros(N)
    L = np.zeros(N)
    A = np.zeros(N)
    reflection = np.zeros(N + 1)
    new_reflection = np.zeros(N + 1)
    jL = np.zeros(N + 1)
    jR = np.zeros(N + 1)
    noseL = np.zeros(NOSE_LEN)
    noseR = np.zeros(NOSE_LEN)
    njL = np.zeros(NOSE_LEN + 1)
    njR = np.zeros(NOSE_LEN + 1)
    nose_reflection = np.zeros(NOSE_LEN + 1)
    nose_diameter = np.zeros(NOSE_LEN)
    noseA = np.zeros(NOSE_LEN)
    refl_left = 0.0
    refl_right = 0.0
    refl_nose = 0.0
    new_refl_left = 0.0
    new_refl_right = 0.0
    new_refl_nose = 0.0
    last_obstruction = -1

    # transient pool (linked list over fixed slots; slot index == id)
    t_pos = np.zeros(MAX_TRANSIENTS, dtype=np.int64)
    t_alive = np.zeros(MAX_TRANSIENTS)
    t_life = np.zeros(MAX_TRANSIENTS)
    t_strength = np.zeros(MAX_TRANSIENTS)
    t_exp = np.zeros(MAX_TRANSIENTS)
    t_free = np.ones(MAX_TRANSIENTS, dtype=np.int64)
    t_next = -np.ones(MAX_TRANSIENTS, dtype=np.int64)
    t_root = -1
    t_size = 0
    t_next_free = 0

    for i in range(NOSE_LEN):
        d = 2 * (i / NOSE_LEN)
        if d < 1:
            dd = 0.4 + 1.6 * d
        else:
            dd = 0.5 + 1.5 * (2 - d)
        nose_diameter[i] = min(dd, 1.9)

    # calculate_reflections() at init (noseA still zero here, as in original)
    for i in range(N):
        A[i] = diameter[i] * diameter[i]
    for i in range(1, N):
        reflection[i] = new_reflection[i]
        if A[i] == 0:
            new_reflection[i] = 0.999
        else:
            new_reflection[i] = (A[i - 1] - A[i]) / (A[i - 1] + A[i])
    refl_left = new_refl_left
    refl_right = new_refl_right
    refl_nose = new_refl_nose
    s_ = A[NOSE_START] + A[NOSE_START + 1] + noseA[0]
    new_refl_left = (2 * A[NOSE_START] - s_) / s_
    new_refl_right = (2 * A[NOSE_START + 1] - s_) / s_
    new_refl_nose = (2 * noseA[0] - s_) / s_
    # calculate_nose_reflections()
    for i in range(NOSE_LEN):
        noseA[i] = nose_diameter[i] * nose_diameter[i]
    for i in range(1, NOSE_LEN):
        nose_reflection[i] = (noseA[i - 1] - noseA[i]) / (noseA[i - 1] + noseA[i])
    nose_diameter[0] = velum[0] if init_at_target else 0.01

    g_freq = 140.0
    g_tense = 0.6

    for b in range(n_blocks):
        g_freq = freq[b]
        g_tense = tense[b]
        target = targets[b]
        velum_target = velum[b]

        # ---- tract.reshape()
        current_obstruction = -1
        amount = block_time * movement_speed
        for i in range(N):
            if diameter[i] < 0.001:
                current_obstruction = i
            if i < NOSE_START:
                slow_return = 0.6
            elif i >= TIP_START:
                slow_return = 1.0
            else:
                slow_return = 0.6 + 0.4 * (i - NOSE_START) / (TIP_START - NOSE_START)
            diameter[i] = _move_towards(diameter[i], target[i],
                                        slow_return * amount, 2 * amount)
        if last_obstruction > -1 and current_obstruction == -1 and noseA[0] < 0.05:
            # tpool.append(last_obstruction)
            if t_size != MAX_TRANSIENTS:
                fid = t_next_free
                if fid == -1:
                    for k in range(MAX_TRANSIENTS):
                        if t_free[k] == 1:
                            fid = k
                            break
                if fid != -1:
                    t_next[fid] = t_root
                    t_root = fid
                    t_size += 1
                    t_free[fid] = 0
                    t_alive[fid] = 0.0
                    t_life[fid] = 0.2
                    t_strength[fid] = 0.3
                    t_exp[fid] = 200.0
                    t_pos[fid] = last_obstruction
                    t_next_free = -1
        last_obstruction = current_obstruction
        nose_diameter[0] = _move_towards(nose_diameter[0], velum_target,
                                         amount * 0.25, amount * 0.1)
        noseA[0] = nose_diameter[0] * nose_diameter[0]

        # ---- tract.calculate_reflections()
        for i in range(N):
            A[i] = diameter[i] * diameter[i]
        for i in range(1, N):
            reflection[i] = new_reflection[i]
            if A[i] == 0:
                new_reflection[i] = 0.999
            else:
                new_reflection[i] = (A[i - 1] - A[i]) / (A[i - 1] + A[i])
        refl_left = new_refl_left
        refl_right = new_refl_right
        refl_nose = new_refl_nose
        s_ = A[NOSE_START] + A[NOSE_START + 1] + noseA[0]
        new_refl_left = (2 * A[NOSE_START] - s_) / s_
        new_refl_right = (2 * A[NOSE_START + 1] - s_) / s_
        new_refl_nose = (2 * noseA[0] - s_) / s_

        for j in range(BLOCK):
            # ---- glottis.compute()
            time_in_waveform += T
            if time_in_waveform > gst[0]:
                time_in_waveform -= gst[0]
                _glottis_setup(g_freq, g_tense, gst)
            t = time_in_waveform / gst[0]
            if t > gst[1]:
                glot = (-math.exp(-gst[2] * (t - gst[1])) + gst[3]) / gst[4]
            else:
                glot = gst[5] * math.exp(gst[6] * t) * math.sin(gst[7] * t)
            u = noise[b * BLOCK + j]
            glot += (1 - math.sqrt(g_tense)) * 0.3 * (2.0 * u - 1) * 0.2
            if use_ext:
                glot = ext[b * BLOCK + j]

            vocal_output = 0.0
            for half in range(2):
                lmbd = (j + 0.5 * half) / BLOCK

                # ---- transients
                cur = t_root
                current_size = t_size
                for _ in range(current_size):
                    if cur == -1:
                        break
                    amp = t_strength[cur] * 2.0 ** (-t_exp[cur] * t_alive[cur])
                    L[t_pos[cur]] += amp * 0.5
                    R[t_pos[cur]] += amp * 0.5
                    t_alive[cur] += T * 0.5
                    if t_alive[cur] > t_life[cur]:
                        # pool.remove(cur)
                        t_next_free = cur
                        if cur == t_root:
                            t_root = t_next[cur]
                            t_size -= 1
                        else:
                            m = t_root
                            for _k in range(t_size):
                                nx = t_next[m]
                                if nx == -1:
                                    break
                                if nx == cur:
                                    t_size -= 1
                                    t_free[nx] = 1
                                    t_next[m] = t_next[nx]
                                    break
                                m = nx
                    cur = t_next[cur]

                jR[0] = L[0] * glottal_reflection + glot
                jL[N] = R[N - 1] * lip_reflection
                for i in range(1, N):
                    r = reflection[i] * (1 - lmbd) + new_reflection[i] * lmbd
                    w = r * (R[i - 1] + L[i])
                    jR[i] = R[i - 1] - w
                    jL[i] = L[i] + w
                i = NOSE_START
                r = new_refl_left * (1 - lmbd) + refl_left * lmbd
                jL[i] = r * R[i - 1] + (1 + r) * (noseL[0] + L[i])
                r = new_refl_right * (1 - lmbd) + refl_right * lmbd
                jR[i] = r * L[i] + (1 + r) * (R[i - 1] + noseL[0])
                r = new_refl_nose * (1 - lmbd) + refl_nose * lmbd
                njR[0] = r * noseL[0] + (1 + r) * (L[i] + R[i - 1])
                for i in range(N):
                    R[i] = jR[i] * wall_damping
                    L[i] = jL[i + 1] * wall_damping
                lip_output = R[N - 1]
                njL[NOSE_LEN] = noseR[NOSE_LEN - 1] * lip_reflection
                for i in range(1, NOSE_LEN):
                    w = nose_reflection[i] * (noseR[i - 1] + noseL[i])
                    njR[i] = noseR[i - 1] - w
                    njL[i] = noseL[i] + w
                for i in range(NOSE_LEN):
                    noseR[i] = njR[i]
                    noseL[i] = njL[i + 1]
                nose_output = noseR[NOSE_LEN - 1]
                vocal_output += lip_output + nose_output
            out[b * BLOCK + j] = vocal_output * 0.125
    return out


def tract_targets(tongue_index, tongue_diameter, lips,
                  trachea=0.6, epiglottis=1.1) -> np.ndarray:
    '''
    Target diameters for one articulation, matching
    Voc.set_tract_parameters (trachea, epiglottis, tongue curve, lips).
    '''
    d = np.empty(N)
    d[:EPIGLOTTIS_START] = trachea
    d[EPIGLOTTIS_START:12] = epiglottis
    blade_start, lip_start, tip_start = 10, 39, 32
    for i in range(blade_start, lip_start):
        t = 1.1 * np.pi * float(tongue_index - i) / (tip_start - blade_start)
        fixed = 2 + (tongue_diameter - 2) / 1.5
        curve = (1.5 - fixed) * math.cos(t)
        if i == blade_start - 2 or i == lip_start - 1:
            curve *= 0.8
        if i == blade_start or i == lip_start - 2:
            curve *= 0.94
        d[i] = 1.5 - curve
    d[LIP_START:] = lips
    return d
