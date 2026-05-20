#!/bin/bash
# maintenance.sh - Automated Arch Linux daily cleanup task

echo "=== Starting Daily System Maintenance ==="

# Helper function to send desktop notifications
notify() {
    notify-send -u normal -i system-run "System Maintenance" "$1"
}

# Capture starting disk usage in bytes
START_DF=$(df / --output=used | tail -n 1 | tr -d '[:space:]')

notify "Starting daily cleanup tasks..."

# 1. Vacuum systemd journal logs
echo "Cleaning systemd journal logs..."
sudo journalctl --vacuum-size=100M --vacuum-time=2weeks

# 2. Clean Pacman cache
# paccache is part of pacman-contrib, which is standard on Arch.
# We retain the 2 most recent package versions in case of updates rollback.
if command -v paccache &> /dev/null; then
    echo "Cleaning Pacman package cache (retaining last 2 versions)..."
    sudo paccache -r -k 2
    sudo paccache -rk 1 -u # Remove all uninstalled package versions except the last 1
else
    echo "paccache not found. Cleaning package cache using pacman..."
    sudo pacman -Sc --noconfirm
fi

# 3. Clean user thumbnail caches and old log files
echo "Cleaning user caches..."
find ~/.cache/thumbnails/ -type f -atime +7 -delete 2>/dev/null
find ~/.cache/ -name "*.log" -type f -mtime +14 -delete 2>/dev/null

# Capture ending disk usage in bytes
END_DF=$(df / --output=used | tail -n 1 | tr -d '[:space:]')

# Calculate space saved (convert to MB)
DIFF_KB=$(( START_DF - END_DF ))
DIFF_MB=$(( DIFF_KB / 1024 ))

if [ $DIFF_MB -gt 0 ]; then
    MSG="Cleanup complete. Freed ${DIFF_MB}MB of disk space."
else
    MSG="Cleanup complete. System was already clean."
fi

echo "$MSG"
notify "$MSG"
