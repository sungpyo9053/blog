#!/usr/bin/env python3
"""Build the per-run table from run_*.log, cmd_vel_*.csv, launch_*.log, gzstats_*.txt only."""
import glob, re, csv, math, statistics, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rows = []
for f in glob.glob("run_*_*.log"):
    tol, n = re.match(r"run_(.+)_(\d+)\.log", f).groups()
    t = open(f).read()
    def g(p, cast=str):
        m = re.search(p, t); return cast(m.group(1)) if m else None
    lg = open(f"launch_{tol}_{n}.log", errors="replace").read() if os.path.exists(f"launch_{tol}_{n}.log") else ""
    cv = list(csv.DictReader(open(f"cmd_vel_{tol}_{n}.csv"))) if os.path.exists(f"cmd_vel_{tol}_{n}.csv") else []
    gz = []
    if os.path.exists(f"gzstats_{tol}_{n}.txt"):
        for line in open(f"gzstats_{tol}_{n}.txt"):
            m = re.match(r"\s*([\d.]+),", line)
            if m: gz.append(float(m.group(1)))
    rows.append(dict(tol=float(tol), tol_s=tol, n=int(n), status=g(r"status=(\S+)"), wall=g(r"wall_s=([\d.]+)"), sim=g(r"sim_s=([\d.]+)"),
        xy=g(r"xy_err=([\d.]+)"), yaw_final=g(r"yaw_err_deg=(-?[\d.]+)"),
        yaw_lastcmd=("%.2f" % math.degrees(float(cv[-1]["yaw_err"]))) if cv else None,
        spin_msgs=g(r"spin_msgs=(\d+)"), spin_sim=g(r"spin_span_sim_s=([\d.]+)"), rot=g(r"rotated_deg_after_within_tol=([\d.]+)"),
        flips=g(r"angz_sign_flips=(\d+)"), fail=lg.count("Failed to make progress"), spin_rec=lg.count("Running spin"),
        backup=lg.count("Running backup"), missed=lg.count("Control loop missed its desired rate"),
        rtf_gz=("%.2f" % statistics.mean(gz)) if gz else None, yaw_param=g(r"yaw_goal_tolerance = ([\d.e-]+)")))
rows.sort(key=lambda r: (-r["tol"], r["n"]))
hdr = ["yaw_goal_tol (rad)", "param read back", "run", "status", "wall s", "sim s", "xy err m", "yaw err deg (map, after result)", "yaw err deg (map, last cmd_vel)",
       "in-place cmd_vel msgs after xy<=0.25", "span sim s", "rotated deg after xy<=0.25", "ang.z sign flips", "Failed to make progress", "recovery spins", "recovery backups", "missed 20Hz warns", "gzstats mean RTF"]
keys = ["tol_s", "yaw_param", "n", "status", "wall", "sim", "xy", "yaw_final", "yaw_lastcmd", "spin_msgs", "spin_sim", "rot", "flips", "fail", "spin_rec", "backup", "missed", "rtf_gz"]
print("| " + " | ".join(hdr) + " |"); print("|" + "---|" * len(hdr))
for r in rows: print("| " + " | ".join("not measured" if r[k] is None else str(r[k]) for k in keys) + " |")
