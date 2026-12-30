#!/bin/bash
for label in local.internapi.weather local.internapi.fred; do       #Loops through both fred and weather
    launchctl bootout "gui/$(id -u)/$label" 2>/dev/null || true     #Stops & unloads the job
    rm -f "$HOME/Library/LaunchAgents/$label.plist"                 #Deletes the plist file 
done
echo "Unregistered jobs."