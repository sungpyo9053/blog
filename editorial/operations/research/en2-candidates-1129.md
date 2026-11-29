# EN 글 답변 후보 (2026-11-29, 마케팅)

게시는 하지 않았다. 후보만 모았다. 모든 조회는 읽기 전용(gh search/api, Discourse 공개 JSON)이었다.

## 조사 범위

- 우리 공개 EN 글: `hunt_en-sitemap.xml`에서 68편을 가져왔다.
- GitHub: ros2/rclpy, rclcpp, launch, launch_ros, rosbag2, geometry2, ros2cli, rmw_cyclonedds, rmw_fastrtps, rmw_zenoh, rosidl, rosidl_python, rcl, rviz, message_filters, demos, ros2, ros2_documentation, ros-perception/image_common, vision_opencv, image_pipeline, perception_pcl, ros-controls/ros2_control, colcon/colcon-core, colcon-ros, ament/ament_cmake, ament_lint, rosdep, gazebosim/ros_gz, gz-sim. 대상은 열린 이슈 중 최근 60일 안에 갱신된 것이다. 우리 글의 오류 문자열 약 70개로 GitHub 전역 검색도 했다.
- Discourse: 2026-11-29 기준 `discourse.ros.org`는 `discourse.openrobotics.org`로 넘어간다. `/latest.json` 6쪽과 `/search.json`으로 오류 문자열 33개를 찾아봤다.
- 우리 계정(sungpyo9053)이 최근 GitHub에 단 답글: 마지막이 11/26 vision_opencv#535다. 그래서 오늘 1건은 하루 1건 규칙 안에 든다.

## 결론

**엄격 기준(같은 오류, 같은 원인, 아직 아무도 같은 답을 안 함)을 통과한 곳은 1건이다.** 2~5위는 참고로 남긴 것이고 게시 비권장이다. Discourse는 최근 글 대부분이 공지·홍보였고, 우리 글과 같은 오류를 묻는 열린 질문은 없었다.

## Top 5

| 순위 | URL | 제목 | 날짜(작성/최종) | 정확한 오류·증상 | 답이 되는 우리 글 | 엄격 판정 | 같은 답 이미 있음? | 권고 |
|---|---|---|---|---|---|---|---|---|
| 1 | https://github.com/ros-perception/vision_opencv/issues/617 | cannot convert `rgb8` | 11-25 / 11-26 | Lyrical, pip `opencv-python 5.0.0.93`(~/.local)이 있으면 `cv2_to_imgmsg(img, "rgb8")`에서 `KeyError: 16`. 작성자는 pip 패키지를 지워서 해결했고 "cvtype_to_name은 런타임에 만드는데 왜 버전에 따라 깨지나?"라고 되물었다. 아직 답이 없다. | https://huntlab.app/en/ros2-cv-bridge-numpy-2-array-api-not-found-compiled-using-numpy-1x/ | **통과.** 같은 오류, 같은 버전(5.0.0.93), 같은 배포판(Lyrical)을 실측했다. 원인 설명도 글에 있다(CV_8UC3가 4.x에선 16, 5.0에선 64이고 C++ 쪽은 4.x 코드를 반환). `core.py`(lyrical 브랜치) 77–88행에서 `cvtype_to_name`이 Python `cv2` 상수로 만들어진다는 것도 확인했다. | 없음. ahcorde는 재현하지 못했고 작성자는 우회법만 찾았다. 원인을 설명한 답은 아직 없다. | **게시 후보 1순위** |
| 2 | https://discourse.openrobotics.org/t/simple-c-node-to-get-more-accurate-topic-frequency/57741 | Simple C++ node to get more accurate topic frequency | 08-29 / 10-21 | `ros2 topic hz`가 고주파·대용량 토픽에서 부정확하다는 문제. 질문이 아니라 도구 공개와 토론 글이다. | https://huntlab.app/en/ros2-topic-hz-bw-inaccurate-high-rate-measured/ | 부분 일치. 우리는 108B 메시지로 10kHz까지 측정했지만, 이 스레드의 초점은 대용량(이미지·버퍼)과 관찰자 비용이다. 우리는 대용량 메시지를 테스트하지 않았다. | 비슷한 실측(TanayK07)이 이미 있다. | 비권장. 열린 질문이 없고 보탤 것도 적다. |
| 3 | https://github.com/autonomous-robot-project/robot-docs/issues/55 | Sequenciador publica após o shutdown | 11-13 / 11-13 | `RCLError: Failed to publish: publisher's context is invalid`. 종료 뒤에 publish를 호출한다. | https://huntlab.app/en/ros-2-python-node-shutdown-ctrl-c-sigterm-rcl-shutdown-already-called/ | 부분 일치. 우리 글은 spin 주변 예외와 `try_shutdown`을 다룬다. 종료 뒤 publish 오류는 측정하지 않았다. | 원인은 작성자가 이미 적었다(팀 내부 기록용 이슈). | 비권장. 소규모 팀 저장소의 내부 메모이고, 질문이 아니다. |
| 4 | https://github.com/ros2/ros2cli/issues/1030 | ros2 node list shows no nodes after long-running | 2025-05-15 / 2026-10-15 | 8~9시간 실행 뒤 `ros2 node list`가 비고 `NODE_NAME_UNKNOWN`이 뜬다(Humble, Fast DDS). | https://huntlab.app/en/ros2-node-list-shows-killed-nodes-ros2-daemon-stale/ | **불일치.** 우리 글은 죽은 노드가 남아 보이는 반대 증상을 다룬다. daemon 재시작은 이미 제안됐고 효과가 없었다. | 해당 없음 | 제외 |
| 5 | https://github.com/ros2/ros2cli/issues/843 | ros2 topic hz perform worse than c++ code, also worse in another docker container | 2023-07-18 / 2026-10-18 | 컨테이너 2개 중 한쪽에서만 hz가 낮게 나온다. | https://huntlab.app/en/ros2-topic-hz-bw-inaccurate-high-rate-measured/ | 불일치에 가깝다. 핵심은 컨테이너 간 shared memory인데 우리 hz 글은 컨테이너 간을 테스트하지 않았다. | 메인테이너(fujitatomoya)가 shared memory 원인을 이미 설명했고 실측 보강(TanayK07)도 있다. | 제외 |

## 확인했지만 뺀 곳 (이유)

- **이미 우리가 답한 곳:** rclpy#1351(generator already executing), ros2/ros2#1577(easy_install), ament_lint#545(flake8), rclpy#1731(SIGTERM RCLError), vision_opencv#535(NumPy 2), ros2cli#1043. 중복 답글은 금지다.
- **이슈 본문에 같은 해결책이 이미 있는 곳:** smarobix/ctrl-hackathon-2026-kit#2(Cyclone `MaxAutoParticipantIndex`, 우리 free-participant-index 글과 같은 답), RaulIQ/robocell#85, alitalhq/ika-ros#8(둘 다 소유자가 직접 쓴 할 일 이슈이고 `ExternalShutdownException` 처리법이 이미 적혀 있다).
- **이미 답이 달린 곳:** ros-drivers/transport_drivers#101(`asio_cmake_module`: apt 설치로 해결됐고 PR 2건이 대기 중), colcon-core#678(NO TESTS RAN: 우회법이 여러 개 있고, 우리 글은 이 경우를 다루지 않는다).
- **원인이 다른 곳:** rosbag2#2354(`--exclude-topics /tf_static`이 안 먹는 필터 버그로, 우리 tf_static QoS 글과 다르다), launch_ros#593(set_parameter 타입 지정 기능 요청이고 PR #594가 진행 중이다), rmw_fastrtps#984(LOCALHOST 32 참가자 한계, 메인테이너가 PR로 대응 중), ros2cli#1009·rmw_zenoh#242(daemon 설계 논의), isc-fs#43(lifecycle 해체 중 InvalidHandle, 우리 글 범위 밖).

## 1위 답글 초안 (영어, 125단어, 링크 1개)

대상: https://github.com/ros-perception/vision_opencv/issues/617

```
The `KeyError` comes from two OpenCV versions in one process. `CvBridge.__init__` builds `cvtype_to_name` from the Python `cv2` module, which here is the pip opencv-python 5.0.0.93 in `~/.local` (user site-packages come before the apt `python3-opencv` on `sys.path`). The key it looks up comes from `getCvType()` in the compiled `cv_bridge_boost` module, built against the apt OpenCV 4.x. OpenCV 5 changed the type codes: `CV_8UC3` is 16 in 4.x and 64 in 5.0. The table has 64, the C++ side returns 16, so `KeyError: 16`. NumPy isn't involved.

In my runs, opencv-python 5.0.0.93 gave this same error on Humble, Jazzy and Lyrical, and `opencv-python<5` (4.14.0.94) worked on Lyrical. Removing the pip wheel, as you did, is the cleanest fix.

Measurements: https://huntlab.app/en/ros2-cv-bridge-numpy-2-array-api-not-found-compiled-using-numpy-1x/

(Drafted with AI assistance; tested on ros:lyrical-ros-base.)
```

게시 전 확인할 것:
- 글이 실제로 테스트한 범위: 2026-10-28 `ros:lyrical-ros-base`, apt `python3-opencv 4.10.0`, pip `opencv-python 5.0.0.93`에서 `KeyError: 16`을 확인했고 `4.14.0.94`는 정상이었다. 그래서 AI 노트의 "tested on ros:lyrical-ros-base"는 사실이다.
- `pip install --user`(~/.local)는 글의 "Not tested" 목록에 있다. 초안의 sys.path 순서 문장은 측정값이 아니라 Python의 일반 동작이다. 표현을 더 줄이고 싶으면 괄호 부분을 빼도 답은 성립한다.
- 같은 저장소(vision_opencv)에 11/26 #535 답글을 단 지 3일째다. 하루 1건 규칙에는 걸리지 않는다.
- 게시 직전에 이슈가 여전히 open·unlocked인지, 그사이 원인 설명 답이 달리지 않았는지 다시 확인할 것.
