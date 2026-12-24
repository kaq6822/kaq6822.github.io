# 블로그 글감 22편 작업 자료 (2026-12-24)

글을 쓰기 전에 조사한 글쓰기 방법, 재현 실험, 메모에서 바로잡은 내용을 모아 둔다. 이 디렉터리는 사이트에 배포되지 않지만 저장소에서는 공개된다.

## 술술 읽히는 기술 글 쓰는 법

### 조사에서 얻은 것

| 발견 | 적용 | 출처 |
|---|---|---|
| 독자는 화면의 글을 다 읽지 않고 훑는다 | 처음 두 문단에 상황과 결론을 둔다 | [NN/g](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) |
| 문단은 한 주제, 3~5문장이 읽기 좋다 | 첫 문장에 요점을 쓴다 | [Google](https://developers.google.com/tech-writing/one/paragraphs) |
| 배경보다 독자가 얻을 것을 먼저 쓴다 | "무엇을 알게 되는가"를 도입부에 밝힌다 | [토스](https://technical-writing.dev/architecture/value-first-cost-later.html) |
| 추상적인 정의로 시작하면 어렵다 | 겪어 본 장면 → 예시 → 정의 순서로 쓴다 | [Julia Evans](https://jvns.ca/blog/confusing-explanations/) |
| 사고 직후의 오판까지 적은 글이 믿음직하다 | 틀린 가설과 버린 이유를 남긴다 | [Cloudflare](https://blog.cloudflare.com/18-november-2025-outage/) |
| 나아지지 않은 지표도 적는다 | 마지막에 한계와 아쉬운 점을 쓴다 | [우아한형제들](https://techblog.woowahan.com/29127/) |
| 번역투와 군말이 속도를 떨어뜨린다 | "~을 수행한다", "~을 통해"를 줄인다 | [토스](https://technical-writing.dev/sentence/natural-kor-expression.html) |

### 글 유형별 골격

- **문제 해결기**: 증상 → 원인 한 줄 → 필요한 배경만 → 가설과 실패 → 해결 → 전후 수치 → 남은 문제
- **개념 설명**: 겪어 본 장면 → 없으면 생기는 문제 → 작은 예 → 원리 → 흔한 오해 → 쓸 때와 쓰지 않을 때
- **비교 실험**: 질문과 결론 → 조건 → 결과 표 → 예상과 다른 점 → 한계 → 고르는 기준
- **의견·트렌드**: 계기 → 주장 쪼개기 → 근거와 반론 → 성립하는 조건 → 해 볼 일

### 점검표

- [ ] 첫 세 문장에 상황과 문제가 있다
- [ ] 소제목만 읽어도 줄거리가 이어진다
- [ ] 문단마다 주제가 하나다
- [ ] 표와 코드 앞뒤에 무엇을 볼지 적었다
- [ ] 수치에 단위와 측정 조건이 있다
- [ ] 직접 잰 값, 계산한 값, 남이 잰 값을 구분했다
- [ ] 하지 않은 경험을 한 것처럼 쓰지 않았다
- [ ] 지워도 뜻이 같은 문장을 지웠다

## 재현 실험

Apple M1, 메모리 16GB, macOS 26.6.2, Python 3.9.6, Node 24.18.0, Java 21에서 실행했다. 절댓값보다 경향을 보는 용도다. `nagle_delayed_ack.py`만 Apple M5, macOS 26.6.2, Python 3.14.3에서 측정 순서를 섞어 다시 쟀다.

| 스크립트 | 확인하는 것 |
|---|---|
| `scripts/shard_pagination.py` | 샤드 8개에서 OFFSET과 커서가 읽는 행 수 |
| `scripts/entropy_compression.py` | 잡음에 따른 시계열 압축률 변화. TimescaleDB 실측이 아님 |
| `scripts/fsync_cost.py` | 디스크 확인 횟수와 처리량 |
| `scripts/nagle_delayed_ack.py` | 루프백에서 TCP_NODELAY의 차이 |
| `scripts/tcp_round_robin.js` | 연결 단위 분산의 쏠림과 복귀 문제 |
| `scripts/LogStall.java` | 디스크 정지 시 동기·비동기 로그의 대기. Logback 실측이 아닌 모형 |
| `scripts/double_compression.py` | gzip, base64, deflate 단계별 크기 |

## 메모에서 바로잡은 내용

| 메모 | 확인 결과 |
|---|---|
| Dart가 LSP4IJ를 채택 | 2026년 5월 채택, 7월 버전에서 제거 |
| flutter_local_notifications는 SPM 미지원 | 19.0.0부터 지원. 당시 앱의 버전이 17.2.4였음 |
| TCP는 라운드로빈이 불가능 | 연결 단위로는 가능, 메시지 단위는 불가능 |
| event polling으로 끊김 감지 극복 | 커널이 아는 사건만 전달. 하트비트가 필요 |
| AWS는 swap을 안내하지 않음 | 공식 안내가 있음 |
| 원격 근무가 줄고 있음 | 미국 재택 비율은 25% 안팎에서 정체 |
| FDE와 SRE 수요가 함께 증가 | FDE는 확인, SRE는 근거를 찾지 못함 |
| 구글 임베딩은 상대적으로 부정확 | 범용 순위와 분야별 순위가 다르다는 정도만 확인 |
