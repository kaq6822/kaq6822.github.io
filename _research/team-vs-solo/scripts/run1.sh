#!/usr/bin/env bash
# 사용: run.sh solo|team   (같은 기준 커밋 33a9b9a 워크트리에서 같은 작업을 실행하고 JSON/시간 기록)
set -uo pipefail
MODE="$1"; B=/Users/beomjun/develop/bench-team-exp; cd "$B/$MODE"
BASE="현재까지의 작업 내용은 이미 커밋돼 있습니다(git push는 하지 마세요, 로컬 커밋만). 코드 구조 정리 및 구조화하여 잘 정리해주세요. 동작 변경은 없어야 하며, 끝나면 Tools/run-tests.sh EditMode로 검증하세요."
if [[ "$MODE" == team ]]; then PROMPT="/oh-my-claudecode:team $BASE"; export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1; else PROMPT="$BASE"; fi
echo "START $(date -u +%FT%TZ)" > "$B/$MODE.time"
S=$(date +%s)
claude -p "$PROMPT" --output-format json --dangerously-skip-permissions --max-budget-usd 40 > "$B/$MODE.json" 2> "$B/$MODE.err"
echo "EXIT $?  WALL_SECONDS $(( $(date +%s) - S ))" >> "$B/$MODE.time"
echo "END $(date -u +%FT%TZ)" >> "$B/$MODE.time"
