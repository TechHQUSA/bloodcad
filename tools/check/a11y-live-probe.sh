#!/bin/bash
# F23 live-window proof on a Mac: press the one-node buttons with System Events and keep the app's own log.
#
# Run it from a checkout of the fix branch on the Mac:  bash tools/check/a11y-live-probe.sh <out-dir>
# It builds out/bloodcad_next from this checkout, starts the app twice (old layout, then Quiet) with an
# isolated HOME and BLOODCAD_LOG_A11Y=1, presses "Front view", "Print check" and "Commands" by name through
# System Events, and writes provenance.txt plus transcript-old.txt / transcript-quiet.txt into <out-dir>.
# A press shows in the transcript as:
#   a11y: press on button "Front view" (id ...): a message
#   a11y: ran cmd <n>
# Requirements: the toolchain v0.0.23 in ~/.blood, and assistive access for osascript
# (System Settings -> Privacy & Security -> Accessibility). Without the grant every press fails with
# "osascript is not allowed assistive access" (-1719) and the proof is void.
set -u
OUT="${1:?usage: a11y-live-probe.sh <out-dir>}"
WT="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p "$OUT/home-old/.bloodcad" "$OUT/home-quiet/.bloodcad"
printf '{"layout":"old"}' > "$OUT/home-old/.bloodcad/settings.json"
printf '{"layout":"quiet"}' > "$OUT/home-quiet/.bloodcad/settings.json"
cd "$WT" || exit 1

export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"
blood build bw.main -o out/bloodcad_next --release || exit 1
{
  echo "# F23 live AXPress probe"
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "macos: $(sw_vers -productVersion) ($(uname -m))"
  echo "repo: $(pwd)"
  echo "branch: $(git rev-parse --abbrev-ref HEAD)"
  echo "commit: $(git rev-parse HEAD)"
  echo "binary sha256: $(shasum -a 256 out/bloodcad_next | cut -d' ' -f1)"
} > "$OUT/provenance.txt"

press_all() { # $1 = fixture HOME, $2 = transcript file
  local home="$1" tr="$2"
  rm -f "$tr"
  HOME="$home" BLOODCAD_LOG_A11Y=1 ./out/bloodcad_next 2> "$tr" &
  local pid=$!
  sleep 8
  kill -0 $pid 2>/dev/null || { echo "app died before presses" ; }
  for target in "Front view" "Print check" "Commands"; do
    echo "--- pressing: $target ($(date -u +%H:%M:%S))"
    /usr/bin/osascript <<EOF 2>> "$tr"
with timeout of 300 seconds
  tell application "System Events"
    tell process "bloodcad_next"
      set foundIt to false
      repeat with e in (entire contents of window 1)
        if foundIt is false then
          try
            if (role of e is "AXButton") and (name of e is "$target") then
              perform action "AXPress" of e
              set foundIt to true
            end if
          end try
        end if
      end repeat
      if foundIt is false then error "probe: no AXButton named $target in window 1"
    end tell
  end tell
end timeout
EOF
    sleep 2
  done
  sleep 1
  kill $pid 2>/dev/null
  wait $pid 2>/dev/null
}

press_all "$OUT/home-old" "$OUT/transcript-old.txt"
press_all "$OUT/home-quiet" "$OUT/transcript-quiet.txt"
cat "$OUT/provenance.txt"
echo "=== transcript-old ==="; cat "$OUT/transcript-old.txt"
echo "=== transcript-quiet ==="; cat "$OUT/transcript-quiet.txt"