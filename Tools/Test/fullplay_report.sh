#!/bin/bash
# short report of full plays: fullplay_report.sh f1 f2
cd "$(dirname "$0")/../../Saved/ChatRoles/minigame4/shots"
for t in "$@"; do echo "== $t"
grep -aE "GAME [0-9]+ (START|FINISHED)|PickMinigameLevel|ranking for the board|SUMMARY|STUCK|stuck|minigame result|all games played" $t/run.log | cut -c12-210
echo "-- errors"; grep -aE "Error:|Fatal|Accessed None|Ensure|LogScript: Warning|LogBlueprintUserMessages|Assertion" $t/run.log | grep -av "LogWindows: Error: Failed to load\|HTTP" | sed 's/^\[[^]]*\]\[[ 0-9]*\]//' | cut -c1-230 | sort | uniq -c | sort -rn | head -14
done
