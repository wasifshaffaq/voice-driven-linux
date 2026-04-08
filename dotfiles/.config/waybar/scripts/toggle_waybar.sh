#!/bin/bash
STATE_FILE="/tmp/waybar_state"

if [ ! -f "$STATE_FILE" ]; then
    echo "horizontal" > "$STATE_FILE"
fi

CURRENT_STATE=$(cat "$STATE_FILE")
killall waybar

if [ "$1" == "--init" ]; then
    waybar -c ~/.config/waybar/${CURRENT_STATE}/config.jsonc -s ~/.config/waybar/${CURRENT_STATE}/style.css &
    exit 0
fi

if [ "$CURRENT_STATE" == "horizontal" ]; then
    NEW_STATE="vertical"
else
    NEW_STATE="horizontal"
fi

echo "$NEW_STATE" > "$STATE_FILE"
waybar -c ~/.config/waybar/${NEW_STATE}/config.jsonc -s ~/.config/waybar/${NEW_STATE}/style.css &
