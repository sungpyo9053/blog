#!/usr/bin/env python3
"""reset(seed=42)만 주면 action_space.sample()도 재현될까: Gymnasium 1.4.0 시드 경로의 NumPy 재현 실험.

ros:jazzy-ros-base 이미지에는 gymnasium이 없다(네트워크 차단이라 설치도 불가). 그래서 Gymnasium 1.4.0 소스와
같은 NumPy 호출만 옮긴 최소 모형을 쓴다.
  - utils/seeding.py np_random: SeedSequence(seed) -> PCG64 -> Generator, 음수·비정수 시드 거부
  - spaces/space.py: _np_random=None으로 시작, np_random 첫 접근 때 seed(None)으로 지연 초기화, seed()는 사용 시드 반환
  - spaces/discrete.py sample: start + np_random.integers(n)
  - spaces/box.py sample(유한 구간): np_random.uniform(low, high, shape) -> dtype 변환
  - core.py reset: seed가 정수면 환경 생성기만 다시 만든다(action_space는 건드리지 않는다)
Gymnasium 자체를 실행한 것이 아니다. 모든 측정값은 실행 중 계산해 JSON 줄로 출력한다.
"""
from __future__ import annotations

import itertools
import json
import os
import subprocess
import sys
import time
from fractions import Fraction
from math import comb

import numpy as np


# ---- Gymnasium 1.4.0 시드 경로 모형 -------------------------------------------------
def np_random(seed=None):
    if seed is not None and not (isinstance(seed, int) and 0 <= seed):
        raise ValueError(f"Seed must be a python integer >= 0 or None, actual: {seed!r}")
    seed_seq = np.random.SeedSequence(seed)
    rng = np.random.Generator(np.random.PCG64(seed_seq))
    return rng, seed_seq.entropy


class Space:
    def __init__(self, seed=None):
        self._np_random = None
        if seed is not None:
            self.seed(seed)

    @property
    def np_random(self):
        if self._np_random is None:
            self.seed()
        return self._np_random

    def seed(self, seed=None):
        self._np_random, used = np_random(seed)
        return used


class Discrete(Space):
    def __init__(self, n, start=0, seed=None):
        self.n, self.start = n, start
        super().__init__(seed)

    def sample(self):
        return int(self.start + self.np_random.integers(self.n))


class Box(Space):
    def __init__(self, low, high, shape, dtype=np.float32, seed=None):
        self.low, self.high, self.shape, self.dtype = low, high, shape, dtype
        super().__init__(seed)

    def sample(self):
        return self.np_random.uniform(self.low, self.high, size=self.shape).astype(self.dtype)


class ToyArmEnv:
    """관절 2개 모형. reset은 환경 생성기로 초기 관절각을 뽑는다(Reacher-v5처럼 np_random.uniform)."""

    def __init__(self, action_space):
        self.action_space = action_space
        self._np_random = None

    @property
    def np_random(self):
        if self._np_random is None:
            self._np_random, _ = np_random()
        return self._np_random

    def reset(self, seed=None):
        if seed is not None:
            self._np_random, _ = np_random(seed)
        qpos = self.np_random.uniform(-0.1, 0.1, size=2)
        return [round(float(x), 12) for x in qpos]


def emit(**record):
    print(json.dumps(record, ensure_ascii=False), flush=True)


# ---- 자식 프로세스: 새 프로세스 한 번 = 실험 한 번 ----------------------------------
def child(condition: str, n: int, k: int) -> None:
    space = Box(-1.0, 1.0, (2,)) if condition.startswith("box") else Discrete(n)
    env = ToyArmEnv(space)
    if condition in ("both_seeded", "box_both"):
        env.action_space.seed(42)
    init = env.reset() if condition == "unseeded" else env.reset(seed=42)
    actions = [env.action_space.sample() for _ in range(k)]
    if isinstance(space, Box):
        actions = [a.tobytes().hex() for a in actions]
    print(json.dumps({"init": init, "actions": actions, "pid": os.getpid()}))


def fresh_runs(condition: str, runs: int, n: int, k: int):
    out = []
    for _ in range(runs):
        done = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", condition, str(n), str(k)],
                              capture_output=True, text=True, timeout=30, check=True)
        out.append(json.loads(done.stdout.strip().splitlines()[-1]))
    return out


def summarize_fresh(condition, runs, n, k):
    rows = fresh_runs(condition, runs, n, k)
    inits = [tuple(r["init"]) for r in rows]
    seqs = [tuple(r["actions"]) for r in rows]
    pairs = list(itertools.combinations(range(runs), 2))
    emit(kind="fresh_process", condition=condition, runs=runs, n=n if "box" not in condition else None, k=k,
         distinct_pids=len({r["pid"] for r in rows}),
         distinct_initial_states=len(set(inits)), distinct_action_sequences=len(set(seqs)),
         pairs=len(pairs), identical_action_pairs=sum(seqs[i] == seqs[j] for i, j in pairs),
         first_two_action_sequences=[list(s) for s in seqs[:2]] if "box" not in condition else None,
         initial_state_run1=list(inits[0]))


# ---- 같은 프로세스 안의 구조 확인 ----------------------------------------------------
def structure_checks():
    # (1) 같은 정수 42를 reset과 action_space.seed에 주면 두 생성기 상태가 같은가
    for action_seed in (42, 43):
        env = ToyArmEnv(Discrete(4))
        env.action_space.seed(action_seed)
        env._np_random, _ = np_random(42)  # reset(seed=42)의 생성기 재설정만 (초기 상태 추출 전)
        same_state = env.np_random.bit_generator.state == env.action_space.np_random.bit_generator.state
        env_draw = [int(env.np_random.integers(4)) for _ in range(10)]  # sample()과 같은 스칼라 호출
        act_draw = [env.action_space.sample() for _ in range(10)]
        emit(kind="same_integer_reuse", env_seed=42, action_seed=action_seed, identical_generator_state=same_state,
             env_integers4_first10=env_draw, action_samples_first10=act_draw,
             identical_first10=env_draw == act_draw)

    # (2) reset(seed=42)는 action_space 생성기를 바꾸지 않는가: reset 전후 상태 비교
    env = ToyArmEnv(Discrete(4))
    before = env.action_space.np_random.bit_generator.state  # 여기서 지연 초기화(엔트로피)
    env.reset(seed=42)
    after = env.action_space.np_random.bit_generator.state
    emit(kind="reset_touches_action_rng", action_rng_state_unchanged_by_reset=before == after)

    # (3) action_space.seed(42) 한 번 후 같은 프로세스의 에피소드 1·2 행동열(각 10스텝)
    env = ToyArmEnv(Discrete(4))
    env.action_space.seed(42)
    env.reset(seed=42)
    ep1 = [env.action_space.sample() for _ in range(10)]
    env.reset()
    ep2 = [env.action_space.sample() for _ in range(10)]
    emit(kind="same_process_episodes", ep1=ep1, ep2=ep2, identical=ep1 == ep2)

    # (4) 시드 없이 돌린 실행도 seed()가 돌려준 엔트로피를 기록하면 나중에 재현되는가
    space = Discrete(4)
    used = space.seed()
    seq_a = [space.sample() for _ in range(20)]
    replay = Discrete(4)
    replay.seed(int(used))
    seq_b = [replay.sample() for _ in range(20)]
    emit(kind="record_entropy_replay", entropy_bits=int(used).bit_length(), replay_identical=seq_a == seq_b)

    # (5) 음수 시드 거부
    try:
        np_random(-1)
        rejected = False
    except ValueError:
        rejected = True
    emit(kind="negative_seed", rejected=rejected)


# ---- 거짓 통과 확률: 시드 없는 실행끼리 우연히 같은 행동열이 나오는 빈도 ------------------
def unseeded_seq(n, k):
    space = Discrete(n)  # 매번 새 Space -> SeedSequence(None) = OS 엔트로피, 새 프로세스와 같은 조건
    return tuple(space.sample() for _ in range(k))


def exact_at_least_one(n, k, r):
    big_n = n ** k
    distinct = Fraction(1)
    for i in range(r):
        distinct *= Fraction(big_n - i, big_n)
    return 1 - distinct


def wilson95(hits, trials):
    """관측 비율의 Wilson 95% 신뢰구간(z=1.96). 이론값이 구간 안인지 판정하는 데 쓴다."""
    z = 1.96
    phat = hits / trials
    centre = (phat + z * z / (2 * trials)) / (1 + z * z / trials)
    half = z * ((phat * (1 - phat) / trials + z * z / (4 * trials * trials)) ** 0.5) / (1 + z * z / trials)
    return max(0.0, centre - half), min(1.0, centre + half)


def false_pass_pairs(n, k, trials):
    t0 = time.monotonic()
    hits = sum(unseeded_seq(n, k) == unseeded_seq(n, k) for _ in range(trials))
    p = Fraction(1, n ** k)
    lo, hi = wilson95(hits, trials)
    emit(kind="false_pass_pair", n=n, k=k, trials=trials, matches=hits, observed_rate=round(hits / trials, 6),
         wilson95=[round(lo, 6), round(hi, 6)], theory_rate=float(p), theory_fraction=str(p),
         theory_inside_wilson95=lo <= float(p) <= hi, expected_matches=round(float(p * trials), 4),
         seconds=round(time.monotonic() - t0, 2))


def false_pass_groups(n, k, runs, groups):
    t0 = time.monotonic()
    pair_count = comb(runs, 2)
    any_hit = 0
    total_pairs = 0
    for _ in range(groups):
        seqs = [unseeded_seq(n, k) for _ in range(runs)]
        m = sum(a == b for a, b in itertools.combinations(seqs, 2))
        total_pairs += m
        any_hit += m > 0
    p = Fraction(1, n ** k)
    exact = float(exact_at_least_one(n, k, runs))
    lo, hi = wilson95(any_hit, groups)
    emit(kind="false_pass_group", n=n, k=k, runs=runs, pairs_per_group=pair_count, groups=groups,
         groups_with_any_match=any_hit, observed_any_match_rate=round(any_hit / groups, 6),
         wilson95=[round(lo, 6), round(hi, 6)], theory_any_match_exact=round(exact, 6),
         theory_inside_wilson95=lo <= exact <= hi,
         theory_union_bound=round(float(pair_count * p), 6),
         observed_mean_matching_pairs=round(total_pairs / groups, 6),
         theory_mean_matching_pairs=round(float(pair_count * p), 6),
         seconds=round(time.monotonic() - t0, 2))


def degenerate_discrete1(trials):
    hits = sum(unseeded_seq(1, 10) == unseeded_seq(1, 10) for _ in range(trials))
    emit(kind="discrete1_always_equal", n=1, k=10, trials=trials, matches=hits, observed_rate=hits / trials)


def box_unseeded_pairs(trials, k):
    hits = 0
    for _ in range(trials):
        a, b = Box(-1.0, 1.0, (2,)), Box(-1.0, 1.0, (2,))
        hits += all(np.array_equal(a.sample(), b.sample()) for _ in range(k))
    emit(kind="box_unseeded_pair", shape=[2], dtype="float32", k=k, trials=trials, exact_matches=hits)


def min_k_table():
    rows = []
    for n in (2, 3, 4, 5):
        one = next(k for k in range(1, 64) if Fraction(1, n ** k) < Fraction(1, 100))
        ten = next(k for k in range(1, 64) if 10 * Fraction(1, n ** k) < Fraction(1, 100))
        rows.append({"n": n, "min_k_one_pair_below_1pct": one, "min_k_10pairs_union_below_1pct": ten})
    emit(kind="min_k_table_computed", rows=rows)


def main():
    t0 = time.monotonic()
    emit(kind="environment", python=sys.version.split()[0], numpy=np.__version__,
         bit_generator="PCG64", gymnasium_installed=_has("gymnasium"), rclpy_importable=_has("rclpy"),
         cpu_count=os.cpu_count())
    # 질문 1: 새 프로세스 5개씩, Discrete(4) 10스텝
    summarize_fresh("unseeded", 5, 4, 10)
    summarize_fresh("reset_only", 5, 4, 10)
    summarize_fresh("both_seeded", 5, 4, 10)
    summarize_fresh("box_reset_only", 5, 2, 10)
    summarize_fresh("box_both", 5, 2, 10)
    structure_checks()
    # 질문 2: "두 번 돌려 같았다"가 시드 없이도 통과하는 빈도
    false_pass_pairs(2, 3, 40000)
    false_pass_pairs(2, 7, 40000)
    false_pass_pairs(4, 3, 40000)
    false_pass_pairs(4, 10, 40000)
    false_pass_groups(2, 3, 5, 4000)
    false_pass_groups(2, 7, 5, 4000)
    false_pass_groups(2, 10, 5, 4000)
    degenerate_discrete1(2000)
    box_unseeded_pairs(2000, 10)
    min_k_table()
    emit(kind="done", total_seconds=round(time.monotonic() - t0, 2))


def _has(module):
    try:
        __import__(module)
        return True
    except ImportError:
        return False


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--child":
        child(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    else:
        main()
