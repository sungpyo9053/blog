#!/usr/bin/env python3
"""Velocity-input P control of a joint chasing a moving target, closed over ROS 2 topics.

Part 1 (lockstep): joint_plant -> target_generator -> p_controller -> joint_plant over
sensor_msgs/JointState, one deterministic tick at a time (dt = 0.01 s, 2400 ticks).
Part 2 (wall clock): the same three roles on timers, plus a monitor that aligns stamps.
Every number printed is measured from the messages exchanged during the run; the
article's prediction c/Kp is computed from the inputs only to stand next to it.
"""
import json
import math
import re
import sys
import threading
import time

import rclpy
from ament_index_python.packages import get_package_share_directory
from rclpy.executors import ExternalShutdownException, SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from sensor_msgs.msg import JointState

DT = 0.01
DT_NS = 10_000_000
TICKS = 2400                  # 24 s: the slowest joints (Kp=1, PI) need it to reach 1e-6
T0_NS = 1000 * 10**9          # tf/ROS treat stamp 0 specially; start lockstep time at 1000 s
DIVERGE = 5.0                 # rad; controller marks the joint and commands 0 afterwards
RT_SECONDS = 6.0
RT_WINDOW = 2.0
QOS = QoSProfile(depth=50, reliability=ReliabilityPolicy.RELIABLE,
                 history=HistoryPolicy.KEEP_LAST, durability=DurabilityPolicy.VOLATILE)


def J(name, c, kp, group, e0=0.0, mode="p", ki=0.0, wmax=None, delay=0):
    return {"name": name, "c": c, "kp": kp, "group": group, "e0": e0, "mode": mode,
            "ki": ki, "wmax": wmax, "delay": delay}


LOCKSTEP = [
    J("static", 0.0, 2.0, "table", e0=0.3),
    J("base", 0.2, 2.0, "table"),
    J("speed2x", 0.4, 2.0, "table"),
    J("gain2x", 0.2, 4.0, "table"),
    J("lowgain", 0.2, 1.0, "table"),
    J("same_ratio", 0.4, 4.0, "table"),
    J("quiz", 0.3, 3.0, "table"),
    J("init_behind", 0.2, 2.0, "init", e0=0.5),
    J("sat_transient", 0.2, 2.0, "sat", e0=0.5, wmax=0.3),
    J("sat_below_c", 0.2, 2.0, "sat", wmax=0.15),
    J("feedforward", 0.2, 2.0, "alt", e0=0.3, mode="ff"),
    J("pi", 0.2, 2.0, "alt", e0=0.3, mode="pi", ki=1.0),
] + [J(f"delay_kp{k}", 0.2, float(k), "delay", delay=1) for k in (2, 20, 50, 90, 110)] \
  + [J(f"nodelay_kp{k}", 0.2, float(k), "nodelay") for k in (50, 90, 150, 250)]

REALTIME = [J("base", 0.2, 2.0, "rt"), J("speed2x", 0.4, 2.0, "rt"),
            J("gain2x", 0.2, 4.0, "rt"), J("same_ratio", 0.4, 4.0, "rt")]


def emit(kind, **fields):
    print(json.dumps({"kind": kind, **fields}, separators=(",", ":")), flush=True)


def g(x, digits=7):
    return None if x is None else float(f"{x:.{digits}g}")


def version_of(pkg):
    try:
        xml = open(get_package_share_directory(pkg) + "/package.xml").read()
        return re.search(r"<version>([^<]+)</version>", xml).group(1)
    except Exception as exc:  # report, do not guess
        return f"unknown:{type(exc).__name__}"


def ns(stamp):
    return stamp.sec * 10**9 + stamp.nanosec


def mean(xs):
    return sum(xs) / len(xs)


# ---------------------------------------------------------------- part 1: lockstep

class LsPlant(Node):
    """Ideal velocity-input joints: theta += applied_velocity * dt, optional limit and 1-tick delay."""

    def __init__(self, joints, done):
        super().__init__("joint_plant")
        self.joints, self.done = joints, done
        self.theta = [-j["e0"] for j in joints]       # target starts at 0, so e(0) = e0
        self.prev = [0.0] * len(joints)
        self.applied = [0.0] * len(joints)
        self.sat_ticks = [0] * len(joints)
        self.log = [[th] for th in self.theta]
        self.k, self.stale = 0, 0
        self.pub = self.create_publisher(JointState, "/ls/joint_states", QOS)
        self.create_subscription(JointState, "/ls/joint_commands", self.on_cmd, QOS)

    def stamp(self, k):
        return Time(nanoseconds=T0_NS + k * DT_NS).to_msg()

    def publish(self):
        msg = JointState()
        msg.header.stamp = self.stamp(self.k)
        msg.name = [j["name"] for j in self.joints]
        msg.position = list(self.theta)
        msg.velocity = list(self.applied)
        self.pub.publish(msg)

    def on_cmd(self, msg):
        if ns(msg.header.stamp) != T0_NS + self.k * DT_NS:
            self.stale += 1
            return
        for i, j in enumerate(self.joints):
            cmd = msg.velocity[i]
            w = self.prev[i] if j["delay"] else cmd
            self.prev[i] = cmd
            if j["wmax"] is not None and abs(w) > j["wmax"]:
                w = math.copysign(j["wmax"], w)
                self.sat_ticks[i] += 1
            self.applied[i] = w
            self.theta[i] += w * DT
            self.log[i].append(self.theta[i])
        self.k += 1
        if self.k > TICKS:
            self.done.set()
            return
        self.publish()


class LsTarget(Node):
    """Publishes theta_d = c * t at exactly the stamp of each joint state it hears."""

    def __init__(self, joints):
        super().__init__("target_generator")
        self.joints = joints
        self.pub = self.create_publisher(JointState, "/ls/joint_targets", QOS)
        self.create_subscription(JointState, "/ls/joint_states", self.on_state, QOS)

    def on_state(self, msg):
        t = (ns(msg.header.stamp) - T0_NS) / 1e9
        out = JointState()
        out.header.stamp = msg.header.stamp
        out.name = [j["name"] for j in self.joints]
        out.position = [j["c"] * t for j in self.joints]
        out.velocity = [j["c"] for j in self.joints]
        self.pub.publish(out)


class LsController(Node):
    """Pairs state and target by stamp, logs e = theta_d - theta, commands a joint velocity."""

    def __init__(self, joints):
        super().__init__("p_controller")
        self.joints = joints
        self.states, self.targets = {}, {}
        self.e = [[] for _ in joints]
        self.integ = [0.0] * len(joints)
        self.diverged = [None] * len(joints)
        self.last_t = None
        self.pub = self.create_publisher(JointState, "/ls/joint_commands", QOS)
        self.create_subscription(JointState, "/ls/joint_states", self.on_state, QOS)
        self.create_subscription(JointState, "/ls/joint_targets", self.on_target, QOS)

    def on_state(self, msg):
        self.states[ns(msg.header.stamp)] = msg
        self.step(ns(msg.header.stamp))

    def on_target(self, msg):
        self.targets[ns(msg.header.stamp)] = msg
        self.step(ns(msg.header.stamp))

    def step(self, key):
        if key not in self.states or key not in self.targets:
            return
        s, tg = self.states.pop(key), self.targets.pop(key)
        t = (key - T0_NS) / 1e9
        dt = 0.0 if self.last_t is None else t - self.last_t
        self.last_t = t
        cmd = []
        for i, j in enumerate(self.joints):
            e = tg.position[i] - s.position[i]
            self.e[i].append(e)
            if self.diverged[i] is None and abs(e) > DIVERGE:
                self.diverged[i] = t
            if self.diverged[i] is not None:
                cmd.append(0.0)
            elif j["mode"] == "ff":
                cmd.append(tg.velocity[i] + j["kp"] * e)
            elif j["mode"] == "pi":
                self.integ[i] += e * dt
                cmd.append(j["kp"] * e + j["ki"] * self.integ[i])
            else:
                cmd.append(j["kp"] * e)
        out = JointState()
        out.header.stamp = s.header.stamp
        out.name = [j["name"] for j in self.joints]
        out.velocity = cmd
        self.pub.publish(out)


def settle_time(e, pred):
    base = abs(e[0] - pred) if abs(e[0] - pred) > 1e-12 else abs(pred)
    if base == 0.0:
        return 0.0
    band = 0.02 * base
    last_out = max((k for k, x in enumerate(e) if abs(x - pred) > band), default=-1)
    return (last_out + 1) * DT


def analyze_lockstep(j, e, th, sat_ticks, diverged):
    w1, w2 = int(round(1 / DT)), int(round(2 / DT))
    tail = e[-w1:]
    e_ss = mean(tail)
    pred = j["c"] / j["kp"] if j["mode"] == "p" else 0.0
    row = {"j": j["name"], "c": j["c"], "kp": j["kp"], "pred": g(pred)}
    if diverged is None:
        row.update(e_ss=g(e_ss, 9), resid=float(f"{e_ss - pred:.2e}"))
    if diverged is None:
        row["speed"] = g((th[-1] - th[-1 - w1]) / (w1 * DT), 9)
    if j["group"] in ("table", "init", "alt"):
        row["kp_e"] = g(j["kp"] * e_ss, 9) if j["mode"] == "p" else None
        row["tail_span"] = float(f"{max(tail) - min(tail):.2e}")
        row["settle_s"] = g(settle_time(e, pred), 4)
        row["settle_ct_s"] = g(math.log(50) / j["kp"], 4) if pred != e[0] else None
    if j["group"] == "sat":
        row["sat_ticks"] = sat_ticks
        row["growth"] = g((e[-1] - e[-1 - w2]) / (w2 * DT), 6)
        row["settle_s"] = g(settle_time(e, pred), 4)
    if j["group"] in ("delay", "nodelay"):
        span = e if diverged is None else e[:int(round(diverged / DT)) + 1]
        dev = [x - pred for x in span]
        row["kp_dt"] = g(j["kp"] * DT, 3)
        row["max_abs"] = g(max(abs(x) for x in span), 4)
        row["flips"] = sum(1 for a, b in zip(dev, dev[1:]) if a * b < 0 and abs(a) > 1e-12 and abs(b) > 1e-12)
        row["div_t"] = diverged
        if diverged is None:
            row["ovs"] = g((max(span) - pred) / pred, 4)
            row["settle_s"] = g(settle_time(e, pred), 4)
    return row


def run_lockstep(executor):
    done = threading.Event()
    plant, target, ctrl = LsPlant(LOCKSTEP, done), LsTarget(LOCKSTEP), LsController(LOCKSTEP)
    for n in (plant, target, ctrl):
        executor.add_node(n)
    deadline = time.monotonic() + 10
    while not (plant.pub.get_subscription_count() >= 2 and target.pub.get_subscription_count() >= 1
               and ctrl.pub.get_subscription_count() >= 1):
        if time.monotonic() > deadline:
            raise RuntimeError("lockstep discovery timeout")
        time.sleep(0.02)
    started = time.monotonic()
    plant.publish()
    finished = done.wait(40)
    wall = time.monotonic() - started
    emit("ls_loop", ticks=plant.k - 1, dt=DT, completed=finished, wall_s=g(wall, 4),
         ms_per_tick=g(1000 * wall / max(plant.k, 1), 4), stale=plant.stale,
         samples=len(ctrl.e[0]), divergence_limit=DIVERGE)
    if not finished:
        raise RuntimeError("lockstep loop did not finish")
    rows = []
    for i, j in enumerate(LOCKSTEP):
        row = analyze_lockstep(j, ctrl.e[i], plant.log[i], plant.sat_ticks[i], ctrl.diverged[i])
        rows.append(row)
        emit("ls_" + j["group"], **row)
    for n in (plant, target, ctrl):
        executor.remove_node(n)
        n.destroy_node()
    return {r["j"]: r for r in rows}


# ---------------------------------------------------------------- part 2: wall clock

class RtPlant(Node):
    def __init__(self, joints):
        super().__init__("rt_joint_plant")
        self.joints = joints
        self.theta = [0.0] * len(joints)
        self.cmd = [0.0] * len(joints)
        self.last = None
        self.dts = []
        self.pub = self.create_publisher(JointState, "/rt/joint_states", QOS)
        self.create_subscription(JointState, "/rt/joint_commands", self.on_cmd, QOS)

    def on_cmd(self, msg):
        self.cmd = list(msg.velocity)

    def tick(self):
        now = self.get_clock().now()
        if self.last is not None:
            dt = (now - self.last).nanoseconds / 1e9
            self.dts.append(dt)
            for i in range(len(self.theta)):
                self.theta[i] += self.cmd[i] * dt
        self.last = now
        msg = JointState()
        msg.header.stamp = now.to_msg()
        msg.name = [j["name"] for j in self.joints]
        msg.position = list(self.theta)
        msg.velocity = list(self.cmd)
        self.pub.publish(msg)


class RtTarget(Node):
    def __init__(self, joints, t0):
        super().__init__("rt_target_generator")
        self.joints, self.t0 = joints, t0
        self.pub = self.create_publisher(JointState, "/rt/joint_targets", QOS)

    def tick(self):
        now = self.get_clock().now()
        t = (now.nanoseconds - self.t0) / 1e9
        msg = JointState()
        msg.header.stamp = now.to_msg()
        msg.name = [j["name"] for j in self.joints]
        msg.position = [j["c"] * t for j in self.joints]
        msg.velocity = [j["c"] for j in self.joints]
        self.pub.publish(msg)


class RtController(Node):
    """Naive P loop: latest state and latest target, no stamp alignment."""

    def __init__(self, joints, t0):
        super().__init__("rt_p_controller")
        self.joints, self.t0 = joints, t0
        self.state = self.target = None
        self.log, self.periods, self.last = [], [], None
        self.pub = self.create_publisher(JointState, "/rt/joint_commands", QOS)
        self.create_subscription(JointState, "/rt/joint_states", self.on_state, QOS)
        self.create_subscription(JointState, "/rt/joint_targets", self.on_target, QOS)

    def on_state(self, msg):
        self.state = msg

    def on_target(self, msg):
        self.target = msg

    def tick(self):
        now = self.get_clock().now().nanoseconds
        if self.last is not None:
            self.periods.append((now - self.last) / 1e9)
        self.last = now
        if self.state is None or self.target is None:
            return
        e = [self.target.position[i] - self.state.position[i] for i in range(len(self.joints))]
        skew = (ns(self.target.header.stamp) - ns(self.state.header.stamp)) / 1e9
        self.log.append(((now - self.t0) / 1e9, e, skew))
        out = JointState()
        out.header.stamp = self.get_clock().now().to_msg()
        out.name = [j["name"] for j in self.joints]
        out.velocity = [j["kp"] * x for j, x in zip(self.joints, e)]
        self.pub.publish(out)


class RtMonitor(Node):
    """Error at the state's own stamp: extrapolate the latest target with its velocity field."""

    def __init__(self, joints, t0):
        super().__init__("rt_monitor")
        self.joints, self.t0 = joints, t0
        self.target = None
        self.log = []
        self.create_subscription(JointState, "/rt/joint_states", self.on_state, QOS)
        self.create_subscription(JointState, "/rt/joint_targets", self.on_target, QOS)

    def on_target(self, msg):
        self.target = msg

    def on_state(self, msg):
        if self.target is None:
            return
        ts = ns(msg.header.stamp)
        lag = (ts - ns(self.target.header.stamp)) / 1e9
        e = [self.target.position[i] + self.target.velocity[i] * lag - msg.position[i]
             for i in range(len(self.joints))]
        self.log.append(((ts - self.t0) / 1e9, e, list(msg.position)))


def run_realtime(executor):
    plant = RtPlant(REALTIME)
    t0 = plant.get_clock().now().nanoseconds
    target, ctrl, mon = RtTarget(REALTIME, t0), RtController(REALTIME, t0), RtMonitor(REALTIME, t0)
    nodes = (plant, target, ctrl, mon)
    for n in nodes:
        executor.add_node(n)
    deadline = time.monotonic() + 10
    while not (plant.pub.get_subscription_count() >= 2 and target.pub.get_subscription_count() >= 2
               and ctrl.pub.get_subscription_count() >= 1):
        if time.monotonic() > deadline:
            raise RuntimeError("realtime discovery timeout")
        time.sleep(0.02)
    t0 = plant.get_clock().now().nanoseconds
    for n in (target, ctrl, mon):
        n.t0 = t0
    timers = [plant.create_timer(1 / 200, plant.tick), target.create_timer(1 / 100, target.tick),
              ctrl.create_timer(1 / 50, ctrl.tick)]
    time.sleep(RT_SECONDS)
    for tm in timers:
        tm.cancel()
    start = RT_SECONDS - RT_WINDOW
    c_win = [r for r in ctrl.log if r[0] >= start]
    m_win = [r for r in mon.log if r[0] >= start]
    emit("rt_loop", seconds=RT_SECONDS, window_s=RT_WINDOW, ctrl_samples=len(c_win), mon_samples=len(m_win),
         ctrl_period_mean=g(mean(ctrl.periods), 4), ctrl_period_max=g(max(ctrl.periods), 4),
         plant_dt_mean=g(mean(plant.dts), 4), plant_dt_max=g(max(plant.dts), 4),
         skew_mean_s=g(mean([r[2] for r in c_win]), 4))
    rows = {}
    for i, j in enumerate(REALTIME):
        pred = j["c"] / j["kp"]
        perceived = [r[1][i] for r in c_win]
        aligned = [r[1][i] for r in m_win]
        am = mean(aligned)
        sd = math.sqrt(mean([(x - am) ** 2 for x in aligned]))
        (ta, _, first), (tb, _, last) = m_win[0], m_win[-1]
        pa, pb = first[i], last[i]
        rows[j["name"]] = am
        emit("rt_joint", j=j["name"], c=j["c"], kp=j["kp"], pred=g(pred), perceived_mean=g(mean(perceived), 6),
             aligned_mean=g(am, 6), aligned_sd=g(sd, 3), aligned_min=g(min(aligned), 6),
             aligned_max=g(max(aligned), 6), excess_over_c_s=g((am - pred) / j["c"], 4), speed=g((pb - pa) / (tb - ta), 6),
             kp_perceived=g(j["kp"] * mean(perceived), 6))
    for n in nodes:
        executor.remove_node(n)
        n.destroy_node()
    return rows


# ---------------------------------------------------------------- main

def main():
    emit("env", python=sys.version.split()[0], rclpy=version_of("rclpy"), sensor_msgs=version_of("sensor_msgs"),
         std_msgs=version_of("std_msgs"), rmw=__import__("os").environ.get("RMW_IMPLEMENTATION", "default"))
    rclpy.init()
    executor = SingleThreadedExecutor()

    def spin():
        try:
            executor.spin()
        except ExternalShutdownException:
            pass

    thread = threading.Thread(target=spin, daemon=True)
    thread.start()
    code = 0
    try:
        ls = run_lockstep(executor)
        rt = run_realtime(executor)
        table = [r for r in ls.values() if r["j"] in
                 ("static", "base", "speed2x", "gain2x", "lowgain", "same_ratio", "quiz")]
        p_rows = [r for r in table if r["j"] != "static"] + [ls["init_behind"]]
        emit("summary",
             table_max_abs_resid=max(abs(r["resid"]) for r in table + [ls["init_behind"]]),
             table_within_1e6=all(abs(r["resid"]) <= 1e-6 for r in table + [ls["init_behind"]]),
             speed_eq_c_1e6=all(abs(r["speed"] - r["c"]) <= 1e-6 for r in p_rows),
             kp_e_eq_c_1e6=all(abs(r["kp_e"] - r["c"]) <= 1e-6 for r in p_rows),
             alt_within_1e6=all(abs(ls[n]["resid"]) <= 1e-6 for n in ("feedforward", "pi")),
             ratio_speed2x=g(ls["speed2x"]["e_ss"] / ls["base"]["e_ss"], 9),
             ratio_gain2x=g(ls["gain2x"]["e_ss"] / ls["base"]["e_ss"], 9),
             same_ratio_settle=[ls["base"]["settle_s"], ls["same_ratio"]["settle_s"]],
             rt_ratio_speed2x=g(rt["speed2x"] / rt["base"], 5),
             rt_ratio_gain2x=g(rt["gain2x"] / rt["base"], 5),
             rt_ratio_same=g(rt["same_ratio"] / rt["base"], 5))
    except Exception as exc:
        emit("error", error=f"{type(exc).__name__}: {exc}")
        code = 1
    finally:
        executor.shutdown(timeout_sec=5)   # stop spinning before the context goes away
        thread.join(timeout=5)
        rclpy.try_shutdown()
    return code


if __name__ == "__main__":
    sys.exit(main())
