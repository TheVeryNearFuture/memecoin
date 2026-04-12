#!/usr/bin/env bash
# golf-clap: play a random sound clip on the first prompt of a Claude Code session.
#
# Gating:
#   - Silent no-op if $CLAUDE_SOUNDS=0            (manual opt-out)
#   - Silent no-op if $sounds_dir is empty        (no clips installed yet)
#   - Fires only once per session_id              (first UserPromptSubmit only)
#
# Picking:
#   - Uniform random across all clips in ./sounds (*.wav, *.mp3, *.ogg, *.aiff)
#   - Re-rolls if the chosen clip equals the previous session's pick
#
# Playback:
#   - macOS: afplay
#   - Linux: paplay -> aplay -> ffplay (first available)
#   - Windows (git-bash/msys/cygwin): PowerShell SoundPlayer
#   - Backgrounded so the hook returns immediately
#
# State files in $TMPDIR:
#   claude-golf-clap-last                 (last picked clip path)
#   claude-golf-clap-session-<id>/        (per-session marker directory)

set -u

# ---- Opt-out ----
if [ "${CLAUDE_SOUNDS:-1}" = "0" ]; then
  exit 0
fi

# ---- Paths ----
PLUGIN_ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
SOUNDS_DIR="$PLUGIN_ROOT/sounds"
STATE_DIR="${TMPDIR:-/tmp}"
LAST_FILE="$STATE_DIR/claude-golf-clap-last"

# ---- Parse session_id from hook stdin ----
STDIN_JSON=""
if [ ! -t 0 ]; then
  STDIN_JSON="$(cat 2>/dev/null || true)"
fi

SESSION_ID=""
if [ -n "$STDIN_JSON" ] && command -v jq >/dev/null 2>&1; then
  SESSION_ID=$(printf '%s' "$STDIN_JSON" | jq -r '.session_id // empty' 2>/dev/null || true)
fi

# No session_id means we can't dedupe; bail rather than firing on every prompt.
if [ -z "$SESSION_ID" ]; then
  exit 0
fi

# Sanitize (defence in depth — session_id should already be safe)
SESSION_ID="${SESSION_ID//[^a-zA-Z0-9._-]/}"
SESSION_MARKER="$STATE_DIR/claude-golf-clap-session-$SESSION_ID"

# ---- First-prompt gate (atomic via mkdir) ----
if ! mkdir "$SESSION_MARKER" 2>/dev/null; then
  # Already fired for this session (or a concurrent hook beat us to it)
  exit 0
fi

# ---- Collect clips ----
shopt -s nullglob
FILES=("$SOUNDS_DIR"/*.wav "$SOUNDS_DIR"/*.mp3 "$SOUNDS_DIR"/*.ogg "$SOUNDS_DIR"/*.aiff)
shopt -u nullglob
count=${#FILES[@]}
if [ "$count" -eq 0 ]; then
  exit 0
fi

# ---- Pick with no-repeat vs previous session ----
LAST="$(cat "$LAST_FILE" 2>/dev/null || true)"
PICK="${FILES[RANDOM % count]}"
attempts=0
while [ "$count" -gt 1 ] && [ "$PICK" = "$LAST" ] && [ "$attempts" -lt 8 ]; do
  PICK="${FILES[RANDOM % count]}"
  attempts=$((attempts + 1))
done

# Persist for next session's no-repeat check
printf '%s' "$PICK" > "$LAST_FILE" 2>/dev/null || true

# ---- Play (backgrounded so the hook exits fast) ----
play_async() {
  case "$(uname -s)" in
    Darwin)
      afplay "$PICK" >/dev/null 2>&1 &
      ;;
    Linux)
      if command -v paplay >/dev/null 2>&1; then
        paplay "$PICK" >/dev/null 2>&1 &
      elif command -v aplay >/dev/null 2>&1; then
        aplay -q "$PICK" >/dev/null 2>&1 &
      elif command -v ffplay >/dev/null 2>&1; then
        ffplay -nodisp -autoexit -loglevel quiet "$PICK" >/dev/null 2>&1 &
      fi
      ;;
    MINGW*|MSYS*|CYGWIN*)
      powershell.exe -NoProfile -Command "(New-Object Media.SoundPlayer '$PICK').PlaySync()" >/dev/null 2>&1 &
      ;;
  esac
  disown 2>/dev/null || true
}

play_async
exit 0
