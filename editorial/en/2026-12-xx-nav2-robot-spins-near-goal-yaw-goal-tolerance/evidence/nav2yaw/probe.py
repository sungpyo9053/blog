#!/usr/bin/env python3
"""Set initial pose, send one NavigateToPose goal, log /cmd_vel with robot pose (tf map->base_footprint).
usage: probe.py OUT_PREFIX GOAL_X GOAL_Y GOAL_YAW XY_TOL TIMEOUT_WALL_S"""
import sys, time, math, csv
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.time import Time
from geometry_msgs.msg import Twist, PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose
from rosgraph_msgs.msg import Clock
from action_msgs.msg import GoalStatus
import tf2_ros

out, gx, gy, gyaw, xytol, tmo = sys.argv[1], *map(float, sys.argv[2:7])
STATUS = {GoalStatus.STATUS_SUCCEEDED: "SUCCEEDED", GoalStatus.STATUS_ABORTED: "ABORTED", GoalStatus.STATUS_CANCELED: "CANCELED"}

def yaw_of(q): return math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))
def wrap(a): return math.atan2(math.sin(a), math.cos(a))

rclpy.init()
n = Node("yaw_probe", parameter_overrides=[rclpy.Parameter("use_sim_time", rclpy.Parameter.Type.BOOL, True)])
buf = tf2_ros.Buffer(); tf2_ros.TransformListener(buf, n)
class _C(dict):
    def __getitem__(self, k): return n.get_clock().now().nanoseconds*1e-9
clock = _C()
log = open(out + ".log", "a")
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()

def pose():
    try:
        t = buf.lookup_transform("map", "base_footprint", Time())
        return t.transform.translation.x, t.transform.translation.y, yaw_of(t.transform.rotation)
    except Exception:
        return None

rows = []; state = {"t0w": None}
def on_cmd(m):
    p = pose(); w = time.time()
    if state["t0w"] is None or p is None: return
    d = math.hypot(p[0]-gx, p[1]-gy); ye = wrap(gyaw - p[2])
    rows.append([round(w - state["t0w"], 3), clock["t"], m.linear.x, m.angular.z, p[0], p[1], p[2], d, ye])
n.create_subscription(Twist, "/cmd_vel", on_cmd, 50)

# initial pose = spawn pose (-2.0, -0.5, 0)
ip = n.create_publisher(PoseWithCovarianceStamped, "/initialpose", 10)
msg = PoseWithCovarianceStamped(); msg.header.frame_id = "map"
msg.pose.pose.position.x, msg.pose.pose.position.y, msg.pose.pose.orientation.w = -2.0, -0.5, 1.0
msg.pose.covariance[0] = msg.pose.covariance[7] = 0.25; msg.pose.covariance[35] = 0.0685
ac = ActionClient(n, NavigateToPose, "navigate_to_pose")
t_wait = time.time()
while not ac.wait_for_server(timeout_sec=2.0):
    if time.time() - t_wait > 400: P("ERROR navigate_to_pose server not available after 400 s"); sys.exit(2)
P("action server up after wall s", round(time.time()-t_wait, 1))
while pose() is None:
    msg.header.stamp = n.get_clock().now().to_msg(); ip.publish(msg)
    rclpy.spin_once(n, timeout_sec=1.0)
    if time.time() - t_wait > 500: P("ERROR no map->base_footprint tf"); sys.exit(3)
P("tf map->base_footprint available; pose", pose())
from rcl_interfaces.srv import GetParameters
pc = n.create_client(GetParameters, "/controller_server/get_parameters")
if pc.wait_for_service(timeout_sec=20):
    names = ["general_goal_checker.yaw_goal_tolerance", "general_goal_checker.xy_goal_tolerance", "general_goal_checker.stateful", "FollowPath.plugin", "FollowPath.xy_goal_tolerance", "FollowPath.critics"]
    pf = pc.call_async(GetParameters.Request(names=names))
    while not pf.done(): rclpy.spin_once(n, timeout_sec=0.1)
    for k, v in zip(names, pf.result().values):
        P("PARAM controller_server", k, "=", {1: v.bool_value, 3: v.double_value, 4: v.string_value, 9: list(v.string_array_value)}.get(v.type, v))
else: P("PARAM controller_server get_parameters service not available")
t_settle = time.time()
while time.time() - t_settle < 10: rclpy.spin_once(n, timeout_sec=0.1)   # let costmaps settle

g = NavigateToPose.Goal(); g.pose.header.frame_id = "map"
g.pose.pose.position.x, g.pose.pose.position.y = gx, gy
g.pose.pose.orientation.z, g.pose.pose.orientation.w = math.sin(gyaw/2), math.cos(gyaw/2)
P("start pose", pose(), "goal", gx, gy, gyaw)
c0 = clock["t"]; state["t0w"] = time.time()
fut = ac.send_goal_async(g)
while not fut.done(): rclpy.spin_once(n, timeout_sec=0.1)
gh = fut.result()
if not gh.accepted: P("RESULT REJECTED"); sys.exit(4)
rf = gh.get_result_async(); status = "TIMEOUT"
while time.time() - state["t0w"] < tmo:
    rclpy.spin_once(n, timeout_sec=0.05)
    if rf.done(): status = STATUS.get(rf.result().status, str(rf.result().status)); break
tw = time.time() - state["t0w"]; c1 = clock["t"]; fp = pose()
if status == "TIMEOUT":
    cf = gh.cancel_goal_async(); t = time.time()
    while not cf.done() and time.time()-t < 10: rclpy.spin_once(n, timeout_sec=0.1)
with open(out.replace("run_", "cmd_vel_") + ".csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["wall_s","sim_s","lin_x","ang_z","x","y","yaw","dist_to_goal","yaw_err"]); w.writerows(rows)
# spin evidence: after first time within xy tolerance
idx = next((i for i, r in enumerate(rows) if r[7] <= xytol), None)
if idx is None: spin = (0, 0.0, 0.0, 0.0, 0)
else:
    near = rows[idx:]
    sp = [r for r in near if abs(r[2]) < 0.01 and abs(r[3]) > 0.05]
    rot = sum(abs(wrap(b[6]-a[6])) for a, b in zip(near, near[1:]))
    signs = sum(1 for a, b in zip(sp, sp[1:]) if a[3]*b[3] < 0)
    spin = (len(sp), (sp[-1][0]-sp[0][0]) if sp else 0.0, (sp[-1][1]-sp[0][1]) if sp and sp[0][1] else 0.0, math.degrees(rot), signs)
P("RESULT status=%s wall_s=%.2f sim_s=%s rtf=%s" % (status, tw, None if c0 is None or c1 is None else round(c1-c0, 2),
  None if c0 is None or c1 is None else round((c1-c0)/tw, 3)))
P("FINAL pose=%s xy_err=%.4f yaw_err_deg=%.2f" % (fp, math.hypot(fp[0]-gx, fp[1]-gy), math.degrees(wrap(gyaw-fp[2]))))
P("NEAR_GOAL first_within_xy_tol_wall_s=%s spin_msgs=%d spin_span_wall_s=%.2f spin_span_sim_s=%.2f rotated_deg_after_within_tol=%.1f angz_sign_flips=%d cmd_vel_msgs_total=%d" %
  (((rows[idx][0] if idx is not None else None),) + spin + (len(rows),)))
