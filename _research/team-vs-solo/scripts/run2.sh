#!/usr/bin/env bash
# 2차: 두 방식 모두 "테스트는 포그라운드로 끝까지" 문구 추가, stream-json으로 도구 호출 기록
set -uo pipefail
MODE="$1"; B=/Users/beomjun/develop/bench-team-exp; cd "$B/$MODE"
BASE="현재까지의 작업 내용은 이미 커밋돼 있습니다(git push는 하지 마세요, 로컬 커밋만). 코드 구조 정리 및 구조화하여 잘 정리해주세요. 동작 변경은 없어야 하며, 끝나면 Tools/run-tests.sh EditMode로 검증하세요. 테스트 등 오래 걸리는 명령은 백그라운드가 아니라 포그라운드로 끝날 때까지 기다리고, 작업이 모두 끝난 뒤에만 최종 답변을 하세요."
if [[ "$MODE" == team ]]; then PROMPT="/oh-my-claudecode:team $BASE"; export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1; else PROMPT="$BASE"; fi
echo "START $(date -u +%FT%TZ)" > "$B/$MODE.time"; S=$(date +%s)
claude -p "$PROMPT" --output-format stream-json --verbose --dangerously-skip-permissions --max-budget-usd 40 > "$B/$MODE.jsonl" 2> "$B/$MODE.err"
echo "EXIT $?  WALL_SECONDS $(( $(date +%s) - S ))" >> "$B/$MODE.time"; echo "END $(date -u +%FT%TZ)" >> "$B/$MODE.time"
