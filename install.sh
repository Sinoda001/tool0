#!/usr/bin/env bash
# install.sh — install tool0 to /usr/local/bin

set -e

TOOL="tool0"
GUI="tool0_gui.py"
INSTALL_DIR="/usr/local/bin"
GUI_DIR="$HOME/.local/share/tool0"
DESKTOP_DIR="$HOME/Desktop"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check for nmap
if ! command -v nmap &>/dev/null; then
    echo "[!] nmap is not installed."
    echo "    Install it with:"
    echo "      Debian/Ubuntu/Kali:  sudo apt install nmap"
    echo "      Arch:                sudo pacman -S nmap"
    echo "      Fedora/RHEL:         sudo dnf install nmap"
    exit 1
fi

# Check for python3 (needed for GUI)
if ! command -v python3 &>/dev/null; then
    echo "[!] python3 not found — GUI will not be available."
    echo "    Install it with: sudo apt install python3"
fi

# Require root to write to /usr/local/bin
if [[ $EUID -ne 0 ]]; then
    echo "[!] Run with sudo: sudo ./install.sh"
    exit 1
fi

# Install CLI tool
cp "$SCRIPT_DIR/$TOOL" "$INSTALL_DIR/$TOOL"
chmod +x "$INSTALL_DIR/$TOOL"
echo "[+] CLI installed  →  $INSTALL_DIR/$TOOL"

# Install GUI
mkdir -p "$GUI_DIR"
cp "$SCRIPT_DIR/$GUI" "$GUI_DIR/$GUI"
chmod +x "$GUI_DIR/$GUI"
echo "[+] GUI installed  →  $GUI_DIR/$GUI"

# Install desktop shortcut
if [[ -d "$DESKTOP_DIR" ]]; then
    cat > "$DESKTOP_DIR/tool0.desktop" <<EOF
[Desktop Entry]
Version=1.0
Name=tool0
GenericName=Port & Vulnerability Scanner
Comment=Port and vulnerability scanner built on nmap
Exec=python3 "$GUI_DIR/$GUI"
Icon=network-wired
Terminal=false
Type=Application
Categories=Network;Security;
StartupNotify=true
EOF
    chmod +x "$DESKTOP_DIR/tool0.desktop"
    echo "[+] Desktop shortcut  →  $DESKTOP_DIR/tool0.desktop"
fi

echo ""
echo "    Usage:"
echo "      tool0 -h                          show help"
echo "      tool0                             interactive menu"
echo "      tool0 quick <target>              fast port scan"
echo "      tool0 quick web smb <target>      run multiple modes at once"
echo "      python3 $GUI_DIR/$GUI             launch GUI"
echo ""
