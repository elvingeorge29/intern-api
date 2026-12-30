#!/bin/bash
set -e

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"        #Repo folder, showing pathway, while giving scripts, moving repo root, and printing the repo pathway

WEATHER_TIME="${1:-07:00}"  #Times as parameters for weather 
FRED_TIME="${2:-07:05}"     #Times as parameters for fred

WEATHER_HOUR="${WEATHER_TIME%%:*}"  #Takes the hour(before colon)
WEATHER_MIN="${WEATHER_TIME##*:}"   #Takes the min(After colon)
FRED_HOUR="${FRED_TIME%%:*}"        #Same thing as ln 9 for fred 
FRED_MIN="${FRED_TIME##*:}"         #Same thing as ln 10 for fred 

mkdir -p "$REPO_DIR/logs"           #Creates a directory

write_plist() {             #Writes a plist for weather & fred
    local label=$1          #label
    local module=$2         #module
    local hour=$3           #hour
    local minute=$4         #min
    local out=$5            #ouput 
    local err=$6            #error

    cat > "$HOME/Library/LaunchAgents/${label}.plist" << PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${label}</string>
    <key>ProgramArguments</key>
    <array>
        <string>${REPO_DIR}/venv/bin/python</string>
        <string>-m</string>
        <string>${module}</string>
    </array>
    <key>WorkingDirectory</key>
    <string>${REPO_DIR}</string>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>${hour}</integer>
        <key>Minute</key>
        <integer>${minute}</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>${REPO_DIR}/logs/${out}</string>
    <key>StandardErrorPath</key>
    <string>${REPO_DIR}/logs/${err}</string>
</dict>
</plist>
PLIST
}

write_plist "local.internapi.weather" "etl.weather" "$WEATHER_HOUR" "$WEATHER_MIN" "launchd_weather.out" "launchd_weather.err"
write_plist "local.internapi.fred" "etl.fred" "$FRED_HOUR" "$FRED_MIN" "launchd_fred.out" "launchd_fred.err"

for label in local.internapi.weather local.internapi.fred; do
    launchctl bootout "gui/$(id -u)/$label" 2>/dev/null || true                     #unload existing jobs, running twice for safety
    launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/$label.plist"    #bootstrap loads the new plist
done

echo "Registered jobs."     