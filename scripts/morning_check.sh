#!/bin/bash
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"                        #Locate the project folder 

for label in local.internapi.weather local.internapi.fred; do       #Loops through weather and fred jobs
    echo "=== $label ==="                                           #Printing header with the job name 
    launchctl print "gui/$(id -u)/$label" 2>/dev/null | grep -E "state|last exit" || echo "Not loaded"  #State of the job, running/not running
    echo "--- last log lines ---"
    name=$(echo "$label" | sed 's/local.internapi.//')                  
    tail -3 "$REPO_DIR/logs/${name}.log" 2>/dev/null || echo "No log file"      #Last time ran, showing last 3 lines of job's log file 
    echo ""
done