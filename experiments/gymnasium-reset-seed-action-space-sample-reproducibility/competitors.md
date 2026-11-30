# 경쟁 글 대비 차별점: gymnasium-reset-seed-action-space-sample-reproducibility

모두 2026-11-30 직접 열어 확인했다(Medium의 gautsoni 글은 403으로 읽지 못해 제외).

1. [PyShine — Gymnasium: A Source Tour of the Reinforcement Learning API That Replaced Gym](https://pyshine.com/gymnasium/) (2026-10-26)
   - 다루는 것: Gymnasium API 구조 해설. 첫 스크립트에서 `env.reset(seed=42)` 후 `env.action_space.sample()` 루프를 보여 준다.
   - 빠졌거나 틀린 것: "the seed argument makes the episode reproducible"라고 적었지만 해당 스크립트는 `action_space.seed`를 호출하지 않는다. 행동이 매번 달라 에피소드 궤적은 재현되지 않는다. 재현되는 것은 초기 상태까지다(core.py·space.py 근거). 이 글이 바로잡을 오해의 전형이다.
   - 이 글이 더할 것: 소스 줄 근거로 "재현되는 범위"를 구분한다. NumPy 경로 모의 실측으로 reset만 준 조건의 행동열 불일치를 보인다.
2. [Tensorlake Docs — agentic RL reproducible env](https://docs.tensorlake.ai/sandboxes/agentic-rl-reproducible-env)
   - 다루는 것: `env.reset(seed=seed)`와 `env.action_space.seed(seed)` 두 호출이 필요하다고 명시한다. 같은 설정으로 두 번 실행해 `assert result_a.trajectory == result_b.trajectory`로 검증하는 패턴(CartPole 30스텝)을 보여 준다.
   - 빠졌거나 틀린 것: "두 번 돌려 같으면 통과"가 시드 없이도 통과할 확률은 다루지 않는다. 비교 길이를 정하는 기준, 음성 대조군도 없다. "reset(seed)가 observation and transition RNG를 시드한다"는 표현은 실제로는 환경 `np_random` 하나다(core.py L171).
   - 이 글이 더할 것: (1/n)^k 거짓 통과 확률, 1% 기준 최소 스텝, 다중 실행 쌍 비교 시 위험 증가(k=7에서 약 7.6%), 실측 빈도 비교.
3. [Harald Carlens — Reproducibility issues using OpenAI Gym](https://harald.co/2019/07/30/reproducibility-issues-using-openai-gym/) (2019-07-30)
   - 다루는 것: PyTorch·NumPy·random·env를 다 시드해도 `action_space.sample()`이 달랐고, `env.action_space.seed(RANDOM_SEED)`가 빠져 있었다는 경험.
   - 빠졌거나 틀린 것: 옛 OpenAI Gym(`env.seed`) 기준이라 Gymnasium의 `reset(seed=)` API와 다르다. 왜 분리돼 있는지 소스 수준 설명이 없고, 검증 기준·확률도 없다.
   - 이 글이 더할 것: 현행 Gymnasium 1.4.0 고정 commit 소스 근거, 지연 초기화 구조, 검증 설계 기준.
4. [openai/gym Issue #681 — env.action_space.sample() doesn't follow env.seed()?](https://github.com/openai/gym/issues/681) (2017-08-08 개설)
   - 다루는 것: 같은 시드에서 `[1, 0, 2, 2]` vs `[0, 3, 2, 1]`처럼 행동이 달랐다는 보고. 유지보수자들이 Space는 별도 생성기를 쓴다고 답하고, 2022-03-04 답변에서 `np_random`은 필요할 때까지 초기화되지 않으며 `env.action_space.seed()`를 쓰라고 안내한다.
   - 빠졌거나 틀린 것: 옛 gym API 중심이고 답이 버전별로 흩어져 있다(`gym.spaces.prng.seed`, `action_space.np_random.seed` 등 현재는 쓰지 않는 방법 포함). 이 보고의 4스텝 비교 자체가 Discrete(4)라면 시드 없이도 1/256 확률로 같을 수 있다는 관점은 없다.
   - 이 글이 더할 것: 현행 API 하나로 정리하고, 몇 스텝을 비교해야 "달랐다/같았다"가 증거가 되는지 기준을 준다.
5. [Kevin McAleer — Your First Gymnasium Environment (kevsrobots)](https://www.kevsrobots.com/learn/gymnasium/02_first_environment.html) (2026-11-24 갱신)
   - 다루는 것: `env.action_space.seed(0)  # makes the random actions repeatable`와 `reset(seed=...)`를 함께 쓰는 입문 코드.
   - 빠졌거나 틀린 것: 왜 두 곳인지, 검증을 어떻게 판단하는지 설명이 없다.
   - 이 글이 더할 것: 원리 + 판정 기준 + 모의 실측.
6. 한국어: [velog han811 — 2. OpenAI gym 환경 기본 요소](https://velog.io/@kth811/2.-OpenAI-gym-%ED%99%98%EA%B2%BD-%EA%B8%B0%EB%B3%B8-%EC%9A%94%EC%86%8C) (2020-12-27)
   - 다루는 것: `reset()`, `action_space.sample()` 기본 사용법.
   - 빠졌거나 틀린 것: 시드·재현성을 전혀 다루지 않는다. 한국어 검색에서 이 질문을 직접 다룬 글은 찾지 못했다(검색 2회, 한국어 결과 부족은 검색 도구 한계일 수 있음).
   - 이 글이 더할 것: 한국어로 된 원리·확률·판정 기준 일체.
7. 공식 [Gymnasium Basic Usage](https://gymnasium.farama.org/introduction/basic_usage/)
   - 다루는 것: `reset()`의 `seed` 인자와 `action_space.sample()` 예제("Random action for now").
   - 빠졌거나 틀린 것: 이 페이지만 보면 `sample()`이 reset seed를 따르지 않는다는 점을 알 수 없다(Note는 Env API 페이지에만 있다).

판정: 상위 글들은 "action_space도 seed하라"까지는 다룬다(또는 PyShine처럼 반대로 오해를 유도한다). 그러나 **검증 테스트의 거짓 통과 확률과 비교 스텝·실행 횟수 설계**는 어느 글에도 없다. 이 글이 계산과 (NumPy 경로) 실측으로 더할 것이 분명하므로 INSUFFICIENT 사유가 아니다.
