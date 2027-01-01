#!/bin/bash
# F23 live-window proof on a Mac: EVERY AXButton of a real BloodCad window is pressed with the
# assistive action AXPress (through System Events), and the app's own a11y log must show the press
# arriving AND the command it runs. One button unproven -> the script fails loud and non-zero.
# There are no skips: a button that cannot be found, pressed, or accounted for is a FAIL row.
#
# Run it from a checkout on the Mac:  bash tools/check/a11y-live-probe.sh <out-dir>
# Knobs (env): PROJECT (default examples/m6-bolt.bloodcad -- the app MUST launch with a project
# file as its only argument or it opens an empty session with no UI tree: window mode never reads
# settings.json and --layout is shot-mode only), SCAN_TIMEOUT s (default 180), PRESS_TIMEOUT s
# (default 12), SETTLE s between presses (default 1.5), NOOP_ALLOW (ERE; button names whose
# press may legitimately log "ran no command" -- declare them, an undeclared one still fails).
#
# It builds out/bloodcad_next from this checkout, then starts the app once WITH the project file
# (isolated HOME, BLOODCAD_LOG_A11Y=1), raises it frontmost, waits for the UI tree, enumerates the
# buttons of window 1, re-scans before every press (the tree can change under you -- that is what
# F23 is about), presses by index after the name was re-checked, sends Escape to close anything a
# press opened, and writes into <out-dir>:
#   provenance.txt          date, macOS, branch, commit, project, binary sha256
#   run.log                 timestamped narration of the whole run
#   buttons-live.tsv        idx, name, x, y, w, h as the first scan saw them
#   transcript-live.txt     the app's own stderr (the a11y log lines live here)
#   results.tsv / .json     one row per button: idx, name, x, y, axpress, verdict, cmd, ts, log
#   summary.txt             counts and the list of unproven buttons
# Verdicts: PROVEN = the log says the press arrived on this button and "ran cmd N" followed.
#   NOOP-OK = declared in NOOP_ALLOW and the log says "ran no command". Everything else FAILS:
#   GONE, CHANGED, PRESS-ERROR, NO-EVIDENCE, MISMATCH (the log names another button), NO-MESSAGE.
# Exit codes: 0 all proven; 1 some button unproven; 2 usage; 3 no assistive access; 4 build failed.
# Requirements: toolchain v0.0.23 in ~/.blood, and assistive access for the program that runs this
# script (System Settings -> Privacy & Security -> Accessibility). Without the grant every press
# dies with -1719 "not allowed assistive access" and the proof is void -- the pre-check below says so.
# The human-witnessed capture (VoiceOver screen recording) for what automation cannot reach is in
# docs/handoff/f23-live-evidence.md.
set -u
OUT="${1:?usage: a11y-live-probe.sh <out-dir>}"
PROJECT="${PROJECT:-examples/m6-bolt.bloodcad}"
SCAN_TIMEOUT="${SCAN_TIMEOUT:-180}"
PRESS_TIMEOUT="${PRESS_TIMEOUT:-12}"
SETTLE="${SETTLE:-1.5}"
NOOP_ALLOW="${NOOP_ALLOW:-}"
WT="$(cd "$(dirname "$0")/../.." && pwd)"
BIN="out/bloodcad_next"
PROC="bloodcad_next"
mkdir -p "$OUT" || exit 2
RUNLOG="$OUT/run.log"
RESULTS="$OUT/results.tsv"
JTMP="$OUT/results.json.tmp"
: > "$RUNLOG"
: > "$RESULTS"
: > "$JTMP"
APP_PID=""

log() { printf '[%s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" | tee -a "$RUNLOG"; }
cleanup() { [ -n "$APP_PID" ] && kill "$APP_PID" 2>/dev/null; }
trap cleanup EXIT INT TERM

# ---- the environment -----------------------------------------------------------
cd "$WT" || exit 2
if [ ! -f "$PROJECT" ]; then
  log "FAIL: project file not found: $PROJECT (set PROJECT=<path>); without a project argument the app opens an empty session and there is nothing to press"
  exit 2
fi
{
  echo "# F23 live AXPress proof"
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "macos: $(sw_vers -productVersion) ($(uname -m))"
  echo "runner: $(whoami)@$(hostname)"
  echo "repo: $WT"
  echo "branch: $(git rev-parse --abbrev-ref HEAD)"
  echo "commit: $(git rev-parse HEAD)"
  echo "project: $PROJECT"
  echo "noop_allow: ${NOOP_ALLOW:-<none>}"
} > "$OUT/provenance.txt"
log "start; out=$OUT project=$PROJECT"

export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"
log "building $BIN (release)"
blood build bw.main -o "$BIN" --release >> "$RUNLOG" 2>&1 || {
  log "FAIL: build failed; see run.log"; exit 4; }
echo "binary sha256: $(shasum -a 256 "$BIN" | cut -d' ' -f1)" >> "$OUT/provenance.txt"

# Assistive access gate: a real UI query (Finder's first menu bar item), not just "can System
# Events start" -- listing processes works without the grant, reading UI elements does not.
# Fail here, not three minutes into a press loop.
if ! osascript -e 'with timeout of 15 seconds' -e 'tell application "System Events" to tell process "Finder" to get role of menu bar item 1 of menu bar 1' -e 'end timeout' >/dev/null 2>>"$RUNLOG"; then
  log "FAIL: no assistive access for System Events (-1719/-1743). Grant it in System Settings ->"
  log "Privacy & Security -> Accessibility to the program that runs this script (Terminal.app when run"
  log "from Terminal; over ssh grant the shell's responsible app), then re-run. The proof is void without it."
  exit 3
fi

# ---- the AppleScript workers ----------------------------------------------------
# One scan of window 1: every AXButton as idx<TAB>name<TAB>x<TAB>y<TAB>w<TAB>h, in tree order.
scan_as() {
  osascript - "$SCAN_TIMEOUT" <<EOF 2>>"$RUNLOG"
on run {tLimit}
  with timeout of (tLimit as integer) seconds
    tell application "System Events"
      tell process "$PROC"
        set res to ""
        set i to 0
        repeat with e in (entire contents of window 1)
          try
            if role of e is "AXButton" then
              set i to i + 1
              set p to position of e
              set sz to size of e
              set res to res & linefeed & i & tab & (name of e) & tab & (item 1 of p) & tab & (item 2 of p) & tab & (item 1 of sz) & tab & (item 2 of sz)
            end if
          end try
        end repeat
        return res
      end tell
    end tell
  end timeout
end run
EOF
}

# Press button #tIdx after re-checking its name; GONE/CHANGED are findings, not skips.
press_as() { # $1 = index, $2 = expected name
  osascript - "$1" "$2" <<EOF 2>>"$RUNLOG"
on run {tIdx, tName}
  with timeout of 90 seconds
    tell application "System Events"
      tell process "$PROC"
        set btns to {}
        repeat with e in (entire contents of window 1)
          try
            if role of e is "AXButton" then set end of btns to e
          end try
        end repeat
        if (count of btns) is less than (tIdx as integer) then return "GONE|" & (count of btns)
        set target to item (tIdx as integer) of btns
        set n to name of target
        if n is not tName then return "CHANGED|" & n & "|" & (count of btns)
        perform action "AXPress" of target
        return "PRESSED|" & n
      end tell
    end tell
  end timeout
end run
EOF
}

dismiss() { osascript -e 'tell application "System Events"' -e "tell process \"$PROC\" to set frontmost to true" -e 'keystroke escape' -e 'end tell' >/dev/null 2>&1; }

json_str() { printf '%s' "$1" | tr '\t\n\r' '   ' | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }

# ---- one live session ------------------------------------------------------------
UNPROVEN=""
TOTAL=0
PROVEN=0
home="$OUT/home-live"
tr="$OUT/transcript-live.txt"
bts="$OUT/buttons-live.tsv"
mkdir -p "$home/.bloodcad" || exit 2
log "[live] starting app with project $PROJECT"
rm -f "$tr"
HOME="$home" BLOODCAD_LOG_A11Y=1 "./$BIN" "$PROJECT" 2> "$tr" &
APP_PID=$!
# Wait for a real window (this query needs the grant too: mid-run revocation exits 3 here).
for _ in $(seq 1 60); do
  kill -0 "$APP_PID" 2>/dev/null || break
  wcnt=$(osascript -e 'with timeout of 5 seconds' -e "tell application \"System Events\" to tell process \"$PROC\" to count windows" -e 'end timeout' 2>"$OUT/.waiterr")
  if grep -Eq -- '-1719|-1743|not allowed assistive access' "$OUT/.waiterr" 2>/dev/null; then
    log "[live] FAIL: assistive access was taken away mid-run (-1719). Re-grant and re-run; the proof is void."
    cleanup; APP_PID=""; exit 3
  fi
  [ "${wcnt:-0}" -ge 1 ] && break
  sleep 0.5
done
if ! kill -0 "$APP_PID" 2>/dev/null; then
  log "[live] FAIL: the app died before any press (see transcript)"
  UNPROVEN="$UNPROVEN [app-died]"
  cleanup; APP_PID=""
else
  # Raise frontmost and give the UI tree a moment; then scan, retrying briefly while it populates.
  osascript -e 'tell application "System Events"' -e "tell process \"$PROC\" to set frontmost to true" -e 'end tell' >/dev/null 2>&1
  sleep "$SETTLE"
  n=0
  for attempt in 1 2 3 4 5 6; do
    scan_as > "$bts.raw" 2>/dev/null
    grep -v '^$' "$bts.raw" | sed 's/^\xef\xbb\xbf//' > "$bts"; rm -f "$bts.raw"
    n=$(wc -l < "$bts" | tr -d ' ')
    [ "$n" -gt 0 ] && break
    log "[live] no AXButton yet (attempt $attempt); the UI tree may still be building -- retrying"
    sleep 2
  done
  if [ "$n" -eq 0 ]; then
    log "[live] FAIL: the scan saw no AXButton at all -- assistive access denied mid-run, or no UI tree"
    UNPROVEN="$UNPROVEN [no-buttons]"
  fi
  if [ "$n" -gt 0 ]; then
  log "[live] $n buttons; pressing each with AXPress"
  i=1
  while [ "$i" -le "$n" ]; do
    name=$(awk -F'\t' -v k="$i" '$1==k {print $2}' "$bts")
    x=$(awk -F'\t' -v k="$i" '$1==k {print $3}' "$bts")
    y=$(awk -F'\t' -v k="$i" '$1==k {print $4}' "$bts")
    l0=$(wc -l < "$tr" 2>/dev/null | tr -d ' '); l0=${l0:-0}
    ax=$(press_as "$i" "$name"); axrc=$?
    # Wait for the app's log to react.
    seen=""
    for _ in $(seq 1 $((PRESS_TIMEOUT * 2))); do
      sleep 0.5
      l1=$(wc -l < "$tr" 2>/dev/null | tr -d ' '); l1=${l1:-0}
      [ "$l1" -gt "$l0" ] && { seen=$(tail -n +"$((l0 + 1))" "$tr"); break; }
    done
    pressline=$(printf '%s\n' "$seen" | grep -m1 '^a11y: press')
    ranline=$(printf '%s\n' "$seen" | grep -m1 '^a11y: ran')
    axkind="${ax%%|*}"
    verdict=""; cmd=""
    if [ "$axrc" -ne 0 ]; then
      verdict="PRESS-ERROR"
    elif [ "$axkind" != "PRESSED" ]; then
      verdict="$axkind"   # GONE / CHANGED: the tree moved under the harness -- a finding, not a skip
    elif [ -z "$pressline" ]; then
      verdict="NO-EVIDENCE"
    else
      lname=$(printf '%s' "$pressline" | sed -e 's/^a11y: press on button "\([^"]*\)".*/\1/')
      if [ "$lname" != "$name" ]; then
        verdict="MISMATCH"
      elif printf '%s' "$pressline" | grep -q ': a message$'; then
        if printf '%s' "$ranline" | grep -q '^a11y: ran cmd '; then
          verdict="PROVEN"; cmd=$(printf '%s' "$ranline" | sed -e 's/^a11y: ran cmd //' -e 's/,.*//')
        else
          verdict="NO-MESSAGE"
        fi
      elif [ -n "$NOOP_ALLOW" ] && printf '%s' "$name" | grep -Eq "$NOOP_ALLOW"; then
        verdict="NOOP-OK"
      else
        verdict="NO-MESSAGE"
      fi
    fi
    TOTAL=$((TOTAL + 1))
    tsrow=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    logjoin=$(printf '%s' "$seen" | tr '\n;' '  ' | tr '\t' ' ')
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$i" "$name" "$x" "$y" "$axkind" "$verdict" "$cmd" "$logjoin" >> "$RESULTS"
    if [ -n "$cmd" ]; then jcmd="$cmd"; else jcmd="null"; fi
    printf '{"index":%d,"name":"%s","x":%s,"y":%s,"axpress":"%s","verdict":"%s","cmd":%s,"ts":"%s","log":"%s"},\n' \
      "$i" "$(json_str "$name")" "$x" "$y" "$(json_str "$axkind")" "$verdict" \
      "$jcmd" "$tsrow" "$(json_str "$logjoin")" >> "$JTMP"
    if [ "$verdict" = "PROVEN" ] || [ "$verdict" = "NOOP-OK" ]; then
      PROVEN=$((PROVEN + 1)); log "[live] $i/$n \"$name\": $verdict${cmd:+ cmd $cmd}"
    else
      UNPROVEN="$UNPROVEN [#$i \"$name\": $verdict]"
      log "[live] $i/$n \"$name\": $verdict -- UNPROVEN (log saw: ${logjoin:-nothing})"
    fi
    dismiss; sleep "$SETTLE"
    i=$((i + 1))
  done
  fi
fi
cleanup; APP_PID=""; wait 2>/dev/null

# ---- the verdict -----------------------------------------------------------------
{ echo '['; sed '$ s/,$//' "$JTMP"; echo ']'; } > "$OUT/results.json"
rm -f "$JTMP"
log "buttons: $TOTAL, proven: $PROVEN, unproven: $((TOTAL - PROVEN))"
if [ -n "$UNPROVEN" ]; then
  { echo "F23 live proof: FAIL"; echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "total=$TOTAL proven=$PROVEN"; echo "unproven:$UNPROVEN"; } | tee "$OUT/summary.txt" >&2
  log "FAIL: unproven buttons remain; see summary.txt"
  exit 1
fi
{ echo "F23 live proof: PASS"; echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "all $TOTAL buttons proven (project: $PROJECT)"; } | tee "$OUT/summary.txt"
log "PASS: every button proven"
exit 0