# 실험 계획: reset(seed=42)만 주면 action_space.sample() 행동열도 재현될까

## 질문

1. Gymnasium식 시드 구조에서 `env.reset(seed=42)`만 주고 프로세스를 새로 띄우면 초기 상태는 같아도
   `action_space.sample()` 행동열은 실행마다 달라지는가? `env.action_space.seed(42)`를 함께 주면 행동열까지
   같아지는가? 로봇 팔처럼 Box(연속) 행동 공간이어도 같은가?
2. "두 번(또는 5번) 돌렸더니 같은 행동열이 나왔다"는 확인은 시드가 걸리지 않았어도 얼마나 자주 통과하는가?
   그 빈도가 (1/n)^k와 5회 실행 묶음의 생일 문제 식과 맞는가?
3. 부수 확인: 같은 정수 42를 환경과 행동 공간에 주면 두 생성기가 같은 상태에서 출발하는가? reset(seed=42)는
   행동 공간 생성기를 건드리지 않는가? 같은 프로세스 안의 에피소드 1·2 행동열은 다른가? `seed()`가 돌려준
   엔트로피를 기록하면 시드 없는 실행도 재현되는가? 음수 시드는 거부되는가?

## research.md 기준 예측값

research.md의 소스 근거(core.py L169-L171, space.py L63·L70-L84·L112-L122, discrete.py L194-L196,
seeding.py L10-L42)와 산술 도출에서 나온 실험 전 예측이다. 실측이 아니다.

- 새 프로세스 5개, Discrete(4)·10스텝:
  - 시드 없음: 초기 상태 5가지, 행동열 5가지.
  - reset(seed=42)만: 초기 상태 1가지, 행동열은 거의 확실히 5가지(10쌍 중 우연히 같을 확률은
    쌍당 1/1048576 ≈ 9.54×10⁻⁷).
  - reset(seed=42) + action_space.seed(42): 초기 상태 1가지, 행동열 1가지(10쌍 모두 동일).
  - Box(-1, 1, (2,)) float32에서도 같은 패턴(reset만이면 행동열 5가지, 둘 다면 1가지).
- 시드 없는 쌍의 거짓 통과 비율(쌍당): n=2·k=3 → 1/8 = 0.125, n=2·k=7 → 1/128 ≈ 0.0078,
  n=4·k=3 → 1/64 ≈ 0.0156, n=4·k=10 → 약 9.54×10⁻⁷(이번 시행 수로는 0회가 예상).
- 5회 실행 묶음(10쌍): n=2·k=3에서 적어도 한 쌍 일치 약 0.795, 일치 쌍 평균 1.25;
  n=2·k=7 → 약 0.076; n=2·k=10 → 약 0.0097.
- 1% 기준 최소 k: 한 쌍 기준 n=2 → 7, n=3 → 5, n=4 → 4, n=5 → 3. 10쌍(합집합 상한) 기준 n=2 → 10,
  n=3 → 7, n=4 → 5, n=5 → 5.
- Discrete(1)은 시드와 무관하게 항상 일치(비율 1). Box 연속값의 정확 일치는 사실상 0.
- 같은 정수 42: 두 생성기 상태 동일, 첫 10개 출력 동일. 43이면 다름.
- reset(seed=42)는 행동 공간 생성기 상태를 바꾸지 않는다. 한 번 시드한 뒤 에피소드 1·2 행동열은 다르다.
  seed() 반환 엔트로피로 다시 시드하면 같은 행동열이 나온다. 음수 시드는 에러.

## 무엇을 어떻게 재는가

- 환경: 하네스의 `ros:jazzy-ros-base` 컨테이너(네트워크 없음, 1 CPU, 1 GiB). 이 이미지에는 gymnasium이 없어
  (`gymnasium_installed`로 실행 중 확인) Gymnasium 자체가 아니라 **Gymnasium 1.4.0이 쓰는 NumPy 시드 경로**를
  옮긴 최소 모형으로 잰다: `SeedSequence(seed) → PCG64 → Generator`, Space의 `_np_random=None` 지연 초기화,
  `Discrete.sample = start + integers(n)`, `Box.sample = uniform(low, high, shape).astype(float32)`,
  `reset(seed)`는 환경 생성기만 다시 만든다. 환경 모형 `ToyArmEnv`는 관절 2개의 초기 각을
  `np_random.uniform(-0.1, 0.1, 2)`로 뽑는다(Reacher-v5처럼 환경 생성기 사용, 실제 Reacher 아님).
  ROS 노드·토픽은 쓰지 않는다(질문이 난수 시드 구조이기 때문). rclpy import 가능 여부만 환경 줄에 기록한다.
- 질문 1(`kind=fresh_process`): 조건마다 `python3 experiment.py --child <조건>`을 **새 프로세스로 5번** 띄운다.
  자식은 조건대로 시드한 뒤 초기 상태와 10스텝 `sample()`을 JSON으로 돌려준다. 부모가
  `distinct_pids`, `distinct_initial_states`, `distinct_action_sequences`, 10쌍 중 `identical_action_pairs`를 센다.
  조건: `unseeded`(reset()), `reset_only`(reset(seed=42)), `both_seeded`(action_space.seed(42) + reset(seed=42)),
  `box_reset_only`, `box_both`(Box(-1,1,(2,)) float32, 값은 바이트 단위로 정확 비교).
- 질문 2(`kind=false_pass_pair`/`false_pass_group`): 매 실행마다 새 Space를 만들어 `SeedSequence(None)`(OS
  엔트로피)로 지연 초기화하므로 새 프로세스를 띄우는 것과 같은 조건이다.
  - 쌍 비교: (n,k) = (2,3), (2,7), (4,3), (4,10) 각 40000쌍. 일치 횟수, 관측 비율, Wilson 95% 구간,
    이론값(실행 중 `fractions`로 계산)과 이론값이 구간 안인지(`theory_inside_wilson95`).
  - 5회 묶음: n=2, k=3·7·10 각 4000묶음. 적어도 한 쌍 일치한 묶음 비율(+Wilson 95%), 묶음당 일치 쌍 평균,
    생일 문제 정확값과 합집합 상한(실행 중 계산).
  - `discrete1_always_equal`: Discrete(1) 10스텝 2000쌍. `box_unseeded_pair`: Box 10스텝 2000쌍의 정확 일치 수.
  - `min_k_table_computed`: 1% 기준 최소 k를 실행 중 정확 분수로 계산(측정이 아니라 계산값임을 kind에 표시).
- 질문 3(`same_integer_reuse`, `reset_touches_action_rng`, `same_process_episodes`, `record_entropy_replay`,
  `negative_seed`): 생성기 `bit_generator.state` 비교, 스칼라 `integers(4)` 첫 10개 비교, reset 전후 행동 생성기 상태
  비교, 같은 프로세스 에피소드 1·2 비교, `seed()` 반환 엔트로피 비트 수와 재시드 재현 여부, `np_random(-1)` 거부 여부.
- 판정: 질문 1은 reset_only에서 초기 상태 1가지·행동열 2가지 이상, both_seeded에서 둘 다 1가지면 예측 확인.
  질문 2는 `theory_inside_wilson95`가 true이면 관측 빈도가 식과 맞는다고 본다(95% 구간이라 5회 실행 중
  어떤 항목이 가끔 false가 될 수 있음은 정상 범위). 시드 없는 실행은 OS 엔트로피를 쓰므로 빈도와 행동열 숫자는
  실행마다 달라지는 것이 정상이며, 고정되는 값은 시드 42 조건의 초기 상태와 행동열뿐이다.
- 한계: Gymnasium·MuJoCo·실제 Reacher-v5 실행이 아니다. Gymnasium 1.4.0 소스를 옮긴 모형이므로 이후 버전에서
  시드 경로가 바뀌면 결론이 달라질 수 있다. VectorEnv, RescaleAction 같은 래퍼, mask/probability 인자,
  상위 라이브러리 시드 함수는 다루지 않는다. 실제 하드웨어 실행 없음.

## 시행착오

- 첫 작성본의 자식 프로세스는 `unseeded` 조건에서도 `reset(seed=42)`를 불러 시드 없음 조건이 성립하지 않았다.
  시험 실행 전에 코드 검토로 발견해 `unseeded`만 `reset()`을 부르도록 고쳤다.
- 첫 작성본은 같은 정수 재사용 비교에서 환경 쪽을 `integers(4, size=10)` 한 번으로 뽑고 행동 쪽은 `sample()`
  스칼라 호출 10번으로 뽑았다. 배열 호출과 스칼라 호출이 같은 수열을 낸다는 보장이 문서에 없어, 비교가 호출 방식
  차이에 오염될 수 있었다. 시험 실행 전에 양쪽 모두 스칼라 `integers(4)` 10번으로 맞췄다.
- 첫 시험 실행(쌍당 20000쌍, 15.6초): 모두 성공했지만 쌍 비교 4항목 중 3항목의 관측 비율이 이론값보다 낮았다
  (n=2·k=7은 약 2.5 표준오차 아래). 편향인지 우연인지 판단할 근거가 출력에 없었다. 쌍 비교를 40000쌍으로 늘리고
  Wilson 95% 구간과 `theory_inside_wilson95`를 출력하도록 고쳤다. 두 번째 시험 실행(23.1초)에서는 모든 쌍·묶음
  항목의 이론값이 95% 구간 안이었다. 첫 실행의 낮은 값은 표본 변동으로 본다.
- 호스트에는 numpy가 없어 컨테이너 밖 대조 실행은 하지 않았다.
