# 실험 계획: asyncio 코루틴 안에서 rclpy `rate.sleep()`을 부르면 같은 루프의 하트비트 코루틴은 초당 몇 번 도는가

## 질문

1. 같은 asyncio 이벤트 루프에 10 ms 주기 하트비트 코루틴과 제어 코루틴이 있을 때, 제어 코루틴이 매 주기
   동기 작업 5 ms → `rate.sleep()` → `await asyncio.sleep(0)`을 반복하면 하트비트는 초당 몇 번 실행되고,
   하트비트 사이 최대 간격은 얼마인가? 제어 주파수(5·10·20·50·100 Hz)에 따라 어떻게 바뀌는가?
2. 대기를 `await asyncio.to_thread(rate.sleep)`으로 루프 밖에 넘기거나, ROS Rate 대신 `await asyncio.sleep()`으로
   주기를 맞추면 하트비트는 회복되는가?
3. 경계: 제어 루프에 `await`가 하나도 없으면(B), executor를 별도 스레드가 아니라 같은 루프의 `spin_once()`
   코루틴으로 돌리면(D) 어떻게 되는가?

## research.md 기준 예측값 (측정 전)

research.md의 예측 모델: 제어 Task가 실행 중인 시간(작업 W + 대기 ≈ 주기 T) 동안 하트비트는 실행되지 않고,
제어 Task가 주기마다 한 번 양보할 때 밀린 하트비트가 한 번 실행된다. H = 10 ms, W = 5 ms.

| 케이스 | 제어 주파수 | 주기 T (ms) | 예측 하트비트/초 | 예측 손실 | 예측 최대 간격 (ms) |
| --- | --- | --- | --- | --- | --- |
| A (코루틴 안 `rate.sleep()`) | 5 Hz | 200 | 5 | 95% | 200 |
| A | 10 Hz | 100 | 10 | 90% | 100 |
| A | 20 Hz | 50 | 20 | 80% | 50 |
| A | 50 Hz | 20 | 50 | 50% | 20 |
| A | 100 Hz | 10 | 100 | 0% | 10 |
| C (`await asyncio.to_thread(rate.sleep)`) | 10 Hz | 100 | 100에 가깝되 약간 적음 | 작음 | ≈ H + W = 15 |
| C | 50 Hz | 20 | 100에 가깝되 약간 적음 | 작음 | ≈ 15 |
| S (절대 시각 기준 `await asyncio.sleep()`) | 10 Hz | 100 | C와 같은 모델: 100에 가깝게 | 작음 | ≈ 15 |
| 기준선 (하트비트만) | — | — | 100보다 약간 적음(상대 대기 drift) | — | ≈ 10 |

- C·S에서 루프가 묶이는 비율 예측 = W/T (10 Hz에서 5%, 50 Hz에서 25%).
- B (await 없는 `rate.sleep()` 루프 10회, 10 Hz): 루프가 도는 동안 하트비트 0회, 하트비트 최대 간격 ≈ 루프 전체
  길이(10 주기 ≈ 1000 ms).
- D (같은 루프 `spin_once()` + `rate.sleep()`): 타이머 콜백을 실행할 스레드가 막힌 루프 스레드뿐이라 타이머로는
  풀리지 않는다. 워치독이 `node.destroy_rate(rate)`를 부를 때(시작 후 2.0 s)까지 하트비트 0회, 그 시점에 sleep이
  반환된다.

### 판정 기준 (research.md 제안값을 그대로 고정)

- A: 초당 하트비트가 예측 f_c의 ±10% 안이고 최대 간격이 T의 1.5배 이하이면 "예측과 일치".
- C: 최대 간격이 30 ms 이하이고 초당 하트비트가 A 10 Hz의 5배 이상이면 "대안이 하트비트를 회복".
- 이 기준은 시험 실행 뒤에도 바꾸지 않았다. 시험 실행에서 A가 이 기준을 벗어났다(아래 시행착오 2). 기준을
  결과에 맞춰 고치지 않고, 원인을 확인하는 케이스 A3를 추가했다.

### 시험 실행 뒤 추가한 가설과 예측 (A3, 사후 가설임을 밝힘)

- 가설: `await asyncio.sleep(0)` 한 번은 이벤트 루프를 **한 바퀴**만 돌린다. 하트비트가 다시 실행되려면 루프가
  여러 바퀴 돌아야 한다. ① 만료된 `call_later` 타이머 핸들이 ready 큐로 옮겨져 `_set_result_unless_cancelled`가
  실행되는 바퀴, ② 그 결과로 `call_soon`된 하트비트 Task의 wakeup이 실행되는 다음 바퀴, ③ 하트비트가 방금 걸어 둔
  10 ms 타이머가 아직 만료되지 않은 채 지나가는 바퀴다. 제어 코루틴이 매 바퀴 앞자리에서 한 주기씩 루프를 붙잡으면
  하트비트는 제어 주기 3개에 한 번 돈다. 근거는 CPython 3.12.3 `Lib/asyncio/base_events.py`의
  `BaseEventLoop._run_once`(만료 타이머를 ready 끝에 붙이고, 바퀴 시작 시점의 ready 개수 `ntodo`만 실행)와
  `Lib/asyncio/tasks.py`의 `sleep()`(delay 0이면 bare `yield` 한 번인 `__sleep0`, 아니면 `call_later` +
  `futures._set_result_unless_cancelled`). 컨테이너와 같은 Python 3.12.3 설치본에서 읽었다.
- A3 (A와 같되 주기마다 `await asyncio.sleep(0)`을 세 번, 10 Hz) 예측: 하트비트가 제어 주기마다 한 번 →
  초당 10회, 최대 간격 ≈ 100 ms. 즉 research.md의 원래 예측 모델은 "양보 한 번 = 하트비트 한 번"이 아니라
  "하트비트가 실행될 만큼 루프가 돌아 준 경우"에만 맞는다.
- 100 Hz는 하트비트 10 ms 타이머의 만료 시각과 제어 주기 10 ms가 겹쳐, 바퀴 ③에서 타이머가 경계에 걸리면 한 주기
  더 밀릴 수 있다(주기 3~4개에 한 번). 이 부분은 측정으로만 확인한다.

## 무엇을 어떻게 재는가

- 환경: 하네스의 `ros:jazzy-ros-base` 컨테이너(네트워크 없음, `--cpus 1`, `--memory 1g`), 이미지의 rclpy와
  Python 3.12 표준 asyncio만 사용. 로봇·시뮬레이터 없음. 소프트웨어 타이밍 측정이다.
- 공통 구성: `rclpy.init()` → 공용 노드 1개 → `SingleThreadedExecutor`를 데몬 스레드에서 `spin()`(D 제외).
  Rate는 `node.create_rate(hz)`(노드 기본 clock, sim time 아님). 케이스마다 `asyncio.run()`으로 새 이벤트 루프를
  만들고, 끝나면 `node.destroy_rate(rate)`로 정리한다.
- 하트비트 코루틴: `while True: stamps.append(time.monotonic()); await asyncio.sleep(0.010)`.
- 제어 코루틴: 매 주기 시작 시각 기록 → `time.sleep(0.005)`(루프 스레드를 붙잡는 동기 작업 흉내, 실제 길이도 기록)
  → 케이스별 대기.
  - A: `rate.sleep()` 후 `await asyncio.sleep(0)` 한 번 (5·10·20·50·100 Hz)
  - A3: `rate.sleep()` 후 `await asyncio.sleep(0)` 세 번 (10 Hz, 원인 확인용)
  - C: `await asyncio.to_thread(rate.sleep)` (10·50 Hz)
  - S: ROS Rate 없이 `deadline += T; await asyncio.sleep(max(0, deadline - now))` (10 Hz)
  - 기준선: 제어 코루틴 없음
- 창: 케이스 시작 후 0.5 s 워밍업을 버리고 다음 3.0 s 안의 하트비트 타임스탬프로 계산한다.
  - 하트비트: 개수, 초당 횟수, 명목 100회 대비 손실 %, 연속 간격의 평균·중앙값·p95·최소·최대(ms),
    초당 횟수 ÷ 제어 주파수, 간격 중앙값·최댓값 ÷ 주기
  - 제어: 초당 반복 수, 반복 간격 중앙값·최대(ms), 실제 작업 시간 평균, (C·S) 작업 ÷ 주기로 본 루프 점유 추정 %
  - `main_wake_late_ms`: 측정을 끝내려고 같은 루프에서 `await asyncio.sleep(3.5)`한 메인 코루틴이 예정보다 늦게
    깨어난 시간(같은 루프의 다른 코루틴도 밀린다는 보조 지표)
- B: 공용 노드에서 Rate를 **루프 직전에** 만들고, await 없는 `for 10회: time.sleep(0.005); rate.sleep()`을 코루틴으로
  실행. 루프 시작~끝 사이 하트비트 수, 루프 길이, 하트비트 최대 간격, 끝난 뒤 0.5 s 동안의 하트비트 수.
- D: 별도 노드 + 별도 `SingleThreadedExecutor`를 스레드 없이 같은 루프의 코루틴에서
  `spin_once(timeout_sec=0)` + `await asyncio.sleep(0.001)`로 돌리고, 제어 코루틴이 `rate.sleep()`을 부른다.
  `threading.Timer`(2.0 s)가 `node_d.destroy_rate(rate)`를 불러 Rate 이벤트를 세워 탈출시킨다(rclpy Jazzy
  `node.py` `destroy_rate` → `Rate.destroy()` → `_event.set()`). 가장 긴 sleep 길이, 워치독 시각, sleep 반환이
  워치독 뒤인지, 그동안 하트비트 수, 이후 sleep()이 낸 예외 이름(destroy 뒤 `RuntimeError` 예상).
- 안전장치: 55 s 하드 데드라인 스레드가 넘으면 오류 줄을 찍고 종료 코드 3으로 끝낸다. 한 번 실행은 약 40 s.
- 출력: 케이스마다 공백 없는 JSON 한 줄(`env`, `baseline`, A×5, A3, C×2, S, B, D, `done`). 결과 숫자를 코드에 적지
  않고 모두 실행 중 타임스탬프에서 계산한다. 하네스가 stdout 끝 8000자만 보관하므로 출력 크기를 줄였다.
- 한계: `time.sleep`으로 흉내 낸 작업은 GIL을 놓으므로 CPU 바쁜 작업의 GIL 경합은 범위 밖이다. `--cpus 1`은 CFS
  할당량이라 컨테이너 안의 `os.cpu_count()`·affinity는 호스트 값을 그대로 보인다(env 줄에 기록). sim time,
  Humble·Kilted·Rolling, `rclpy.experimental`의 다른 executor, 실제 로봇은 측정하지 않는다.

## 시행착오 (시험 실행 `--try`)

1. 첫 시험 실행은 종료 코드 0으로 끝났지만 B 케이스의 await 없는 10회 루프가 예상보다 한 주기 짧게 끝났다.
   Rate를 0.5 s 워밍업 전에 만들어 둬서, 아무도 자지 않는 동안 Rate 타이머가 이벤트를 세워 둔 채로 남았고
   (rclpy `timer.py`: 이벤트 clear는 `_postsleep`에서만 일어남) 첫 `rate.sleep()`이 곧바로 반환됐기 때문이다.
   Rate를 루프 직전에 만들도록 고쳤고, 두 번째 시험 실행에서 B의 루프 길이가 10 주기와 맞았다.
2. 첫 시험 실행에서 A의 하트비트는 research.md 예측(제어 주기마다 한 번)과 달리 5·10·20·50 Hz 모두 **제어 주기
   3개에 한 번**, 100 Hz에서는 대부분 4개에 한 번 실행됐다. 판정 기준은 바꾸지 않았다. 원인 가설(위 "시험 실행 뒤
   추가한 가설")을 확인하려고 A3(양보 세 번)를 추가했고, 두 번째 시험 실행에서 A3의 하트비트는 제어 주기마다 한 번
   실행돼 가설과 맞았다. 정식 5회 결과는 하네스의 results.json을 따른다.
3. 두 번째 시험 실행의 stdout이 하네스 보관 한도(끝 8000자)에 가까웠다. 5회 실행 중 출력이 늘면 앞쪽 `env`·
   `baseline` 줄이 잘릴 수 있어, JSON을 공백 없이 찍고 케이스마다 반복되던 상수 필드를 `env` 줄로 옮기고 제어
   간격 통계를 중앙값·최댓값으로 줄였다. 세 번째 시험 실행이 종료 코드 0, stderr 없음으로 끝났다.
