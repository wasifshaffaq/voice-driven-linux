#!/bin/bash
# install.sh - Master setup script

echo "Starting deployment..."

# 1. Update system and install base dependencies
sudo pacman -Syu --noconfirm
sudo pacman -S --noconfirm hyprland waybar rofi-wayland kitty stow git jq \
    libnotify networkmanager brightnessctl wireplumber ttf-jetbrains-mono-nerd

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

# 6. Make scripts executable
chmod +x ~/.config/waybar/scripts/toggle_waybar.sh

echo "Setup complete! Please reboot and select Hyprland from your display manager."
