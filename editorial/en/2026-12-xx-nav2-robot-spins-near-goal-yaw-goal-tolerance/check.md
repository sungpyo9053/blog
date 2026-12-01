# check.md — sources for every number and first-person sentence in article.html

Evidence root: `evidence/nav2yaw/` (below as `E/`). UX = `user-experience.md`.

## First-person sentences → user-experience.md

| Sentence in article | UX line |
|---|---|
| "I ran into this in a simulation with TurtleBot3, ROS 2 Humble and Nav2: the robot kept rotating in place near the goal." | L2 증상 (목표 근처에서 계속 돌았음) + L3 환경 (시뮬레이션, TurtleBot3, ROS 2 Humble) |
| "I fixed it by increasing `yaw_goal_tolerance`." | L4 고친 방법 (yaw_goal_tolerance 늘림) |
| "I don't have the original value, the value I raised it to, an error message or a screenshot from that run." | L5 원래 값·늘린 값·에러 메시지·사진 없음 |
| "It does not prove that the same thing happened in my run." | L5 (no original data) — a disclaimer, no new fact |
| "So the reproduction used waffle, which may not be the model from my run." | L3 (model not specified, only "TurtleBot3") |
| "The reproduction doesn't give one right number, and I don't know which value fixed my run." | L5 (늘린 값 없음) |

No other "I/my/me" in the article (checked by regex).

## Numbers → evidence

| Number in article | Source |
|---|---|
| 2026-12-01, ros:humble-ros-base, navigation2 1.1.20, Gazebo 11.10.2, waffle, tb3_simulation_launch.py | E/summary.md (Environment), E/versions.txt, E/Dockerfile |
| nav2-bringup 1.1.20, turtlebot3-gazebo 2.3.8, gazebo-ros 3.9.0 | E/versions.txt |
| controller_frequency 20.0, required_movement_radius 0.5, movement_time_allowance 10.0, stateful True, xy_goal_tolerance 0.25, yaw_goal_tolerance 0.25, FollowPath xy_goal_tolerance 0.25, critics list, RotateToGoal.scale 32.0 / slowing_factor 5.0 / lookahead_time -1.0 | E/nav2_params_default.yaml lines 115–181 |
| 0.25 rad ≈ 14.3 deg | arithmetic (0.25 × 180/π = 14.32) |
| launch command `params_file:=/w/params/nav2_params_yaw_TOL.yaml` | E/summary.md (Exact commands), E/run_one.sh L14 |
| `Node not found` from ros2 param get | E/failed_attempts/NOTES.txt L2, E/failed_attempts/run_0.25_1_attempt2.log L13–14 |
| PARAM lines (0.001, 0.25, True, DWBLocalPlanner) | E/run_0.001_3.log L4–7 |
| 48 runs, read-back = file value | E/table.md ("param read back" column) |
| RTF 0.91–0.97, 2 vCPU | E/summary.md (Environment) |
| `Unable to find uri[model://turtlebot3_world]`, GAZEBO_MODEL_PATH fix | E/summary.md (Changes 1), E/failed_attempts/NOTES.txt L1 |
| spawn (-2.0, -0.5, yaw 0), goal x=-0.55 y=-0.55 yaw 1.5708, ~90° final turn, 120 s timeout | E/summary.md (Procedure) |
| Tolerances 0.5 … 0.0001; run counts 3/6 | E/table.md |
| 0.25 m radius for spin metrics | E/summary.md (Procedure) |
| Table ranges per tolerance (span, flips, Failed-to-make-progress runs, yaw err after result) | E/table.md, aggregated min–max per tolerance (columns "span sim s", "ang.z sign flips", "Failed to make progress", "yaw err deg (map, after result)") |
| all SUCCEEDED, none hit timeout, no endless spin down to 0.0001 | E/summary.md (What the table shows, bullet 1) |
| 0.25: 3.1–3.3 s, no flips | E/table.md rows 0.25 |
| 11 of 12 runs at 0.01/0.005 within 11.6 s and ≤6 flips (exception: 0.01 run 5, 22.5 s, 32 flips) | E/table.md rows 0.01, 0.005 |
| 13.62–14.10 deg (0.25), about 27 deg (0.5: 27.35–27.61) | E/table.md |
| final xy 0.198–0.250 m | E/summary.md bullet 6 (0.1981–0.2499 in table) |
| 0.0526 rad/s smallest commanded speed | E/summary.md bullet 3; E/cmd_vel_0.001_3.csv |
| CSV rows (sim 26.3, 29.1, 32.0, 40.7, 46.4, 52.1; ang_z ±0.0526; yaw_err 0.0335, 0.0315, 0.0224, 0.0281, 0.0153, 0.0428) | E/cmd_vel_0.001_3.csv (rounded to 4 decimals) |
| sim 26.3–58.0 s window: x = -0.7638, commands only ±0.0526/0, yaw_err 0.015–0.061 rad | E/cmd_vel_0.001_3.csv, filtered sim_s 26.3–58 (awk) |
| 71 flips, 49.1 s, 4× Failed to make progress, 57.0 s wall | E/table.md row 0.001 run 3; E/launch_0.001_3.log L508–568 |
| log lines `Failed to make progress`, `Aborting handle` (timestamp 1796084528.261485284 / .261724710), `Running spin`, `Turning 1.57 for spin behavior.`, `spin completed successfully`, `Reached the goal!`, `Goal succeeded` | E/launch_0.001_3.log (lines ~508–568; prefixes and timestamps of the spin block trimmed) |
| 8.67–10.50 s wall at 0.25 | E/table.md rows 0.25 |
| FMP in 6/6 at 0.0001, 5/6 at 0.0005, 0 at ≥0.02 | E/summary.md bullet 4 |
| ≤3 direction changes from 0.02 to 0.5 | E/table.md (max flips 3 at 0.02 run 3) |
| 0.27 vs 0.17 deg (0.005 run 1) | E/summary.md (Not measured, bullet 1) |

## Open points for owner fact-check
- Owner's TurtleBot3 model (burger/waffle) unknown; article says the reproduction may differ.
- `ros2 param get` command is shown as the usual check but was not run successfully in the reproduction (stated in article).
