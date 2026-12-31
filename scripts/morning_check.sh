#!/bin/bash
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"                        #Locate the project folder 

for label in local.internapi.weather local.internapi.fred; do       #Loops through weather and fred jobs
    name=$(echo "$label" | sed 's/local.internapi.//')
    echo "=== $label ==="                                           #Printing header with the job name 

    #Loaded/state/last exit code
    if launchctl print "gui/$(id -u)/$label" >/dev/null 2>&1; then
        launchctl print "gui/$(id -u)/$label" | grep -E "state =|last exit code"
    else
        echo "Not loaded"
    fi

        #How the last run ended, in words
    if launchctl print "gui/$(id -u)/$label" >/dev/null 2>&1; then
        exit_line=$(launchctl print "gui/$(id -u)/$label" 2>/dev/null | grep "last exit code")
        if echo "$exit_line" | grep -q "never exited"; then
            echo "Last run: has not run yet"
        elif echo "$exit_line" | grep -q "= 0"; then
            echo "Last run: OK"
        else
            echo "Last run: FAILED"
        fi
    else
        echo "Last run: not loaded (cannot determine)"
    fi

    #When it last ran — from the log
    echo "Last ran: $(tail -1 "$REPO_DIR/logs/${name}.log" 2>/dev/null | cut -d' ' -f1-2)"
    echo "--- last log lines ---"
    tail -3 "$REPO_DIR/logs/${name}.log" 2>/dev/null || echo "No log file"

    #Error output from launchd
    echo "--- launchd errors ---"
    cat "$REPO_DIR/logs/launchd_${name}.err" 2>/dev/null || echo "No error file"
    echo ""
done