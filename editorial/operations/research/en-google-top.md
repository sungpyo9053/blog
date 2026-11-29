# EN 오류 문자열 쿼리 상위 글 조사 (en-style-analysis.md 후속)

- 작성: 2026-11-29, [조사]
- 도구: WebSearch(standard) 8회, WebFetch, curl(--max-time 30), Stack Exchange 공개 API. 브라우저, UA 위장, TLS 검사 해제는 쓰지 않았다.
- **주의: WebSearch는 Google이 아니다.** 아래 순위는 이 검색 엔진이 돌려준 순서다. Google 순위와 같은지는 확인하지 못했다.
- 수치: 페이지 원문(HTML, 문서 원본 rst/md, SE API)을 받아 스크립트로 셌다. 코드 블록을 뺀 영어 단어 수다. 표와 목록 때문에 근사치다. WebFetch 요약으로만 얻은 값은 "약"을 붙였다.
- 기존 분석(en-style-analysis.md)에서 다룬 소스 유형별 일반론은 반복하지 않는다. 이번에는 "다음에 쓸 8개 오류 문자열에서 실제로 무엇이 상위에 오는가"만 본다.

---

## 1. 요약

1. 상위 5개 40칸 가운데 28칸(70%)이 ROS Answers(answers.ros.org, 지금은 Robotics SE 이관본이나 아카이브로 연결)다. 블로그, dev.to, Medium은 상위 5위 안에 0개다.
2. 기사형 글은 6~17위에 드문드문 있다. 짧다(약 180~380단어). 해결책은 글 중간(약 40~80% 지점)에 나온다. 이미지, FAQ, 측정은 없다.
3. 차이 1: Q&A 채택 답변은 첫 1~2문장에 원인이나 고칠 줄을 준다(해결책이 있는 답변 7개 중 7개). 우리 가이드 1번과 방향이 같다. 다만 우리 새 글(action 글)은 아직 "Short answer:" 라벨을 쓰고 있다.
4. 차이 2: 상위 글 10개 중 FAQ 있는 글이 0개다. 우리 action 글은 FAQ가 5개이고 style_score가 71점이다(목표 80, 감점 이유: FAQ 블록, "Short answer" 시작, 고정 헤딩 "FAQ").
5. 차이 3: 우리 글(약 2,955단어)은 상위 기사형 글보다 8~16배 길다. 대신 상위 글 어디에도 없는 여러 원인 비교와 배포판별 실측이 있다. 같은 오류 문자열로 Q&A를 이기기는 어렵고, 여러 원인을 한 표로 묶는 쪽이 우리 강점이다.

---

## 2. 결과 표 (WebSearch가 보여 준 순서, 상위 5개)

유형: QA = ROS Answers/Robotics SE, 공식 = docs.ros.org·index.ros.org·제품 공식 문서, 회사 = 회사 매뉴얼, 포럼 = Discourse 등, 이슈 = GitHub/GitLab 이슈.

| 쿼리 | 순위 | 유형 | URL |
|---|---|---|---|
| 1 action server | 1 | 공식(MathWorks) | https://kr.mathworks.com/help/ros/ref/ros2actionclient.waitforserver.html |
| | 2 | 공식(MathWorks) | https://jp.mathworks.com/help/ros/ref/ros2actionclient.waitforserver.html |
| | 3 | 공식(MathWorks) | https://ch.mathworks.com/help/ros/ref/waitforserverrosactionclient.html |
| | 4 | 공식(docs.ros.org) | https://docs.ros.org/en/jazzy/p/synchros2/tutorials/actions.html |
| | 5 | QA (서비스 쪽 유사 오류) | https://answers.ros.org/question/400413/ |
| 2 bad_weak_ptr | 1 | QA | https://answers.ros.org/question/330243/wrong-constructor-in-ros2 |
| | 2 | QA | https://answers.ros.org/question/330261/what-bad_weak_ptr |
| | 3 | QA | https://answers.ros.org/answers/332510/revisions |
| | 4 | QA | https://answers.ros.org/answers/304149/revisions/ |
| | 5 | 포럼 | https://discourse.openrobotics.org/t/correct-way-in-ros-2-to-handle-pub-sub-from-a-plugin/18446 |
| 3 launch 출력 | 1 | QA | https://answers.ros.org/question/398388/capture-stdin-using-ros2-launch |
| | 2 | QA | https://answers.ros.org/question/332829/no-stdout-logging-output-in-ros2-using-launch/ |
| | 3 | QA | https://answers.ros.org/answers/333141/revisions/ |
| | 4 | QA | https://answers.ros.org/question/361520/ |
| | 5 | QA | https://answers.ros.org/question/370280/stdoutstderr-not-printed-to-console/ |
| 4 AMENT_PREFIX_PATH | 1 | QA | https://answers.ros.org/question/318205/how-to-properly-set-ament_prefix_path |
| | 2 | 회사(Doosan 매뉴얼) | https://doosanrobotics.github.io/doosan-robotics-ros-manual/jazzy/_sources/faq/ament_prefix_path.rst.txt |
| | 3 | QA | https://answers.ros.org/question/325982/ |
| | 4 | QA | https://answers.ros.org/question/356508/ |
| | 5 | QA | https://answers.ros.org/question/395123/ |
| 5 custom msg hpp | 1 | QA | https://answers.ros.org/question/415191/ros2-cannot-find-custom-message-c/ |
| | 2 | QA (같은 글 다른 URL) | https://answers.ros.org/question/415191/ |
| | 3 | QA | https://answers.ros.org/question/370285/ |
| | 4 | QA | https://answers.ros.org/question/392431/ |
| | 5 | 포럼 | https://discourse.openrobotics.org/t/ros2-how-to-use-custom-message-in-project-where-its-declared/2071 |
| 6 pluginlib | 1 | QA | https://answers.ros.org/question/410173/how-to-debug-plugins |
| | 2 | 공식(index.ros.org) | https://index.ros.org/p/pluginlib/ |
| | 3 | QA | https://answers.ros.org/question/380351/ |
| | 4 | 공식(index.ros.org) | https://index.ros.org/p/ros2plugin/ |
| | 5 | 공식(index.ros.org) | https://index.ros.org/r/pluginlib/ |
| 7 executor | 1 | QA | https://answers.ros.org/answers/402393/revisions |
| | 2 | QA | https://answers.ros.org/question/376698 |
| | 3 | QA | https://answers.ros.org/answers/303847/revisions/ |
| | 4 | QA | https://answers.ros.org/question/303837/ |
| | 5 | QA | https://answers.ros.org/question/344083/ |
| 8 robot_description | 1 | QA | https://answers.ros.org/question/417369/ |
| | 2 | 이슈(GitLab) | https://gitlab.eclipse.org/eclipse/papyrus/org.eclipse.papyrus-robotics/-/issues/22 |
| | 3 | QA | https://answers.ros.org/question/336906/ |
| | 4 | 포럼(The Construct) | https://get-help.theconstruct.ai/t/trying-to-generate-ur5e-in-rviz/34746 |
| | 5 | QA | https://answers.ros.org/question/409706/ |

**유형 집계 (상위 5개 × 8쿼리 = 40칸)**

| 유형 | 칸 수 |
|---|---|
| QA (ROS Answers / Robotics SE) | 28 |
| 공식 문서 (MathWorks 3, docs.ros.org 1, index.ros.org 3) | 7 |
| 포럼 (Discourse 2, The Construct 포럼 1) | 3 |
| 회사 매뉴얼 | 1 |
| 이슈 트래커 | 1 |
| 개인·회사 블로그, dev.to, Medium | 0 |

6위 아래에서 보인 기사형 글: jstar0525.tistory.com(쿼리4 9위), techoverflow.net(쿼리4 14위), theconstruct.ai 블로그(쿼리5 12위), cnblogs.com(쿼리7 10위), docs.picknik.ai(쿼리8 10위), robobe.github.io(쿼리3 14위), ros2-tutorial.readthedocs.io(쿼리1 17위). dev.to와 Medium은 8개 쿼리 전체 결과 어디에도 없었다.

참고: answers.ros.org 주소는 지금 robotics.stackexchange.com으로 301 이동하거나(예: 417369 → 103409), "ROS Answers archive" 페이지(200)를 보여 준다. 검색 엔진은 아직 옛 주소를 상위에 둔다.

---

## 3. 기사형 상위 글 분석 표

측정 방법: docs.ros.org 렌더링 페이지는 Anubis 봇 차단으로 WebFetch가 막혔다. 그래서 같은 내용의 공식 원본(GitHub rst, `_sources` md)으로 셌다. 그 경우 날짜·작성자 표시는 확인하지 못했다.

| # | 페이지 (쿼리, 순위) | 단어(코드 제외) | 해결책 위치 | 첫 문장 유형 | 헤딩 | 코드 블록 / 실제 출력 | 이미지 | 문장 느낌 | 인칭 | 환경·버전 | 마무리 | FAQ | 날짜·작성자 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | docs.ros.org Understanding actions, Humble (쿼리1, 결과 8위) | 1,146 | 오류 문자열은 82% 지점에 정상 출력 예시로만 나옴. 멈출 때 대처 설명 없음 | 목표·난이도·시간 라벨("Goal: Introspect actions in ROS 2.") | 일반 튜토리얼 번호형("1 Setup" … "7 ros2 action send_goal") | 17 / 있음(turtlesim 출력) | GIF 1장(액션 동작 애니메이션), 앞부분 | 평균 19.1단어 | you 23, we 1, I 0 | URL 배포판(/humble/) | Summary → Next steps → Related content | 없음 | 확인하지 못했다(원본 rst로 측정) |
| A2 | docs.ros.org synchros2 Actions, Jazzy (쿼리1, 4위) | 2,270 | `wait_for_server(timeout_sec=5.0)`가 17% 지점. 타임아웃을 안 주면 "hanging in confusing ways"라고 설명 | Prerequisites 링크 | 기능 라벨 + 증상형 1개("The message type for feedback callbacks is weird") | 41 / 있음 | 0 | 평균 22.9단어 | we 103, you 11, I 0 | URL 배포판 | "Now try the TF tutorial." 한 줄 | 없음 | 확인하지 못했다 |
| A3 | ros2-tutorial.readthedocs.io Action Clients (쿼리1, 17위) | 830 | `wait_for_server`가 46% 지점 | 경고 상자("This topic is under construction …") → 정의 | 일반 라벨(Diagram, Files, Build and source …) | 13 / "output should be something similar to" 형태 | mermaid 다이어그램 1장(본문 앞부분) | 평균 16.3단어 | we 17, you 3 | "Added in version Jazzy" | 예상 출력 설명 후 끝, 결론 없음 | 없음 | 작성자 Murilo M. Marinho, © 2023-2026 |
| A4 | Doosan ROS 2 매뉴얼 AMENT_PREFIX_PATH (쿼리4, 2위) | 약 180 | 약 55~60%(문장 약 12/16), `export AMENT_PREFIX_PATH=$(…)` | 문서 범위 소개("This document outlines a common environment-related issue …") | 일반형 "1. Error Case / 2. Root Cause Analysis / 3. Solution" | 3 / 없음(예시 오류 텍스트, 실행 기록 아님) | 0 | 짧고 설명적 | you, 비인칭 | 배포판 명시 없음(`$ROS_DISTRO` 변수만) | Tip 한 줄 | 없음 | 둘 다 없음 |
| A5 | jstar0525.tistory.com prefix_path WARNING (쿼리4, 9위, 한국어) | 약 150~200 | 약 60~65%, `export AMENT_PREFIX_PATH=''` | 환경 한 줄 먼저("Test Env. : ROS2 Dashing, Ubuntu 18.04, Jetson AGX Xavier …") → 증상 | 본문 헤딩 없음 | 3 / 있음(실제 colcon 출력) | 0 | 짧은 과거형 메모 | 비인칭 | 있음(첫 줄) | 참고 링크(Ref.) | 없음 | 2022-02-03, jstar0525 |
| A6 | techoverflow.net package not found (쿼리4, 14위) | 약 230 | 약 40%(문장 9/22) | 독자 상황("You want to load a package from a local directory …") | 일반형 Problem / Solution / Workaround | 8 / 있음(오류 출력, `$ ls`) | 본문 0 | 짧음 | you, I 1회 | 없음 | 한계·예고("In the future, I might add …") | 없음 | 2025-01-24 및 2026-11-03(라벨 없음), Uli Köhler |
| A7 | theconstruct.ai [ROS Q&A] 163 (쿼리5, 12위) | 약 380 | 약 75~80%(Step 3) | 학습 약속("Learn how to solve a common error …") | 단계형 Step 1~3 + Extra 영상 | 약 13 / 있음("fatal error: custom_msg/my_msg.h: No such file or directory") | 대표 이미지 1 + 배너, 영상 언급 | 보통 | I/we/you 혼용 | 배포판 명시 없음(catkin, ROS 1로 보임) | 피드백 요청 CTA | 없음 | 2018-06-11, Alberto Ezquerro |
| A8 | cnblogs 重复spin问题 (쿼리7, 10위, 중국어) | 약 700자 | 약 55%("解决方法" 헤딩) | 증상("在执行回调函数时，报错" + 오류) | 원인 / 예시 / 해결 | 3 / 오류는 인라인 한 줄 | 0 | 짧음 | 비인칭 | 없음 | 참고 링크 2개 | 없음 | 2024-01-19, Dyp- |
| A9 | docs.ros.org Pluginlib, Jazzy (쿼리6 결과의 공식 튜토리얼) | 1,032 | 오류 문자열 "According to the loaded plugin descriptions"가 본문에 없음 | 목표 라벨 | 튜토리얼 번호형 | 19 / 실행 출력 일부 | 0 | 평균 18.1단어 | we 11, you 6 | URL 배포판 | Summary | 없음 | 확인하지 못했다 |
| A10 | docs.picknik.ai Xacro Troubleshooting (쿼리8, 10위) | 약 700~800 | 우리 오류 문자열은 없음(다른 robot_description 오류를 다룸) | 상황 설명("During development of a new configuration package, the robot_description can fail …") | 증상형 H3("URDF file is generated but invalid" 등) | 10 / 있음(`[ERROR] … Could not find parameter robot_description`) | 본문 0 | 보통 | you, I 1회 | "Version: 10"(제품) | 지시 문단 + 명령 | 없음 | 둘 다 없음 |

가져오지 못한 페이지:
- https://robobe.github.io/new_blog/ROS/ros_eco/launch/launch_actions : 404. 확인하지 못했다.
- https://gist.github.com/purple-mesh/18fed7018b882b4a66e0cc48e87f1268 : "Not Found". 확인하지 못했다.
- https://egit.irs.uni-stuttgart.de/…/Header_Error.md : Anubis 차단. 확인하지 못했다.
- docs.ros.org 렌더링 페이지 3개: Anubis 차단(원본 소스로 대신 측정).

### 기사형 글 공통점 (10개 기준)

- 해결책이 첫 2문장 안에 있는 글: 0/10. 오류를 직접 다룬 5편(A4~A8)은 약 40~80% 지점에 해결책이 있다.
- FAQ: 0/10.
- 본문 이미지: 0장인 글 7/10. 나머지는 GIF 1, 다이어그램 1, 대표 이미지 1. 터미널 스크린샷은 0/10.
- 실제 터미널 출력이 코드 블록으로 있는 글: 8/10(A4는 예시 텍스트, A8은 인라인 한 줄).
- 본문에 환경·버전을 적은 글: A3, A5, A10 = 3/10(A1, A2, A9는 URL 배포판으로만).
- 날짜 표시 4/10(A5~A8), 작성자 표시 5/10(A3, A5~A8). 공식 문서는 둘 다 확인하지 못했다.
- 헤딩: 일반형(Problem/Cause/Solution, Step N) 4편, 튜토리얼 번호형 3편, 증상형 2편.
- 인칭: you와 명령형이 기본. 튜토리얼은 we. I는 드물다(A6, A7, A10에서 1~몇 회).
- 오류 문자열 쿼리 결과에 나왔지만 본문에 그 문자열이 없는 글: A1(정상 출력으로만), A9, A10. 공식 문서는 주제 관련성만으로 나온다.

### Q&A 상위 답변 (Google이 정확한 오류 문자열에 보여 주는 형태)

Robotics SE API(이동된 질문)와 아카이브 페이지 HTML로 셌다. 아카이브 페이지는 코드가 `<pre>`로 남지 않아 코드 수가 0으로 나올 수 있다(한계).

| 질문 (쿼리) | 조회수 | 답변 | 채택/최고 답변 단어 | 코드 | 첫 문장 |
|---|---|---|---|---|---|
| SE 103409 robot_description as yaml (쿼리8) | 8,176 | 2 | 채택 161 (점수 0) | 2 | "Try this:" → ParameterValue 감싸기 |
| SE 93247 No stdout logging (쿼리3) | 2,987 | 3 | 채택 226 (점수 1) | 1 | 원인 진단("connected with the known issue of subprocesses from launch having their stdout streams buffered") → 2문장째 emulate_tty |
| SE 101692 service keeps waiting (쿼리1) | 1,040 | 1 | 채택 29 | 0 | "I updated and restarted my computer and it worked..." |
| SE 92889 what(): bad_weak_ptr (쿼리2) | 382 | 1 | 채택 155 | 1 | "The problem is this line" → 생성자 안 shared_from_this |
| SE 89051 Node has already been added (쿼리7) | 302 | 1 | 채택 140 | 0 | 인사 뒤 바로 진단("should only occur if you add your node to an rclcpp::Executor …") |
| 370285 custom message (쿼리5) | 아카이브 | 1 | 27 | 0(아카이브) | 고친 include 줄 + "The files generated from message generation are snake case." |
| 415191 cannot find custom message (쿼리5) | 아카이브 | 1 | 57 | 0(아카이브) | 질문자 자답, 2문장째 snake_case 파일 이름 |
| 318205 AMENT_PREFIX_PATH (쿼리4) | 아카이브 | 1 | 30 | 0(아카이브) | 한 문장 해결(구분자 `:` 사용, Dirk Thomas) |
| 380351 pluginlib (쿼리6) | 아카이브 | 1 | 39 | 0(아카이브) | 예제 저장소 링크, 직접 해결 없음 |
| 410173 How to debug Plugins (쿼리6) | 아카이브 | 1 | 58 | 0(아카이브) | 관련 Q&A·PR 링크, 직접 해결 없음 |
| 376698 executor as class member (쿼리7) | 아카이브 | 1 | 235 | 0(아카이브) | 설명형("I'm still getting a grip on executors …") |

- 해결책이 있는 답변 7개(103409, 93247, 92889, 89051, 370285, 415191, 318205)는 모두 첫 1~2문장에 원인이나 고칠 줄을 준다.
- 답변 길이는 27~235단어, 중앙값 약 58단어다.
- 답변 하나는 원인 하나만 다룬다. 103409에는 서로 다른 원인의 답이 따로 달려 있다("delete code comments" 61단어, ParameterValue 161단어).
- 버전은 질문 쪽에만 있다(예: 370285 "Ros2 Foxy on ubuntu 20.0.4"). 답변에는 거의 없다.
- 해결 답변이 없거나 링크만 있는 질문도 상위에 있다(410173, 380351, 101692 "재부팅하니 됐다"). 순위가 답의 질과 꼭 맞지는 않는다(인과는 확인하지 못했다).

---

## 4. en-style-v1.md 대비 차이

비교 기준 우리 글: /Users/sungpyo/blog/editorial/en/2026-11-29-ros2-action-waiting-for-server/article.html (미공개, 로컬). 코드 제외 약 2,955단어, 코드 블록 2, 이미지 0, H2 12개 + FAQ H3 5개. 첫 부분은 오류 출력 코드 → rclpy 증상 한 문장 → "Short answer:" 문단 → 해결 명령 코드. style_score EN = 71/100(플래그: fixed_heading:FAQ, opener, faq_block:5, 평균 문장 13.8단어).

### 유지 (keep)

- **가이드 1번: 첫 문단에 진단 + 해결 줄.** 근거: 해결책이 있는 Q&A 답변 7/7이 첫 1~2문장에 답을 준다. 기사형 글은 0/10이라 여기서 우리가 기사형 경쟁 글보다 앞선다.
- **가이드 2번: 오류 문자열을 실제 출력 그대로 코드 블록에.** 근거: 기사형 8/10이 실제 출력을 코드로 보여 준다. 터미널 스크린샷은 0/10.
- **가이드 4번: FAQ 0~4개, 필요할 때만.** 근거: 기사형 0/10, Q&A 0/11에 FAQ가 없다.
- **가이드 7번: 실제 실행한 것만 이미지로.** 근거: 기사형 7/10이 본문 이미지 0장. 있는 것도 동작 GIF와 다이어그램뿐이다.
- **환경·버전 명시(가이드 1번 둘째 문장).** 근거: 상위 기사형 중 본문에 적은 글은 3/10뿐이다. Q&A 답변에는 거의 없다. 우리 차별점이므로 유지한다.

### 바꿀 것 (change)

- **action 글이 가이드 1·4번을 아직 어긴다.** "Short answer:" 라벨(opener 플래그)과 FAQ 5개(faq_block:5, fixed_heading:FAQ)가 그대로다. 점수 71로 예약 기준 80에 못 미친다. 가이드 문제가 아니라 적용 문제다. 발행 전 라벨 삭제, FAQ를 4개 이하로 줄이고 "FAQ" 헤딩 이름을 바꿔야 한다.
- **첫 3문장 순서.** 지금은 오류 코드 → rclpy 증상 → "Short answer:"로, 진단이 세 번째 덩어리에 있다. Q&A 답변처럼 오류 코드 바로 다음 문장에 진단("prints this line every time … only means something when nothing follows it")을 둔다.

### 추가할 것 (add)

- **"답 블록" 길이 상한.** Q&A 답변 중앙값이 약 58단어다. 오류 코드 뒤 첫 문단(진단 + 해결 줄)을 60단어 안팎에서 끝내면, 독자는 Q&A와 같은 속도로 답을 얻고 나머지는 원인별 표로 간다. 현재 가이드에는 길이 기준이 없다.
- **원인 여러 개를 한 표로(우리 action 글의 "Find your cause" 방식) 명문화.** 근거: Q&A 답변은 하나에 원인 하나씩이다(103409에 원인이 다른 답 2개). 상위 기사형 10편 중 여러 원인을 비교한 글은 0편이다. action 글은 이미 하고 있지만 가이드 규칙에는 없다.
- **보이는 날짜·작성자.** 기사형에서 날짜 4/10, 작성자 5/10. 우리 사이트 템플릿 표시 여부는 이번에 확인하지 못했다(로컬 article.html에는 Docker 이미지 날짜 "2026-11-02"가 본문 측정 환경 문장에만 있고, 발행·갱신일 표시는 없다. 템플릿에서 붙는지 별도 확인 필요).

---

## 5. 제안 (최대 5개)

1. **action 글 발행 전 수정: "Short answer:" 라벨 삭제, FAQ 5개 → 4개 이하, "FAQ" 헤딩 이름 변경.** 가이드 변경 아님, 적용만. 코드 불필요(style_score가 이미 잡는다: 지금 71점).
2. **첫 문단 60단어 안팎 규칙 추가.** 오류 코드 블록 바로 뒤 문단에 진단 한 문장 + 해결 명령. — 가이드 + 코드(score_en에 "첫 `<pre>` 뒤 첫 문단 단어 수"와 "해결 코드 블록이 처음 몇 단어 안에 나오는지" 점검 추가).
3. **다원인 글이면 상단에 원인별 표(증상 → 확인 명령 → 해결) 1개.** 가이드만. Q&A가 하지 못하는 일을 하는 부분이라 우리 글의 존재 이유다.
4. **길이는 늘리지 않는다.** 상위 기사형은 180~380단어, 우리는 약 2,955단어다. 측정이 깊은 건 장점이지만, 원인 표에 없는 반복 설명(FAQ가 본문을 되풀이하는 부분 등)은 지운다. 가이드만(목표 단어 수는 정하지 않는다. 근거가 부족하다).
5. **날짜("Tested on … / Updated …")와 작성자 표시 확인.** 사이트 템플릿에 없으면 추가를 검토. — 코드(템플릿 쪽, score_en 아님). 순위 효과는 확인하지 못했다.

**위험**
- 정확한 오류 문자열 쿼리는 상위 5칸 중 평균 3.5칸이 ROS Answers다. 같은 문자열로 그 페이지들을 넘기는 것은 기대하기 어렵다. 우리 글이 노릴 곳은 "send_goal timeout", "rclpy action result never arrives"처럼 Q&A 답이 흩어진 변형 쿼리와 원인이 여럿인 쿼리다.
- 첫 문단을 너무 짧게 만들면 Q&A 답을 흉내 낸 틀로 보일 수 있다. 글마다 실제 진단 문장이 달라야 한다(en-style-analysis.md 3절의 반복 틀 문제와 같은 위험).
- 공식 문서(A1, A9)는 오류 문자열이 본문에 없어도 상위에 온다. 도메인 권위 효과로 보이며 우리가 따라 할 수 없다.

---

## 6. 한계

- WebSearch 순위는 Google 순위가 아니다. 미국 기준이며, 한 번씩만 검색했다. 같은 쿼리를 다시 돌리면 순서가 달라질 수 있다.
- 결과 수가 쿼리마다 16~20개뿐이라 "기사형 글이 몇 위인지"는 이 범위 안에서만 말할 수 있다.
- docs.ros.org는 Anubis 차단 때문에 원본 소스로 쟀다. 렌더링된 페이지의 날짜, 작성자, 이미지 배치는 확인하지 못했다.
- 기사형 10편 중 WebFetch 요약으로만 잰 글(A4~A8, A10)의 단어 수와 해결책 위치는 근사치다.
- answers.ros.org 아카이브 페이지는 코드 블록 구조가 남지 않아 Q&A 답변의 코드 수는 SE API로 받은 5건만 믿을 수 있다.
- 순위 원인(도메인, 제목 일치, 오래된 링크 등)은 이 조사로 판단할 수 없다. 클릭률과 실제 Google 노출은 Search Console로 따로 봐야 한다.

## 출처

- 검색 결과 URL: 2절 표 전체
- 측정 페이지: 3절 표의 페이지와 원본 https://raw.githubusercontent.com/ros2/ros2_documentation/humble/source/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Actions/Understanding-ROS2-Actions.rst , https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Beginner-Client-Libraries/Pluginlib.rst , https://docs.ros.org/en/jazzy/p/synchros2/_sources/tutorials/actions.md.txt , https://ros2-tutorial.readthedocs.io/en/latest/actions/action_clients.html , https://jstar0525.tistory.com/228 , https://techoverflow.net/2025/01/24/how-to-fix-ros2-package-not-found-package-not-found-searching/ , https://theconstruct.ai/?p=11462 , https://www.cnblogs.com/Dyp-/p/17975325 , https://docs.picknik.ai/troubleshooting/Xacro%20Development%20and%20Troubleshooting/
- Q&A: Stack Exchange API `questions/103409;92889;93247;89051;101692` (site=robotics), answers.ros.org 아카이브 370285, 415191, 318205, 380351, 410173, 376698

> **정정 (11/29 총괄)**: 위 #1959 71점은 로컬 옛 사본 기준이다. WP 실제 글은 11/28 고침 뒤 96/100(Short answer 0·FAQ 0) — 로컬 사본을 WP로 맞춤. 제안 ①은 이미 끝난 일.

---

## 재판 결과 (11/29, 유죄 12:0, 전문 ~/huntlab-ops/court-20261129-engoogle/VERDICT.md)
- 판결: "집에 불이 났는지 확인하기 전에 커튼부터 바꾸려 한 순서를 벌한다." → **영어 기준 v1은 바꾸지 않는다.** v1으로 예약 글 고치기는 그대로(이미 승인된 기준).
- 무죄 조건 ① GSC 탈락 사유 — 같은 날 기존 insp 기록으로 뽑음(11/22 vs 11/27, URL Inspection 읽기 전용):
  - 11/10~11/26 공개 영어 19편: **URL is unknown to Google 15**(그중 8편은 11/22 "Discovered"였다가 잊힘), Crawled - currently not indexed 3, Discovered 1, 색인 0.
  - 영어 전체 66편 변화: 색인→Crawled not indexed 21, Discovered→unknown 14, 색인 유지 18.
  - 사이트맵(hunt_en-sitemap.xml): 11/10 뒤 영어 21편 모두 들어 있음. 404·noindex·canonical 사유 0.
  - 해석: **새 글은 구글이 읽어 보지도 않았다(15/19)** → 사유가 "내용·품질"을 가리키지 않는다 → 판결 조건대로 형식 변경 진행하지 않음. 옛 글 21편이 읽힌 뒤 빠진 것은 품질/사이트 단위 평가 쪽이지만 형식 탓인지는 이 자료로 못 가린다. 구글봇 수집 하루 52회(11/22) → 10회(11/27)와 같은 방향(사이트 단위 수집 수요 감소).
- 조건 ② 안건 5는 첫 문단만(제목 제외)으로 고쳐 다시 낼 때 반영.
- 조건 ③ #1959 색인·유입(12/13 공개+14일 insp), 실제 구글에서 날짜 달리해 같은 질의 2회(ego 브라우저, 사용자 자리 비움 ≥60초일 때) — 둘 다 나온 뒤에만 재심. 이름은 "비구글 표본 기반 첫 문단 규칙".

## 실제 구글 1회차 (11/29 10:0x, ego 브라우저, 사용자 자리 비움 36분, hl=en&gl=us, 접속은 한국 IP)
- 11번째 요청에서 구글 '자동 요청' 차단(/sorry/) → 우회하지 않고 멈춤. 완전한 결과는 쿼리 1개뿐.
- 쿼리1 `ros2 "Waiting for an action server to become available"` 상위 9: docs.ros.org(튜토리얼) · GitHub create3_docs#432 · docs.ros.org · (스레드, 8 comments) · ros2-tutorial.readthedocs.io · get-help.theconstruct.ai · forum.hello-robot.com · GitHub create3_docs 토론 · discourse.ubuntu.com. **ROS Answers/Robotics SE 0, 우리 글 없음(오늘 공개).**
- 쿼리2 `"std::bad_weak_ptr" shared_from_this ROS 2 node constructor`: 결과 1개(네이버 블로그) — 한국 IP 영향으로 보임, 판단 근거로 안 씀.
- 해석: WebSearch 표본(Q&A 28/40)과 실제 구글 1쿼리 결과가 다르다 → 판결의 "비구글 표본" 지적이 맞았다. 2회차는 다른 날, 쿼리 사이 간격을 길게(차단 방지), 하루 4개 이하.
