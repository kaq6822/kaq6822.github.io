#!/usr/bin/env bash
# 3차 team: 헤드리스에서는 슬래시 접두가 전개되지 않으므로 Skill 도구 호출을 프롬프트로 명시
set -uo pipefail
B=/Users/beomjun/develop/bench-team-exp; cd "$B/team"
TASK="현재까지의 작업 내용은 이미 커밋돼 있습니다(git push는 하지 마세요, 로컬 커밋만). 코드 구조 정리 및 구조화하여 잘 정리해주세요. 동작 변경은 없어야 하며, 끝나면 Tools/run-tests.sh EditMode로 검증하세요. 테스트 등 오래 걸리는 명령은 백그라운드가 아니라 포그라운드로 끝날 때까지 기다리고, 작업이 모두 끝난 뒤에만 최종 답변을 하세요."
PROMPT="Skill 도구로 \`oh-my-claudecode:team\` 스킬을 호출하세요. 인자(args)는 다음 문장 그대로 전달하고, 스킬이 지시하는 team 파이프라인(분해, 팀원 spawn, 검증)을 따르세요: $TASK"
export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1
echo "START $(date -u +%FT%TZ)" > "$B/team.time"; S=$(date +%s)
claude -p "$PROMPT" --output-format stream-json --verbose --dangerously-skip-permissions --max-budget-usd 40 > "$B/team.jsonl" 2> "$B/team.err"
echo "EXIT $?  WALL_SECONDS $(( $(date +%s) - S ))" >> "$B/team.time"; echo "END $(date -u +%FT%TZ)" >> "$B/team.time"
