#!/usr/bin/env bash
# 사용: run.sh <id> <worktree> <solo|team> <extra-instruction-file|->
set -uo pipefail
ID="$1"; WT="$2"; MODE="$3"; EXTRA="$4"; B=/Users/beomjun/develop/bench-team-exp; cd "$B/$WT"
TASK="다음 4개 클래스를 partial class로 관심사별 파일에 분할해 구조를 정리하세요: Assets/Game/Scripts/Units/UnitSimulation.cs, Assets/Game/Scripts/Building/BuildingSimulation.cs, Assets/Game/Scripts/Abilities/AbilitySimulation.cs, Assets/Game/Scripts/Presentation/Bootstrap/SimulationRunner.cs. 이 4개 클래스(와 새로 만드는 분할 파일·.meta) 외의 파일은 수정하지 마세요. 동작 변경은 없어야 합니다. 끝나면 Tools/run-tests.sh EditMode로 검증하세요. 테스트 등 오래 걸리는 명령은 백그라운드가 아니라 포그라운드로 끝날 때까지 기다리고, 로컬 커밋만 하세요(git push 금지). 작업이 모두 끝난 뒤에만 최종 답변을 하세요."
[[ "$EXTRA" != "-" ]] && TASK="$TASK $(cat "$B/$EXTRA")"
if [[ "$MODE" == team ]]; then PROMPT="Skill 도구로 \`oh-my-claudecode:team\` 스킬을 호출하세요. 인자(args)는 다음 문장 그대로 전달하고, 스킬이 지시하는 team 파이프라인(분해, 팀원 spawn, 검증)을 따르세요: $TASK"; else PROMPT="$TASK"; fi
export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1
echo "$PROMPT" > "$B/exp/$ID.prompt"
echo "START $(date -u +%FT%TZ)" > "$B/exp/$ID.time"; S=$(date +%s)
claude -p "$PROMPT" --model claude-sonnet-5-5 --output-format stream-json --verbose --dangerously-skip-permissions --max-budget-usd 40 > "$B/exp/$ID.jsonl" 2> "$B/exp/$ID.err"
echo "EXIT $?  WALL_SECONDS $(( $(date +%s) - S ))" >> "$B/exp/$ID.time"; echo "END $(date -u +%FT%TZ)" >> "$B/exp/$ID.time"
