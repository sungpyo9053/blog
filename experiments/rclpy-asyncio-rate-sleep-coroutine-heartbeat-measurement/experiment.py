#!/usr/bin/env python3
"""asyncio 코루틴 안의 rclpy rate.sleep()이 같은 이벤트 루프의 하트비트 코루틴을 얼마나 굶기는지 잰다.

하트비트 코루틴은 10 ms마다 깨어나 time.monotonic()을 기록한다. 제어 코루틴은 동기 작업
(time.sleep 5 ms)을 한 뒤 시나리오별 방식으로 다음 주기를 기다린다. 모든 숫자는 실행 중
기록한 타임스탬프에서 계산하며, 각 케이스는 JSON 한 줄을 출력한다.

- baseline        : 제어 코루틴 없이 하트비트만
- A_rate_sleep    : 코루틴 안에서 rate.sleep() 직접 호출 + 주기마다 await asyncio.sleep(0)
- A3_rate_sleep_yield3: A와 같되 주기마다 await asyncio.sleep(0)을 세 번 (양보 횟수 효과 확인)
- C_to_thread     : await asyncio.to_thread(rate.sleep)
- S_asyncio_sleep : ROS Rate 대신 절대 시각 기준 await asyncio.sleep()
- B_no_await      : await 없이 rate.sleep() 루프 10회
- D_same_loop_spin: executor를 같은 루프의 spin_once() 코루틴으로 돌리고 rate.sleep() 호출.
                    워치독 스레드가 node.destroy_rate(rate)로 Rate 이벤트를 세워 탈출시킨다.

A·B·C는 공용 노드를 SingleThreadedExecutor로 별도 데몬 스레드에서 spin한다(Rate 타이머가 돌아야
rate.sleep()이 풀린다).
"""
import asyncio
import contextlib
import json
import os
import statistics
import sys
import threading
import time

import rclpy
from rclpy.executors import SingleThreadedExecutor

HEARTBEAT_S = 0.010        # 하트비트 주기 (방해 없으면 초당 100회)
WORK_S = 0.005             # 제어 코루틴의 동기 작업 길이 (time.sleep으로 흉내)
WARMUP_S = 0.5             # 측정에서 빼는 시작 구간
WINDOW_S = 3.0             # 측정 창
B_ITERATIONS = 10          # B: await 없는 rate.sleep() 루프 횟수
D_WATCHDOG_S = 2.0         # D: 워치독이 destroy_rate를 부르는 시각 (시나리오 시작 기준)
AFTER_S = 0.5              # B·D: 차단이 풀린 뒤 회복을 보는 구간
HARD_DEADLINE_S = 55.0     # 어떤 경우에도 60초 안에 종료


def emit(record):
    # 하네스는 stdout 끝 8000자만 보관하므로 공백 없는 JSON으로 줄인다.
    print(json.dumps(record, ensure_ascii=False, separators=(",", ":")), flush=True)


def ms(seconds):
    return None if seconds is None else round(seconds * 1000.0, 2)


def gap_stats(stamps):
    """연속 타임스탬프 간격(ms)의 요약."""
    gaps = [b - a for a, b in zip(stamps, stamps[1:])]
    if not gaps:
        return {"n_gaps": 0}
    ordered = sorted(gaps)
    p95 = ordered[min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))]
    return {"n_gaps": len(gaps), "gap_mean_ms": ms(statistics.fmean(gaps)),
            "gap_median_ms": ms(statistics.median(gaps)), "gap_p95_ms": ms(p95),
            "gap_min_ms": ms(ordered[0]), "gap_max_ms": ms(ordered[-1])}


def window_stats(stamps, start, end):
    inside = [t for t in stamps if start <= t < end]
    per_s = len(inside) / (end - start)
    out = {"count": len(inside), "per_s": round(per_s, 2),
           "loss_vs_nominal_pct": round(100.0 * (1.0 - per_s * HEARTBEAT_S), 1)}
    out.update(gap_stats(inside))
    return out


async def heartbeat(stamps):
    while True:
        stamps.append(time.monotonic())
        await asyncio.sleep(HEARTBEAT_S)


async def control(mode, rate, period, state, ctl_stamps, work_durations):
    deadline = time.monotonic()
    while not state["stop"]:
        ctl_stamps.append(time.monotonic())
        w0 = time.monotonic()
        time.sleep(WORK_S)                      # 루프 스레드를 붙잡는 동기 작업
        work_durations.append(time.monotonic() - w0)
        if mode == "A_rate_sleep":
            rate.sleep()                        # 동기: 루프 스레드 자체가 Event.wait()로 멈춤
            await asyncio.sleep(0)              # 주기마다 한 번 양보
        elif mode == "A3_rate_sleep_yield3":
            rate.sleep()
            for _ in range(3):                  # 원인 확인용: 주기마다 루프를 세 바퀴 돌려 준다
                await asyncio.sleep(0)
        elif mode == "C_to_thread":
            await asyncio.to_thread(rate.sleep)  # 대기를 워커 스레드로 넘김
        elif mode == "S_asyncio_sleep":
            deadline += period
            await asyncio.sleep(max(0.0, deadline - time.monotonic()))
        else:
            raise ValueError(mode)


async def run_window_case(mode, hz, node):
    hb, ctl, work = [], [], []
    state = {"stop": False}
    rate = node.create_rate(hz) if mode in ("A_rate_sleep", "A3_rate_sleep_yield3", "C_to_thread") else None
    period = 1.0 / hz if hz else None
    t0 = time.monotonic()
    hb_task = asyncio.create_task(heartbeat(hb))
    ctl_task = None
    if mode != "baseline":
        ctl_task = asyncio.create_task(control(mode, rate, period, state, ctl, work))
    planned_wake = t0 + WARMUP_S + WINDOW_S
    await asyncio.sleep(WARMUP_S + WINDOW_S)
    main_wake_late = time.monotonic() - planned_wake   # 측정 종료를 알리는 코루틴도 같은 루프에서 밀린다
    state["stop"] = True
    if ctl_task is not None:
        await ctl_task
    hb_task.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await hb_task
    if rate is not None:
        node.destroy_rate(rate)
    start, end = t0 + WARMUP_S, t0 + WARMUP_S + WINDOW_S
    record = {"case": mode if mode == "baseline" else f"{mode}_{hz:g}Hz", "control_hz": hz}
    record["heartbeat"] = window_stats(hb, start, end)
    if period is not None:
        record["period_ms"] = ms(period)
        hb_rec = record["heartbeat"]
        hb_rec["per_s_over_control_hz"] = round(hb_rec["per_s"] / hz, 3)
        if "gap_max_ms" in hb_rec:
            hb_rec["gap_median_over_period"] = round(hb_rec["gap_median_ms"] / (period * 1000.0), 3)
            hb_rec["gap_max_over_period"] = round(hb_rec["gap_max_ms"] / (period * 1000.0), 3)
        ctl_in = [t for t in ctl if start <= t < end]
        ctl_gaps = gap_stats(ctl_in)
        record["control"] = {"per_s": round(len(ctl_in) / WINDOW_S, 2),
                             "gap_median_ms": ctl_gaps.get("gap_median_ms"),
                             "gap_max_ms": ctl_gaps.get("gap_max_ms"),
                             "work_actual_mean_ms": ms(statistics.fmean(work)) if work else None,
                             "loop_busy_est_pct": round(100.0 * statistics.fmean(work) / period, 1)
                             if work and not mode.startswith("A") else None}
    record["main_wake_late_ms"] = ms(main_wake_late)
    return record


async def run_no_await_case(node, hz):
    """B: 제어 코루틴 안에 await가 하나도 없는 rate.sleep() 루프."""
    hb, marks = [], {}
    rate = None

    async def control_no_await():
        nonlocal rate
        # 루프 직전에 만든다. 미리 만들어 두면 아무도 자지 않는 동안 타이머가 이벤트를 세워 둬서
        # 첫 sleep()이 곧바로 반환된다(timer.py: clear는 _postsleep에서만).
        rate = node.create_rate(hz)
        marks["start"] = time.monotonic()
        for _ in range(B_ITERATIONS):
            time.sleep(WORK_S)
            rate.sleep()
        marks["end"] = time.monotonic()

    hb_task = asyncio.create_task(heartbeat(hb))
    await asyncio.sleep(WARMUP_S)
    await asyncio.create_task(control_no_await())
    await asyncio.sleep(AFTER_S)
    hb_task.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await hb_task
    node.destroy_rate(rate)
    s, e = marks["start"], marks["end"]
    after = [t for t in hb if e <= t < e + AFTER_S]
    return {"case": f"B_no_await_{hz:g}Hz", "control_hz": hz, "iterations": B_ITERATIONS,
            "control_blocked_ms": ms(e - s),
            "heartbeats_during_control": sum(1 for t in hb if s < t < e),
            "heartbeat_gap_max_ms": gap_stats(hb).get("gap_max_ms"),
            "heartbeats_in_after_window": len(after), "after_window_s": AFTER_S}


async def run_same_loop_spin_case(hz):
    """D: executor를 같은 asyncio 루프의 spin_once() 코루틴으로 돌린다(별도 spin 스레드 없음)."""
    node_d = rclpy.create_node("d_same_loop_spin")
    ex_d = SingleThreadedExecutor()
    ex_d.add_node(node_d)
    rate = node_d.create_rate(hz)
    hb, sleeps = [], []
    state = {"stop": False, "watchdog_at": None, "control_error": None}

    def watchdog():
        state["watchdog_at"] = time.monotonic()
        node_d.destroy_rate(rate)          # Rate.destroy() -> _event.set() 으로 sleep()을 깨운다

    async def spinner():
        while not state["stop"]:
            ex_d.spin_once(timeout_sec=0)
            await asyncio.sleep(0.001)

    async def control_d():
        while not state["stop"]:
            time.sleep(WORK_S)
            s0 = time.monotonic()
            try:
                rate.sleep()
            except Exception as exc:       # destroy 이후의 sleep()은 RuntimeError
                state["control_error"] = type(exc).__name__
                return
            sleeps.append((s0, time.monotonic()))
            await asyncio.sleep(0)

    t0 = time.monotonic()
    timer = threading.Timer(D_WATCHDOG_S, watchdog)
    timer.daemon = True
    timer.start()
    hb_task = asyncio.create_task(heartbeat(hb))
    spin_task = asyncio.create_task(spinner())
    ctl_task = asyncio.create_task(control_d())
    await asyncio.sleep(D_WATCHDOG_S + AFTER_S)
    state["stop"] = True
    await ctl_task
    await spin_task
    hb_task.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await hb_task
    timer.cancel()
    ex_d.shutdown(timeout_sec=1.0)
    node_d.destroy_node()
    record = {"case": f"D_same_loop_spin_{hz:g}Hz", "control_hz": hz,
              "watchdog_after_s": D_WATCHDOG_S, "rate_sleep_returns": len(sleeps),
              "control_exit_error": state["control_error"]}
    if sleeps:
        s0, s1 = max(sleeps, key=lambda p: p[1] - p[0])
        wd = state["watchdog_at"]
        record.update({
            "longest_sleep_ms": ms(s1 - s0),
            "longest_sleep_started_ms_after_start": ms(s0 - t0),
            "watchdog_fired_ms_after_start": ms(wd - t0) if wd else None,
            "longest_sleep_returned_after_watchdog": bool(wd and s1 >= wd),
            "return_minus_watchdog_ms": ms(s1 - wd) if wd else None,
            "heartbeats_during_longest_sleep": sum(1 for t in hb if s0 < t < s1),
            "heartbeat_gap_max_ms": gap_stats(hb).get("gap_max_ms"),
            "heartbeats_in_after_window": sum(1 for t in hb if s1 <= t < s1 + AFTER_S),
        })
    return record


def hard_deadline():
    emit({"case": "error", "error": f"hard deadline {HARD_DEADLINE_S}s exceeded"})
    os._exit(3)


def main():
    guard = threading.Timer(HARD_DEADLINE_S, hard_deadline)
    guard.daemon = True
    guard.start()
    started = time.monotonic()
    rclpy.init()
    node = rclpy.create_node("asyncio_rate_heartbeat")
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    spin_thread = threading.Thread(target=executor.spin, daemon=True)
    spin_thread.start()
    emit({"case": "env", "python": sys.version.split()[0], "ros_distro": os.environ.get("ROS_DISTRO"),
          "cpu_count": os.cpu_count(), "affinity_cpus": len(os.sched_getaffinity(0)),
          "clock": "time.monotonic", "heartbeat_period_ms": ms(HEARTBEAT_S), "work_ms": ms(WORK_S),
          "warmup_s": WARMUP_S, "window_s": WINDOW_S})

    plan = [("baseline", None)]
    plan += [("A_rate_sleep", hz) for hz in (5.0, 10.0, 20.0, 50.0, 100.0)]
    plan += [("A3_rate_sleep_yield3", 10.0)]
    plan += [("C_to_thread", hz) for hz in (10.0, 50.0)]
    plan += [("S_asyncio_sleep", 10.0)]
    for mode, hz in plan:
        emit(asyncio.run(run_window_case(mode, hz, node)))
    emit(asyncio.run(run_no_await_case(node, 10.0)))
    emit(asyncio.run(run_same_loop_spin_case(10.0)))

    executor.shutdown(timeout_sec=2.0)
    spin_thread.join(timeout=2.0)
    node.destroy_node()
    rclpy.shutdown()
    emit({"case": "done", "total_s": round(time.monotonic() - started, 2),
          "spin_thread_stopped": not spin_thread.is_alive()})


if __name__ == "__main__":
    main()
