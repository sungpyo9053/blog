# 경쟁 글 대비 차별점: rclpy-asyncio-rate-sleep-coroutine-heartbeat-measurement

같은 질문으로 검색되는 상위 글을 직접 읽었다(확인일 2026-12-01). 한국어 검색("rclpy asyncio 코루틴 rate.sleep 블로킹", "ROS2 rclpy asyncio 같이 쓰기 이벤트 루프 spin 스레드")에서는 이 질문을 직접 다루는 한국어 글을 찾지 못했다. 상위 결과는 아래 영어 자료였다.

1. Robotics Stack Exchange 24304 "How to bridge rclpy with Python's asyncio?" — https://robotics.stackexchange.com/questions/24304/how-to-bridge-rclpy-with-pythons-asyncio (실행 환경에서 페이지는 403. [Stack Exchange 공개 API](https://api.stackexchange.com/2.3/questions/24304?site=robotics&filter=withbody)로 질문·답변 원문 확인)
   - 다루는 것: 채택 답변(2023-01-16)은 별도 스레드에서 `spin_once` 루프를 돌리고 guard condition으로 취소하며 `call_soon_threadsafe`로 결과를 돌려준다(Python 3.6 기준). 2025-11 답변은 `asyncio_for_robotics` 라이브러리를 소개한다.
   - 빠진 것: `Rate`/`rate.sleep()`을 언급하지 않는다. 다른 코루틴의 지연이나 간격은 측정하지 않았다. Jazzy/Rolling 구분도 없다.
   - 이 글이 더할 것: 코루틴 안 `rate.sleep()`의 영향 예측표와 Jazzy 하트비트 간격 실측.
2. Robotics Stack Exchange 105453 "Running a websocket server from within a ros2 node" — https://robotics.stackexchange.com/questions/105453/running-a-websocket-server-from-within-a-ros2-node (API로 확인)
   - 다루는 것: `executor.spin_once()`를 timeout 없이 루프 코루틴에서 부르면 웹소켓이 콜백을 못 받고, `timeout_sec=0` + `await asyncio.sleep(0)`으로 해결했다는 자답. 작성자도 바쁜 루프(busy loop)가 된다고 인정한다.
   - 빠진 것: 왜 막혔는지(동기 대기가 루프 스레드를 붙잡음)를 원리로 설명하지 않는다. 바쁜 루프의 비용과 `rate.sleep()` 같은 다른 차단 호출로의 일반화도 없다.
   - 이 글이 더할 것: "루프 스레드를 붙잡는 동기 대기"라는 같은 원리를 `rate.sleep()`에 적용해 정량 예측하고 측정한다.
3. Robotics Stack Exchange 96684 "Rate and sleep function in RCLPY library for ROS2" — https://robotics.stackexchange.com/questions/96684/rate-and-sleep-function-in-rclpy-library-for-ros2 (API로 확인, 원래 ROS Answers 2020-07-30)
   - 다루는 것: spin을 별도 스레드에서 돌려야 `rate.sleep()`이 깨어난다는 채택 답변과 이유(Rate가 ROS 타이머 콜백에 의존).
   - 빠진 것: asyncio와의 상호작용은 다루지 않는다.
   - 이 글이 더할 것: 별도 spin 스레드가 있어도 **asyncio 루프 쪽**은 여전히 막힌다는 점을 측정으로 구분한다.
4. m2-farzan/ros2-asyncio — https://github.com/m2-farzan/ros2-asyncio
   - 다루는 것: `main()` 코루틴과 `spin_once()`를 도는 `ros_loop()` 코루틴을 `asyncio.wait()`로 함께 돌리는 패턴, async 구독·액션 클라이언트 래퍼. 배포판 명시 없음(galactic 예제 언급).
   - 빠진 것: `rate.sleep()`, 차단 호출, 타이밍 측정이 없다. 이 패턴(같은 루프에서 spin_once)에 `rate.sleep()`을 섞으면 타이머로 깨어날 수 없다는 함정도 다루지 않는다.
   - 이 글이 더할 것: 경계 D(같은 루프 spin + rate.sleep = 타이머로 풀리지 않음)의 소스 근거와, 가능하면 탈출 장치를 둔 측정.
5. Northwestern MSR "Threads, Spinning, and Async in ROS 2" (Matthew Elwin) — https://nu-msr.github.io/ros_notes/ros2/spin.html
   - 다루는 것: 순차·병렬·동시 실행 구분, `rclpy.spin`을 이벤트 루프로 보는 설명, 콜백 안 `spin_until_future_complete` 금지, async 콜백에서 await 사용, GIL.
   - 빠진 것: `Rate`나 asyncio 이벤트 루프와의 결합, 측정값이 없다. 작성일 표기도 없다.
   - 이 글이 더할 것: 두 개의 이벤트 루프(rclpy executor, asyncio 루프)가 한 프로세스에 있을 때 어느 스레드가 무엇을 기다리는지 수치로 보여 준다.
6. 2lian/asyncio-for-robotics — https://github.com/2lian/asyncio-for-robotics
   - 다루는 것: ROS 2(Humble·Jazzy·Lyrical 표기) 구독·서비스·Rate 인터페이스를 asyncio로 제공하는 라이브러리(MIT). 메시지 왕복 지연 오버헤드 벤치마크(예: Jazzy SingleThreadedExecutor + rmw_zenoh_cpp에서 약 70 μs 추가)를 공개한다.
   - 빠진 것: rclpy 기본 `Rate.sleep()`을 코루틴 안에서 썼을 때의 영향은 다루지 않는다. 벤치마크는 메시지 왕복이며 다른 코루틴의 굶음 간격이 아니다.
   - 이 글이 더할 것: 라이브러리 없이 기본 rclpy로 쓰는 독자가 판단할 수 있는 예측식과 측정. 라이브러리 수치는 인용하더라도 우리 측정과 섞지 않는다.
7. (보조) ROS 2 공식 튜토리얼 "Writing an async node with asyncio (Python)"(Rolling) — [ros2_documentation 원문](https://github.com/ros2/ros2_documentation/blob/d7c5d3b6d62b9dd071815d204d35bbc29c05dc8b/source/ROS-Framework/nodes/Working-with-nodes/Writing-An-Async-Node-With-Asyncio-Python.rst)
   - 다루는 것: `AsyncNode`, `await clock.sleep()`, 동기 함수는 `asyncio.to_thread`로.
   - 빠진 것: Jazzy 독자를 위한 경로가 없다(Jazzy에 `AsyncNode` 없음). 정량 측정도 없다.
   - 이 글이 더할 것: Jazzy에서 가능한 대안과 그 효과의 측정.
8. (보조) stephane-caron/aiorate — https://github.com/stephane-caron/aiorate: `await rate.sleep()` 형태의 asyncio용 주기 제한기. 2022-12-07 보관(archived)됐고 loop-rate-limiters로 대체됐다고 밝힌다. 현재 권장 도구로 소개하지 않는다.

판정: 경쟁 글 어디에도 "코루틴 안 rate.sleep()이 같은 루프의 다른 코루틴을 제어 주기마다 한 번으로 줄인다"는 정량 예측이나 Jazzy 실측이 없다. 이 글이 실측으로 더할 것이 분명하므로 INSUFFICIENT 사유가 아니다.
