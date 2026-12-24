#!/bin/bash
# Publishes HEAD to GitHub as ONE commit, without the files that must not be public (local history stays on this PC).
# Usage: publish_github.sh "message" [push]     without "push" it only prints what would go out
set -e
cd "$(git rev-parse --show-toplevel)"; git fetch -q origin
# sounds whose CC0 licence is not confirmed (the game folders: see KEEP); people models (Tripo, Mixamo animations)
OUT="SourceArt/Audio/Minigame1224 Content/Doboroku/NPC"
# stay as they are on GitHub: copies of pack materials, unconfirmed sounds
KEEP="Content/Doboroku/Map/Materials/CC Content/Audio/SE/Minigame Content/Audio/SE/Construction Content/Audio/BGM/BGM_Tunnel.uasset"
export GIT_INDEX_FILE="$(git rev-parse --git-dir)/publish.idx"; rm -f "$GIT_INDEX_FILE"
git read-tree HEAD
git rm -rq --cached --ignore-unmatch -- $OUT $KEEP
for k in $KEEP; do git ls-tree -r origin/main -- "$k" | git update-index --index-info; done
T=$(git write-tree); rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
C=$(git commit-tree "$T" -p origin/main -m "$1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>")
git diff --shortstat origin/main "$C"; echo "$C"
if [ "$2" = push ]; then git push origin "$C:refs/heads/main"; fi
