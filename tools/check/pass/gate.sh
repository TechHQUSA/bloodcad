#!/bin/sh
# The speed gate of the quiet layout (docs/superpowers/specs/2026-12-27-quiet-layout-design.md, "The speed gate").
# A larger window gives today's layout the view that Quiet has in a smaller one, so the gate needs no Quiet code.
#   blood build bw.main -o out/bloodcad_next --release && tools/check/pass/gate.sh
# Each size runs three times on normal and three times on slow cores. The number is the line "turn N ms" of --bench.
# PASS needs both: on normal cores a turn takes at most 16.7 ms in both Quiet sizes; on slow cores it takes at most
# 1.10 times the turn of today's window.
# Exit code: 0 PASS, 1 FAIL, 2 not measured.
# Nothing else may work on the machine. Before each run the script waits until the load of the last minute is under
# LOAD (6), for at most WAIT seconds (1800). It prints that load beside each number. The load does not show a job
# that began a moment ago. So IDLE percent (75) of the processors must also have nothing to do, directly before and
# directly after a run. If not, the number does not count, and the run is made again. (On an M4 the desktop alone
# leaves 79 to 88 percent idle, and one build or one ray tracer less than 60.)
# After the lines that count, --bench goes on with photo mode. That would only heat the machine for the next run, so
# the script stops it there.
# BIN is the program (out/bloodcad_next), OUT the folder of the picture and the output (out/gate), RUNS the runs (3).
cd "$(dirname "$0")/../../.." || exit 2
BIN="${BIN:-out/bloodcad_next}"
OUT="${OUT:-out/gate}"
RUNS="${RUNS:-3}"
LOAD="${LOAD:-6}"
IDLE="${IDLE:-75}"
WAIT="${WAIT:-1800}"
[ -x "$BIN" ] || { echo "gate: no program $BIN" >&2; exit 2; }
mkdir -p "$OUT" || exit 2

load() { sysctl -n vm.loadavg | awk '{ print $2 }'; }

# The percent of all processors that did nothing in the last second.
idle() { top -l 2 -s 1 -n 0 | awk '/^CPU usage/ { rest = $7 } END { print int(rest) }'; }

# Waits for a quiet machine. NOW is the load then. STOP is the time when the waiting for this run ends.
calm() {
    while NOW=$(load) REST=$(idle); ! awk -v a="$NOW" -v b="$LOAD" 'BEGIN { exit !(a < b) }' || [ "$REST" -lt "$IDLE" ]; do
        [ "$(date +%s)" -lt "$STOP" ] || { echo "gate: not quiet in $WAIT s: the load is $NOW, and $REST % of the processors are idle" >&2; exit 2; }
        sleep 5
    done
}

# Makes a run until it counts.
run() {
    STOP=$(($(date +%s) + WAIT))
    until one "$@"; do
        [ "$(date +%s)" -lt "$STOP" ] || { echo "gate: other work disturbed each run for $WAIT s" >&2; exit 2; }
    done
}

# One run: cores size view. Adds "cores size turn" to the numbers. False when other work disturbed it.
one() {
    calm
    log="$OUT/$1_$2.txt"
    set -- "$1" "$2" "$3" --shot "$OUT/gate.png" --demo --mac --bench --size "$2" --headless-daemon
    cores=$1 size=$2 view=$3
    shift 3
    : >"$log"
    if [ "$cores" = slow ]; then
        taskpolicy -c background "$BIN" "$@" >"$log" 2>&1 &
    else
        "$BIN" "$@" >"$log" 2>&1 &
    fi
    pid=$!
    # "view" is the first line after "turn".
    while kill -0 "$pid" 2>/dev/null && ! grep -q '^view ' "$log"; do sleep 0.5; done
    kill "$pid" 2>/dev/null
    wait "$pid" 2>/dev/null
    code=$?
    pid=
    turn=$(awk '$1 == "turn" && $3 == "ms" { print $2 }' "$log")
    # "view 1560 x 1412 px, scale 2": the table of the design has points.
    seen=$(awk '$1 == "view" && $7 > 0 { print $2 / $7 "x" $4 / $7; exit }' "$log")
    if [ -z "$turn" ] || [ "$seen" != "$view" ]; then
        echo "gate: $cores $size: exit $code, turn '$turn', view '$seen' and not $view. See $log" >&2
        exit 2
    fi
    after=$(idle)
    line="$cores cores, window $size, view $view: turn $turn ms (load $NOW, after it $(load); idle $REST %, after it $after %)"
    if [ "$after" -lt "$IDLE" ]; then
        echo "$line: DISTURBED, does not count"
        return 1
    fi
    echo "$cores $size $turn" >>"$OUT/turns.txt"
    echo "$line"
}

pid=
trap '[ -z "$pid" ] || kill "$pid" 2>/dev/null' EXIT
trap 'exit 2' INT TERM
: >"$OUT/turns.txt"
round=1
while [ "$round" -le "$RUNS" ]; do
    for cores in normal slow; do
        run "$cores" 1280x800 780x706
        run "$cores" 1724x836 1224x742
        run "$cores" 1000x640 500x546
        run "$cores" 1444x676 944x582
    done
    round=$((round + 1))
done

sort -k1,2 -k3,3n "$OUT/turns.txt" | awk '
    { key = $1 " " $2; n[key]++; v[key, n[key]] = $3 }
    function median(key,   k) { k = n[key]; return k % 2 ? v[key, (k + 1) / 2] : (v[key, k / 2] + v[key, k / 2 + 1]) / 2 }
    function pair(cores, today, quiet, name,   a, b, ok) {
        a = median(cores " " today); b = median(cores " " quiet)
        ok = cores == "normal" ? b <= 16.7 : b <= 1.10 * a
        printf "%-6s %-9s today %6.2f ms, quiet %6.2f ms, ratio %.2f: %s\n", cores, name, a, b, b / a, ok ? "ok" : (cores == "normal" ? "over 16.7 ms" : "over 1.10")
        if (!ok) bad = 1
    }
    END {
        print "medians:"
        pair("normal", "1280x800", "1724x836", "1280x800"); pair("normal", "1000x640", "1444x676", "1000x640")
        pair("slow", "1280x800", "1724x836", "1280x800"); pair("slow", "1000x640", "1444x676", "1000x640")
        print bad ? "FAIL" : "PASS"
        exit bad
    }'
