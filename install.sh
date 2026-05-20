#!/bin/bash
# install.sh - Master setup script

echo "Starting deployment..."

# 1. Update system and install base dependencies
sudo pacman -Syu --noconfirm
sudo pacman -S --noconfirm hyprland waybar rofi-wayland kitty stow git jq \
    libnotify networkmanager brightnessctl wireplumber ttf-jetbrains-mono-nerd \
    portaudio python-pip python-virtualenv espeak-ng pacman-contrib alsa-utils

# 2. Install an AUR Helper (paru) if not present
if ! command -v paru &> /dev/null; then
    echo "Installing paru..."
    git clone https://aur.archlinux.org/paru.git /tmp/paru
    cd /tmp/paru
    makepkg -si --noconfirm
    cd -
fi

# 3. Install AUR dependencies (Wallpaper engine, AGS Control Center, Utils)
paru -S --noconfirm swww aylurs-gtk-shell songrec auto-cpufreq libinput-gestures

# 4. Hardware specific configurations
echo "Detecting hardware..."
if lspci | grep -i vga | grep -iq intel; then
    echo "Intel graphics detected. Ensuring mesa drivers..."
    sudo pacman -S --noconfirm mesa vulkan-intel
fi

# Enable power saving services
sudo systemctl enable --now auto-cpufreq

# 5. Stow the dotfiles
echo "Deploying configurations via GNU Stow..."
cd dotfiles || exit
stow -t ~/ .
cd ..

# 6. Make scripts executable
chmod +x ~/.config/waybar/scripts/toggle_waybar.sh
chmod +x ~/.config/voice-assistant/voice_assistant.py
chmod +x ~/.config/voice-assistant/scripts/maintenance.sh

# 7. Setup Python Virtual Environment for Voice Assistant
echo "Configuring Python virtual environment for Voice Assistant..."
VENV_DIR="$HOME/.config/voice-assistant/venv"
python -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install pyaudio SpeechRecognition pyttsx3 requests
deactivate

# 8. Setup and Enable Systemd User Services
echo "Enabling Systemd user services..."
systemctl --user daemon-reload
systemctl --user enable voice-assistant.service
systemctl --user enable --now system-maintenance.timer

echo "Setup complete! Please reboot and select Hyprland from your display manager."

