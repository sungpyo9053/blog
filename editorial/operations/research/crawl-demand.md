# 구글이 우리 사이트에 더 자주 오게 하려면 — 크롤링 수요 조사 (2026-11-29, [조사])

질문(사용자): "구글이 우리 사이트에 자주 오게 하는 방법"
범위: A = 구글 공식 출처만, B = 우리 사이트 실측(읽기 전용, 아무것도 바꾸지 않음), C = 선택지 표와 순위.
이미 정리된 내용(google-indexing-official.md, meeting-1128-indexing.md, path-150.md)은 반복하지 않고 새로 찾은 것만 적었다.

---

## 한 줄 결론

구글은 우리 새 글을 **못 찾는 게 아니라, 찾고도 가져갈 만하다고 보지 않는다.** 사이트맵은 매일 받아 가고, 새 영어 글은 홈에서 2~3번 클릭이면 닿으며, 구글봇에 대한 서버 오류·차단은 0이다. 공식 설명(Gary Illyes)대로라면 구글은 **이미 읽은 글의 품질로 새 글을 가져갈지 예측**하고, "수집이 서서히 줄면 저품질 신호이거나 사이트 품질을 다시 생각했다는 뜻"이다. 그러니 기술 장치(사이트맵·핑·WebSub·IndexNow)로는 수요가 거의 늘지 않는다. 움직일 수 있는 지렛대는 ① 사이트 전체 품질 신호(공개 속도·약한 글) ② 실제 사람의 언급(인기도) 두 가지다.

---

## A. 공식 출처 (원문 인용 + 주소)

모든 인용은 2026-11-29 curl로 원문을 받아 확인했다.

### A-1. 크롤링 수요와 크롤링 용량

- 용량(capacity)은 서버 건강으로 정해진다: "Google's crawlers calculate a crawl capacity limit (also known as hostload)… Every site starts with the same default, conservative crawl capacity limit. If there is demand to crawl more and the site remains healthy, Google's systems will automatically adjust this limit over time." 느려지거나 "server errors (5xx HTTP status codes) or rate-limiting signals (such as HTTP 429), the limit goes down and Google crawls less."
  — https://developers.google.com/crawling/docs/crawl-budget
- 수요(demand)는 품질로 정해진다: "For Googlebot, demand varies based on a site's size, update frequency, page quality, and relevance, compared to other sites." / "for Google Search, this includes things like popularity, overall user value, content uniqueness, and serving capacity." — 같은 주소
- 수요가 없으면 용량이 남아도 안 온다: "Even if the crawl rate limit isn't reached, if there's no demand from indexing, there will be low activity from Googlebot." — https://developers.google.com/search/blog/2017/01/what-crawl-budget-means-for-googlebot (Gary Illyes)
- 같은 글: "having many low-value-add URLs can negatively affect a site's crawling and indexing" (목록에 "Low quality and spam content" 포함). / "If new pages tend to be crawled the same day they're published, crawl budget is not something webmasters need to focus on." — 같은 주소

**우리에게 뜻하는 것**: 우리는 "용량"이 아니라 "수요" 문제다(B-2: 서버 오류 0). 수요를 정하는 공식 요인 중 우리가 바꿀 수 있는 것은 품질·고유성·인기도다.

### A-2. 품질이 새 글 크롤링을 줄이는가 — 예 (구글 공식 팟캐스트)

- Gary Illyes, Search Off the Record 64회(2023-09, 구글 검색팀 공식 팟캐스트): 품질이 쓰이는 곳은 "everything, quite literally. From Sitemaps to ranking… For scheduling, yep. Indexing, yep." 새 사이트가 새 글을 내면 "we are going to look back at how was the quality of the homepage… and make a prediction about whether we want to crawl that new page that we just discovered or not." 크롤 스케줄러는 "build an ordered list of URLs… based on the quality that we saw on previous pages that we crawled." / "the quality is the most important thing that we are trying to predict."
  — 녹취록 PDF https://goo.gle/sotr064-transcript (에피소드 https://search-off-the-record.libsyn.com/the-effect-of-quality-on-search)
- Gary Illyes, 같은 팟캐스트 79회(2024-08-08): "if we are not crawling much or we are gradually slowing down with crawling, that might be a sign of low-quality content or that we rethought the quality of the site." / "The content on the site has to be of high quality and useful… And then the Search demand for crawling would increase and then we would crawl more potentially."
  — 녹취록 PDF https://traffic.libsyn.com/secure/search-off-the-record/_SOTR079__Search_Off_the_Record_-_79th_episode_-_Video.docx.pdf (에피소드 https://search-off-the-record.libsyn.com/crawling-smarter-not-harder)
- 같은 79회: 수집이 많다고 좋은 것도 아니다 — 해킹으로 "a bunch of new URLs that Googlebot gets excited about"일 수도 있다.

**우리에게 뜻하는 것**: 우리 기록(52→10회/일, 새 영어 글 15/19 "unknown")은 79회의 "gradually slowing down… rethought the quality of the site"와 그대로 맞는다. 새 글을 가져갈지는 **이미 읽은 글의 품질 예측**으로 정해진다. 그래서 KO 대량 공개로 사이트 평가가 떨어지면 EN 새 글도 같이 밀릴 수 있다(같은 호스트 huntlab.app의 예산·평가를 같이 쓴다는 점은 아래 A-8).

### A-3. "Discovered - currently not indexed"와 "URL is unknown to Google"

- Discovered: "The page was found by Google, but not crawled yet. Typically, Google wanted to crawl the URL but this was expected to overload the site; therefore Google rescheduled the crawl." — https://support.google.com/webmasters/answer/7440203
- Unknown: "URL is unknown to Google: This means that Google hasn't seen this URL before. To fix, run a live inspection and examine the page availability. Fix any issues that you can, then submit the page for indexing." / "If the label is URL is unknown to Google… you should request that the page be indexed. Indexing typically takes a few days." — https://support.google.com/webmasters/answer/9012289
- **11/22에 "Discovered"였던 8편이 11/27에 "unknown"으로 바뀐 이유를 공식 문서는 설명하지 않는다 → 확인하지 못했다.** 공식 정의만 놓고 보면 "발견 후 크롤 대기열에서 빠졌다"는 해석이 가능하지만 추측이다.
- 크롤링 예산 가이드는 "Sites with a large portion of their total URLs classified by Search Console as Discovered - currently not indexed"를 이 가이드를 읽어야 할 사이트로 꼽는다. — https://developers.google.com/crawling/docs/crawl-budget

### A-4. 사이트맵과 lastmod

- "Google uses the <lastmod> value if it's consistently and verifiably (for example by comparing to the last modification of the page) accurate. The <lastmod> value should reflect the date and time of the last significant update… an update to the main content, the structured data, or links on the page is generally considered significant, however an update to the copyright date is not." / "Google ignores <priority> and <changefreq> values." — https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- 사이트맵이 필요 없는 경우: "Your site is 'small'. By small, we mean about 500 pages or fewer… Your site is comprehensively linked internally." 필요한 경우: "Your site is new and has few external links to it." — https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview
- 사이트맵 ping은 폐지(2023), lastmod는 "a signal for scheduling crawls to URLs that we previously discovered." — https://developers.google.com/search/blog/2023/06/sitemaps-lastmod-ping

### A-5. 내부 링크

- "Every page you care about should have a link from at least one other page on your site… There's no magical ideal number of links." — https://developers.google.com/search/docs/crawling-indexing/links-crawlable
- 발견 경로 예: "a hub page, such as a category page, links to a new blog post." — https://developers.google.com/search/docs/fundamentals/how-search-works

### A-6. 외부 링크·언급

- "URLs that are more popular on the Internet tend to be crawled more often" — https://developers.google.com/crawling/docs/crawl-budget
- 시작 가이드: 다른 사이트 링크는 "happens naturally over time, and you can also encourage people to discover your content by promoting your site", 방법으로 "Community engagement… Word of mouth" — https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- nofollow/ugc 링크(GitHub·포럼 링크는 보통 이렇게 붙는다)도 "For crawling and indexing purposes, nofollow will become a hint as of March 1, 2020." — https://developers.google.com/search/blog/2019/09/evolving-nofollow-new-ways-to-identify → 발견에 쓰일 수는 있으나 보장은 아니다.
- **스팸 경계선**: 링크 스팸 예시에 "Forum comments with optimized links in the post or signature" — https://developers.google.com/search/docs/essentials/spam-policies → 답글은 질문에 직접 답하는 내용이어야 하고, 링크는 근거로 하나만.
- 외부 언급이 "크롤링 수요"를 몇 % 올리는지 같은 수치는 공식 출처에 없다 → 확인하지 못했다.

### A-7. 서버 속도·오류·CDN(Cloudflare) 차단

- "5xx and 429 server errors prompt Google's crawlers to temporarily slow down with crawling." / "The 4xx status codes, except 429, have no effect on crawl rate." — https://developers.google.com/crawling/docs/troubleshooting/http-status-codes
- CDN 봇 차단(2026-11-11, Cherry·Gary): CAPTCHA 같은 챌린지를 걸면 "Google's crawlers fail the test… our crawlers will back off, and your pages… will begin to drop out of Search." 대책: "allow verified bots in your CDN and firewall settings." 빠른 응답은 수집을 늘린다: "Fast and stable responses speed up crawling… Provided there is crawl demand, the crawl capacity limit gradually goes up." — https://developers.google.com/search/blog/2026/11/crawling-cdn
- 2024 CDN 글: 확인 방법은 "use the URL Inspection tool… if it shows an empty page, an error, or a page with a bot challenge, you might want to talk to your CDN" — https://developers.google.com/search/blog/2024/12/crawling-december-cdns
- 진짜 구글봇 확인은 역DNS(googlebot.com) 또는 공개 IP 목록 — https://developers.google.com/crawling/docs/crawlers-fetchers/verify-google-requests
- 크롤링 통계 보고서(GSC)에 "Host status"(지난 90일 가용성 문제)가 있다 — https://support.google.com/webmasters/answer/9679690

### A-8. 공개량(많이 내면 더 오나?)

- 공식 문서는 "많이 내면 수집이 는다"고 말하지 않는다. 오히려 "low-value-add URLs"가 크롤링·색인을 해친다(2017 글). 자가 점검 질문 "Are you producing lots of content on many different topics in hopes that some of it might perform well?"(기존 문서 4절).
- 크롤링 예산은 호스트 단위: "https://www.example.com/ and https://code.example.com/ are treated as separate sites and have separate crawl budgets." — https://developers.google.com/crawling/docs/crawl-budget → KO와 EN은 같은 huntlab.app이라 예산을 같이 쓴다. 하위 디렉터리(/en/)별로 수요가 따로 계산되는지는 공식 문서에 없다 → 확인하지 못했다.

### A-9. 색인 요청(Request indexing) 한도

- "there's a quota for submitting individual URLs and requesting a recrawl multiple times for the same URL won't get it crawled any faster." / "Requesting a crawl does not guarantee that inclusion in search results will happen instantly or even at all. Our systems prioritize the fast inclusion of high quality, useful content." — https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl
- 하루 정확한 한도 수치 → 확인하지 못했다(문서에는 "quota"만).

### A-10. RSS/Atom·WebSub(PubSubHubbub)

- 현재 문서: "If you use Atom or RSS, you can use WebSub to broadcast your changes to search engines, including Google." 피드를 사이트맵으로 제출 가능하나 "this feed only provides information on recent URLs." — https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- 2014 블로그(오래된 글): "Generating both XML sitemaps and Atom/RSS feeds is a great way to optimize crawling", "The best way to achieve this is by using WebSub." — https://developers.google.com/search/blog/2014/10/best-practices-for-xml-sitemaps-rssatom (같은 글이 권한 "sitemaps pings"는 2023년에 폐지됨)
- WebSub가 **발견 속도**를 얼마나 바꾸는지, 수요(가져갈지 말지)에 영향이 있는지는 공식 출처에 없다 → 확인하지 못했다. 공식 문맥상 "바뀐 것을 알리는" 장치일 뿐이다.

### A-11. IndexNow

- 구글 공식 문서·블로그에 IndexNow 지원 문장이 없다(검색해도 없음) → 구글 쪽 공식 확인은 하지 못했다.
- IndexNow 공식 참여 검색엔진 목록(https://www.indexnow.org/searchengines.json, 11/29 확인): bing, yandex, seznam, **naver**, yep, internetarchive, amazonbot. **google은 목록에 없다.** → 구글에는 효과가 없다고 보는 것이 맞다. 다만 **네이버는 참여**하므로 KO 네이버 쪽에는 의미가 있을 수 있다(별도 검토 대상).

---

## B. 우리 사이트 실측 (11/29, 읽기 전용)

### B-0. 측정의 한계 (먼저 읽기)

1. **서버 로그는 15일치만 있다**(Apache, 11/14~11/28 UTC). 요청한 21일은 불가능 — 로그가 14개 회전 후 지워진다.
2. **Cloudflare 캐시 때문에 서버 로그는 구글봇 방문을 덜 센다.** 영어 글·사이트맵·robots.txt는 Cloudflare가 캐시해서(`cf-cache-status: HIT`) 구글봇이 캐시본을 받으면 서버에 기록이 안 남는다. 홈·/en/ 목록은 `DYNAMIC`(매번 서버). 그래서 아래 숫자는 **"최소값"**이다. 정확한 값은 GSC 크롤링 통계 보고서에만 있다 — 11/29 브라우저로 열어 보려 했으나 구글 계정 로그인이 풀려 있어 열지 못했다(사용자 로그인 필요).
3. 로그에 진짜 IP가 없다(전부 Cloudflare IP, CF-Connecting-IP 기록 안 함). 응답 시간도 기록하지 않는다(로그 형식에 %D 없음). 그래서 "구글봇 UA를 흉내 낸 스캐너"는 경로로 걸러냈다(아래).
4. 이전 기록의 "52→10회/일"은 **Googlebot + Googlebot-Image 합계**였다(재계산 일치: 11/22 48+4=52, 11/27 7+3=10). 정정이 아니라 내용 확인이다.

### B-1. 구글봇 방문 수 (서버 기준, 진짜로 보이는 Googlebot/2.1만)

걸러낸 것: 93.152.209.6(구글 IP 아님, `/.env`·`/adminer.php` 등 76건 탐색) 과 `.env/.php/config` 같은 비밀 파일 탐색 요청. 남은 437건 기준.

| 날짜(UTC) | 합계 | EN 글 | EN 목록 | KO·기타 글 | KO 분류 | 홈 | 사이트맵 | robots | 자원(css/js) |
|---|---|---|---|---|---|---|---|---|---|
| 11/14 | 67 | 4 | 0 | 39 | 5 | 0 | 3 | 2 | 14 |
| 11/15 | 51 | 6 | 0 | 24 | 7 | 7 | 4 | 0 | 3 |
| 11/16 | 60 | 8 | 0 | 32 | 3 | 0 | 2 | 2 | 13 |
| 11/17 | 41 | 0 | 1 | 24 | 5 | 1 | 3 | 0 | 7 |
| 11/18 | 17 | 1 | 0 | 8 | 2 | 0 | 4 | 2 | 0 |
| 11/19 | 34 | 1 | 0 | 9 | 2 | 3 | 3 | 5 | 11 |
| 11/20 | 28 | 4 | 0 | 11 | 5 | 2 | 2 | 1 | 3 |
| 11/21 | 34 | 0 | 0 | 20 | 4 | 0 | 3 | 0 | 7 |
| 11/22 | 44 | 2 | 0 | 26 | 5 | 2 | 2 | 1 | 6 |
| 11/23 | 11 | 0 | 0 | 4 | 0 | 0 | 3 | 2 | 2 |
| 11/24 | 16 | 1 | 0 | 3 | 0 | 7 | 3 | 0 | 2 |
| 11/25 | 8 | 2 | 1 | 1 | 0 | 0 | 2 | 2 | 0 |
| 11/26 | 6 | 0 | 0 | 1 | 0 | 0 | 3 | 1 | 1 |
| 11/27 | 7 | 0 | 0 | 1 | 0 | 1 | 2 | 0 | 3 |
| 11/28 | 13 | 1 | 2 | 2 | 0 | 1 | 3 | 1 | 3 |

- 15일 합계: KO·기타 247, 자원 75, 사이트맵 42, EN 34, noindex 브리핑(/briefing/) 20, robots 19.
- **글 본문 수집(KO+EN)은 11/22 28건 → 11/23 이후 하루 1~5건.** 사이트맵·robots는 하루 2~4건으로 일정하다 = 구글은 계속 "확인"은 하는데 글을 가져가지 않는다.
- 같은 기간 Google-InspectionTool(우리가 GSC에서 URL 검사·실시간 테스트 한 것) 1,786건, Googlebot-Image 247건, GoogleOther 56건. 검사 도구는 크롤링 수요가 아니다.
- 서버가 본 EN 글 주소는 15일간 22개뿐이고, **11/10 이후 공개된 새 EN 글은 서버 로그에 구글봇 방문이 한 번도 없다**(캐시 한계 B-0-2 감안해도, 새 글의 첫 요청은 보통 캐시에 없어서 서버까지 온다 — 다만 우리 쪽 점검 요청이 먼저 캐시를 채웠을 가능성은 있다).

### B-2. 응답 코드 — 구글봇 차단 흔적 없음

- 진짜 구글봇: 200 397 / 301 17 / 404 13 / 410 10. **403·429·5xx 0건.**
- 404는 지운 분류·태그(/category/society/, /tag/…), 410은 지운 글. 크롤링 속도에 영향 없음(4xx는 429 빼고 "no effect on crawl rate").
- 403 7건은 전부 `/.htaccess`·`/.env.*` 같은 비밀 파일 탐색 = 구글봇 흉내 스캐너로 보인다(구글이 이런 주소를 요청할 이유 없음).
- 서버 전체(모든 방문자) 15일 응답에 5xx 없음(200 101,320 / 404 9,108 / 403 5,321 …).
- 일반 curl 요청(정상 브라우저 UA 아님, 기본 curl)에 챌린지 헤더(`cf-mitigated`) 없음, 모두 200. **구글봇 UA를 흉내 내서 시험하지 않았다(금지).** Cloudflare 단에서 막힌 요청은 서버 로그에 안 남으므로, 최종 확인은 GSC 크롤링 통계 "Host status"와 URL 검사 실시간 테스트 화면(A-7)으로 해야 한다.
- 작은 이상: 66.249.x(진짜 구글 IP) 4건이 Cloudflare를 거치지 않고 서버 IP로 직접 robots.txt를 요청해 301을 받았다. 영향은 작다.

### B-3. 사이트맵

- `sitemap.xml`·`hunt_en-sitemap.xml`: 15일 동안 **매일 1회**(서버 기준) 구글이 가져갔다. post-sitemap 8회, sitemap.rss 1회(11/23).
- EN 사이트맵 68개 주소의 lastmod가 DB의 post_modified_gmt와 **68/68 일치**. 정확하다.
- 36편이 11/20 같은 시각 lastmod — 11/20 계획 기록상 본문 내부 링크 추가였다. 구글 기준 "links on the page"는 의미 있는 변경이라 문제없다.
- RSS(/feed/, /en/feed/)는 최근 10편만, 글 주소에 `?utm_source=rss…`가 붙어 있다(정식 주소 아님). WebSub 허브 표시 없음. sitemap.rss(50편)는 정식 주소.
- 결론: **사이트맵은 고칠 게 없다.** 구글은 새 주소를 이미 알고 있다.

### B-4. 내부 링크와 클릭 깊이

- 홈 → /en/(1클릭) → 최신 10편(2클릭). 나머지 영어 글은 목록 2~7쪽을 거쳐 3클릭(47편), 4클릭(11편). 68편 모두 4클릭 이내.
- 11/10 이후 새 EN 글 20편: 2클릭 8편, 3클릭 12편.
- 다른 공개 글이 링크하는 수(홈·목록 제외, 글 화면 템플릿 링크 포함): 새 EN 글 22편 기준 최소 1(서비스 대기·rviz2 Docker), 최대 33(flake8). 템플릿(최신 글 목록 등)이 새 글을 여러 글에 걸어 준다.
- **본문 속 문맥 링크**(글쓴이가 직접 넣은 링크)만 세면: 11/21 이후 공개 EN 10편은 **0개**, 11/10~11/20 공개분은 1~5개.
- 결론: "링크가 없어서 못 찾는" 상태는 아니다. 다만 **구글이 자주 다시 읽는 글(색인 유지 18편)에서 새 글로 가는 문맥 링크는 사실상 없다.** 템플릿 링크가 걸린 글들도 대부분 구글이 요즘 다시 읽지 않는 글이다.

### B-5. 속도 (TTFB, 서울에서 curl, 3회)

| 주소 | 캐시 없이 | 캐시 상태 |
|---|---|---|
| 홈 / | 0.67~1.00초 | DYNAMIC(매번 서버) |
| /en/ | 0.55~0.90초 | DYNAMIC |
| /en/page/3/ | 0.15~2.28초 | HIT |
| KO 전월세 계산기 | 0.37~0.89초 | EXPIRED |
| 새 EN 글(서비스 대기) | 0.80~1.00초 | MISS |
| 캐시 HIT된 EN 글 | 0.17~0.19초 | HIT |

- 구글봇은 주로 미국에서 오므로 실제 값은 다를 수 있다(구글봇 응답 시간은 로그에 없음). 공식 문서에 "몇 초 이하" 같은 기준 수치는 없다 → 확인하지 못했다. 오류가 0이라 "용량" 쪽이 원인이라는 증거는 없다.

### B-6. 그 밖에 발견한 것

- 공개 글 종류 `hunt_briefing` 76편이 /briefing/ 주소로 공개돼 있고 `noindex, follow`다. 사이트맵에는 없지만 구글봇이 15일간 20번 가져갔다(KO·EN 글 주소 수집 281건 중). 낭비는 작지만 0은 아니다.
- AIOSEO에 IndexNow 설정 흔적 없음. 활성 플러그인에 WebSub 전용 플러그인 없음.
- Search Status(11/29 확인): 12월 코어 업데이트는 여전히 "Preannounced"(11/24)만 있고 배포 시작 갱신 없음.

---

## C. 선택지 표

"승인" = 서버·플러그인 변경이나 새 채널이면 사용자 승인 필요.

| # | 선택지 | 공식 근거 | 우리 실측 | 비용 | 위험(스팸 정책 등) | 승인 | 기대 효과 · 측정 방법/시점 |
|---|---|---|---|---|---|---|---|
| 1 | **사이트 품질 신호 지키기**: 공개 속도 유지(EN 하루 1, KO 12/02 규칙·1월 하루 1), 예약 EN 75편 중 실측이 약한 글은 미루기, 빈틈 없는 글은 공개 안 함 | A-1 수요=품질·고유성, A-2 Gary "previous pages" 품질로 새 글 예측, "slowing down = rethought the quality" | 수집 감소가 KO 대량 공개(3주 147편) 뒤에 나타남, 오류 0 | 낮음(이미 계획) | 없음 | 아니오(기존 결정 범위) | 가장 근본. 느림(공식: 수개월, 다음 코어 업데이트). 측정: 주 1회 서버 로그의 "글 본문 수집 수"(B-1 표 방식)와 insp 색인률, 12/16 점검 |
| 2 | **EN 외부 언급**: 우리 글이 직접 답이 되는 GitHub 이슈 답글(하루 1, AI 표시), ROS Discourse 답글(AI 표시) | A-6 인기도 "popular on the Internet… crawled more often", 홍보·커뮤니티 권장, nofollow도 크롤링 hint | 외부 링크 사실상 0(기존 기록) | 중간(하루 30~60분) | 링크만 남기는 답은 링크 스팸("Forum comments with optimized links"). 답 본문이 먼저, 링크는 근거로 1개 | 아니오(허용 채널·규칙 내) | 효과 크기 미확인. 측정: 답글 단 글의 서버 로그 구글봇 방문(답글 전후 7일), GA4 referral, insp 상태 — 12/16 |
| 3 | **색인 유지 EN 글 → 새 EN 글 문맥 링크**(하루 2편 이하, 내용상 맞을 때만) | A-5 내부 링크·허브, lastmod는 링크 변경도 "significant"(A-4) | 11/21 이후 새 EN 10편 본문 링크 0, 그러나 클릭 깊이 2~3·템플릿 링크 있음 | 낮음 | 색인 글 수정 = 업데이트 중 대량 수정 금지 규칙에 걸리지 않도록 하루 2편 상한, 12월 업데이트 배포 시작되면 멈춤 | 아니오(글 수정 범위) | 작음~중간: 발견은 이미 되므로 "재방문 잦은 글에서의 추천"만 더해짐. 측정: 링크 단 새 글의 구글봇 첫 방문일·insp 변화(2주) |
| 4 | GSC 크롤링 통계로 진짜 수치 확인(측정 선행) | A-7 Host status, 캐시 포함 집계 | 서버 로그는 Cloudflare 캐시로 과소 집계(B-0) | 사용자 로그인 5분 | 없음 | 사용자 로그인 필요 | 효과 0(측정용)이지만 나머지 판정의 바탕. 이번 주 1회 |
| 5 | 주 1회 색인 요청(소수) 유지 | A-9 quota, 반복해도 빨라지지 않음, "high quality" 우선 | 11/26 요청 8편 회복 0(기존) | 낮음 | 없음 | 아니오 | 작음. "unknown" 글은 공식 문서가 요청을 권하므로 새 EN 중 가장 좋은 글 위주로 |
| 6 | Cloudflare 검증된 봇 허용 설정 확인 | A-7 CDN 블로그 2026-11 | 구글봇 403/429/5xx 0, 챌린지 흔적 없음 | 낮음(대시보드 보기) | 없음 | 보기만은 아니오, 설정 변경은 예 | 지금 막힘 증거 없음 → 확인만. GSC Host status와 함께 |
| 7 | EN 허브 페이지(주제별 정리 1장) | A-5 "hub page… links to a new blog post" | /en/ 목록이 이미 허브 역할(DYNAMIC, 최신 10편) | 중간 | 얇은 목록 페이지면 저가치 URL 추가 | 새 페이지 = 운영 판단 | 작음(발견은 이미 됨) |
| 8 | 브리핑(/briefing/) 76편 비공개 또는 링크 제거 | A-1 "Perceived inventory… wastes crawling time" | 구글봇 15일 20회 | 낮음 | 낮음 | 예(설정 변경) | 작음 |
| 9 | RSS 주소의 utm 꼬리 제거 / WebSub 추가 | A-10 WebSub는 "broadcast your changes" | 피드에 utm 붙음, 허브 없음 | 낮음 | 없음 | 예(플러그인·설정) | 작음: 발견 장치일 뿐, 우리 문제(수요)와 다름. 효과는 확인하지 못했다 |
| 10 | IndexNow | A-11 구글은 참여 목록에 없음 | 미사용 | 낮음 | 없음 | 예(플러그인) | 구글엔 0. 네이버(KO)에는 별도 검토 가치 |
| 11 | 사이트맵 lastmod 수정 | A-4 | 68/68 정확 | — | — | — | 할 것 없음 |

하지 않는 것(지시대로 추천 안 함): Indexing API, UA 흉내, 링크 구매·링크 교환, 대량 공개, Stack Exchange·네이버 블로그·Reddit 게시, 업데이트 중 색인 글 대량 수정, 제목 변경.

### 순위 Top 3

1. **#1 사이트 품질 신호 지키기** — 공식 근거가 가장 직접적이다(Gary: 새 글을 가져갈지는 이미 읽은 글의 품질 예측, 수집 감소는 사이트 품질 재평가 신호). 비용이 거의 없고 이미 정한 방향과 같다. 대신 빠른 효과는 기대하면 안 된다.
2. **#2 EN 외부 언급** — 공식 문서가 꼽은 수요 요인 중 우리가 새로 더할 수 있는 유일한 것(인기도). 위험은 "링크용 답글"로 보일 때뿐이므로 답 본문이 먼저다. 12/16까지 답글 전후 구글봇 방문으로 효과를 본다.
3. **#3 색인 유지 EN 글에서 새 글로 문맥 링크(하루 2편 이하)** — 효과는 작게 본다(발견은 이미 됨). 그래도 구글이 아직 다시 읽는 몇 안 되는 글에서 새 글로 가는 길이 지금 0이라 비용 대비 시도할 만하다. 12월 업데이트 배포가 시작되면 멈춘다.
   - 이 셋보다 먼저 **#4 GSC 크롤링 통계 1회 확인**(사용자 로그인 필요)을 권한다. 서버 로그는 캐시 때문에 덜 세므로, "52→10"의 실제 크기와 Host status를 확인해야 위 판정이 단단해진다.

---

## 확인하지 못한 것

- "Discovered"였던 URL이 "URL is unknown"으로 바뀌는 공식 이유
- 색인 요청 하루 정확한 한도
- /en/ 같은 하위 폴더별로 크롤링 수요가 따로 계산되는지
- 외부 언급·WebSub가 크롤링을 얼마나 늘리는지(수치)
- 구글이 IndexNow를 안 쓴다는 구글 측 공식 문장(참여 목록에 없는 것만 확인)
- 구글봇 기준 TTFB 기준선(공식 수치 없음), 구글봇 실제 응답 시간(로그에 없음)
- GSC 크롤링 통계 실제 값(로그인 풀림)
- 서버 로그 11/14 이전(보관 기간 지남)

## 재현 방법 (읽기 전용)

- 로그: `sudo zcat -f /var/log/apache2/access.log.*.gz access.log.1 access.log | grep 'Googlebot/2.1'` → 93.152.209.6·비밀 파일 탐색 경로 제외 → 날짜·경로별 집계.
- 본문 링크 수: wp db query로 공개 글 post_content에 `/{slug}/`가 들어간 다른 글 수.
- 클릭 깊이: 홈에서 /en/ 아래 링크만 따라 curl BFS(깊이 4).
- lastmod: hunt_en-sitemap.xml lastmod vs post_modified_gmt.

---

## 재판 결과 (11/29, 유죄 12:0, 전문 ~/huntlab-ops/court-20261129-crawl/VERDICT.md)
- 판결: "적힌 그대로는 진행할 수 없다. 이번 주에 크롤링 통계부터 확인하고, 1·2안을 12/16 성공 숫자와 함께 다시 쓰고, 3안은 12/21까지 보류하라. 그렇게 고친 안은 다시 재판할 만하다."
- 유지된 혐의: ① 3안이 공개 글 12/21 규칙 위반(12명) ② 3안 멈춤 날짜 없음·남은 색인 EN 18편 위험(7명) ③ 한꺼번에·잴 자 없음(5명).
- 반영(11/29): 새로 시작하는 것 없음. 1안(공개 속도)·2안(EN 답글)은 **이미 결정된 범위만** 계속(11/24 정책 v2, 11/28 EN-2 판결) — 이번 판결로 새로 키우지 않는다. 3안은 12/21 이후 재심 안건으로만.

## 재심 안 초안 (조건 ①②③ 반영, GSC 확인 뒤 숫자 채움)
- 0안 먼저: 사용자 구글 로그인 → GSC 설정 > 크롤링 통계: 지난 90일 총 요청·HTML 요청·평균 응답 시간·Host status(robots·DNS·연결) 기록 = **기준선(B)**. 기준선 나온 날을 D0으로.
- 1·2안 시작은 D0 다음 날부터. 12/16 성공 숫자(미리 고정):
  - 성공: GSC 크롤링 통계 HTML 요청 7일 평균 ≥ 기준선 주 평균 × 1.5 **그리고** 11/21 뒤 새 EN 10편 중 ≥ 3편이 "URL is unknown"에서 벗어남(insp).
  - 실패: HTML 요청 7일 평균 ≤ 기준선 **그리고** 새 EN 벗어난 글 0 → 12/16 회의에서 (나)/(다) 재판 안건에 붙인다.
  - 그 사이: 판정 보류(12/21 전 재측정).
  - 2안 보조: 답글 단 EN 글의 구글봇 첫 방문(답글 전후 7일), 서버 로그는 보조 지표로만.
- 3안: 12/21 이후, 하루 2편 이하, 판정은 링크 단 새 글의 첫 방문일·insp(2주). 12월 업데이트 진행 중이면 시작하지 않음.

## 0안 결과 — GSC 크롤링 통계 기준선 (11/29 14:5x, 사용자 로그인 뒤, 최종 업데이트 11/27)
- CSV: ~/huntlab-ops/gsc-crawl-1129-{all,html}.zip, 일별 ~/huntlab-ops/gsc-crawl-1129-{all,html}-daily.csv
- 90일 총 5,170회·평균 응답 946ms. Host status huntlab.app 5,038·www 132 모두 문제 없음.
- 응답 200 78%·404 17%(지운 /category/ai/·/tag/…·옛 글)·301 4%. 목적 새로고침 93%·검색 7%. HTML 38%·이미지 17%·CSS 14%.
- HTML 주별 하루 평균: 10/03~ 20.6 → 23.1 → 27.6 → 33.6 → 34.3 → 36.0 → 11/14~20 41.3 → **11/21~27 24.7**(−40%). 일별 11/21 47·22 26·23 22·24 26·25 24·26 14·27 14.
- 서버 로그(하루 1~4회)는 Cloudflare 캐시로 크게 덜 셈 → 측정은 GSC로.
- **B = 24.7회/일, D0 = 11/29.** 12/16 성공 ≥37/일 + 새 EN 10편 중 ≥3편 unknown 탈출, 실패 ≤24.7 + 0편.

## 재심 결과 (11/29 15:2x, 유죄 8:4 — "행동이 아니라 저울", 전문 ~/huntlab-ops/court-20261129-crawl-retrial/VERDICT.md)
- 판결: 11/30 전에 점검표를 고치고 1·2안은 예정대로 시작.
- **고친 12/16 점검표 (11/29 확정, 이후 바꾸지 않음):**
  1. 1안 지표(사이트 수집): 성공 = 12/09~15 GSC HTML 요청 하루 평균 **≥ 45회**. 근거: 하락 전 최고 주평균 41.3(11/14~20)을 넘어야 "저절로 원래대로 돌아옴" 이상이라 볼 수 있고, 10/31~11/20 주간 변동이 +2~15%라 41.3 × 1.1 ≈ 45로 잡음. 실패 = ≤ 24.7(B). 그 사이 = 보류.
  2. 1안 보조 지표(이름 변경): "11/21 뒤 새 영어 10편 중 ≥ 3편이 unknown 탈출"은 **1안(사이트 전체 품질 신호) 지표**로만 본다.
  3. 2안 지표: 답글은 **새 영어 10편 중 직접 답이 되는 글을 먼저** 가리킨다(없으면 다른 공개 글, 그 경우 2안 지표에서 제외). 효과는 답글 단 글의 GSC URL 검사 "마지막 크롤링" 날짜(답글 전 vs 답글 뒤 7일)로만 잰다. 11/29 #617 답글(cv_bridge 글)은 10편 밖 → 기준 기록만.
  4. 색인 수 바닥: 12/16 insp 색인 ≥ 27편(M1 바닥). 27 미만이면 1·2안 성공이어도 "사이트 하락 계속"으로 적고 12/16 회의 안건.
  5. 12/16 판정은 **1월 공개량을 저절로 정하지 않는다** — 1월 한국어 하루 1편 상한은 사용자 결정 그대로, 바꾸려면 별도 재판·사용자 승인.
- 3안: 12/21 뒤 별도 재심(그대로).

### D0 출발점 — 새 EN 10편 URL 검사 (11/29 15:2x, API, 답글 전)
- 10편 = 11/21~28 공개 #2523·#1584·#1618·#1665·#2568·#1707·#1718·#1732·#1910·#1928.
- 11/29: **Discovered 8편**(#2523·#1584·#1618·#1707·#1718·#1732·#1910·#1928), unknown 2편(#1665 service-call·#2568 camera-info). **10편 모두 lastCrawlTime 없음**(한 번도 안 읽음).
- 11/27 같은 글: 대부분 unknown(확인된 7편 unknown, #1732 Discovered, 2편은 11/27 목록에 없음) → 이틀 사이 사이트맵·링크로 주소 발견이 진행됨. 1·2안 시작 전에 생긴 변화.
- 주의(판정 규칙은 고치지 않고 기록만): 고친 점검표 2번 "≥3편 unknown 탈출"은 D0에 이미 8편이 충족 → 이 지표는 판별력이 없다. 12/16에는 **lastCrawlTime 생긴 편수**(D0 0/10)도 함께 적어 회의 자료로 쓴다(판정 규칙 변경은 재판 필요).
- 2안 출발점: #617 답글 글(cv_bridge numpy 2) = unknown·크롤링 없음(11/29), #1959(11/29 공개) unknown.


정정(11/30): 위 표 10행 'IndexNow 미사용'은 틀림 — mu-plugin huntlab-indexnow.php가 post·hunt_en 공개 순간 api.indexnow.org에 알린다(구글 비참여라 구글 효과 0은 그대로). 11/30 공개 후 수정 132편을 1회 재제출.
