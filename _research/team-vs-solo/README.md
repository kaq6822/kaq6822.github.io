# 연구 자료: AI 에이전트 team vs solo 실험

블로그 글 [AI 에이전트를 팀으로 쓰면 더 나아질까: 같은 리팩터링을 9번 돌려 본 실험](../../blog/posts/ai-agent-team-vs-solo-experiment.html)의 원자료입니다.
`_`로 시작하는 폴더라 GitHub Pages(Jekyll 기본 빌드)에서 배포되지 않습니다.

## 실험 대상
- 비공개 개인 Unity 게임 프로젝트의 리팩터링 과업(큰 C# 클래스를 `partial` 파일로 분할).
- 기준 커밋 `33a9b9a`, 실험마다 별도 git worktree, Unity `Library`는 APFS 복제.
- Claude Code 2.1.287, 모델 `claude-sonnet-5-5`, 헤드리스 `claude -p --output-format stream-json`.
- team = oh-my-claudecode `team` 스킬(OMC 5.1.0), 헤드리스에서는 Skill 도구 호출을 프롬프트로 명시.

## 구성
| 경로 | 내용 |
|---|---|
| `reports/REPORT.md` | 1차 실험(범위 미지정): 설계, 헤드리스 슬래시 함정, 결과, 호출 검증, 흐름·품질 비교 |
| `reports/INSIGHTS.md` | 1차의 "왜 team은 넓게, solo는 좁게 잡았나 / 왜 solo 마감이 깔끔했나" 조사 노트(머리에 2차 후 정정) |
| `reports/EXPERIMENTS-2.md` | 2차 실험: 범위 고정, 위임 지시문 조작, 워커 검증 권한 |
| `data/metrics.tsv` | 실행별 시간·비용·토큰·산출 지표 |
| `data/files.tsv` | 실행별 결과 커밋의 분할 파일 목록, 줄 수, 파일 목적 주석 여부 |
| `prompts/` | 2차 실험에 실제로 넣은 프롬프트와 조건 문장 |
| `scripts/` | 실행·분석 스크립트(당시 경로 `/Users/beomjun/develop/bench-team-exp` 기준, 기록용) |
| `raw/` | **커밋 제외(.gitignore).** stream-json 원본 로그와 결과 커밋 git bundle. 비공개 게임 코드가 포함돼 로컬에만 둡니다 |

## raw/ (로컬 전용)
- `run1/`, `run2/`, `run3/` — 1차 실험 로그(solo-1·team-1, solo-2·team-2, team-3)
- `exp/` — 2차 실험 로그, `exp/void/` — 조건 파일 경로 버그로 조건 없이 돈 실행(e2는 team 반복 측정으로 사용, e3는 중단·폐기)
- `bench-results.bundle` — 결과 브랜치·태그(`bench/*`)를 담은 git bundle. 게임 저장소에서 `git fetch <bundle> 'refs/*:refs/*'`로 복원 가능
