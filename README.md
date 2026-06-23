# tool0 — Port & Vulnerability Scanner v2.0

```
         .-""""""""""--.
        /               \
       /  O         O    \
      |                   |
      |     \______/      |
       \                 /
        `-____________-'
       /\  /\      /\  /\
      /  \/  \    /  \/  \
     (    (    )  (    )   )
      \  / \  /    \  / \ /
       \/   \/      \/   \/

          T O O L 0   v 2 . 0
     Port & Vulnerability Scanner
```

A command-line network scanner built on top of `nmap`. Scan targets for open ports, detect running services, identify vulnerabilities, and discover live hosts — with a clean, color-coded interface.

> **Legal:** Only scan systems you own or have explicit written permission to test. Unauthorized scanning is illegal in most jurisdictions.

---

## Compatibility

tool0 works on any Linux distro with bash and nmap — which is essentially all of them.

| Distro | Tested | Notes |
|---|---|---|
| Kali Linux | ✅ | Recommended — nmap pre-installed |
| Parrot OS | ✅ | nmap pre-installed |
| Ubuntu / Debian | ✅ | |
| Arch / Manjaro | ✅ | |
| Fedora / RHEL / CentOS | ✅ | |
| macOS | ✅ | Install nmap via Homebrew: `brew install nmap` |
| Windows | ⚠️ | Use WSL (Windows Subsystem for Linux) |

---

## Requirements

- `bash` — pre-installed on every Linux distro
- `nmap` — see install commands below
- `python3` + `tkinter` — only needed for the GUI

### Install nmap

```bash
# Debian / Ubuntu / Kali / Parrot
sudo apt install nmap

# Arch / Manjaro
sudo pacman -S nmap

# Fedora / RHEL / CentOS
sudo dnf install nmap

# macOS (Homebrew)
brew install nmap
```

### Install tkinter (GUI only)

Most distros include tkinter with Python 3. If the GUI fails to open, install it:

```bash
# Debian / Ubuntu / Kali / Parrot
sudo apt install python3-tk

# Arch / Manjaro
sudo pacman -S tk

# Fedora / RHEL / CentOS
sudo dnf install python3-tkinter

# macOS
brew install python-tk
```

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/tool0.git
cd tool0
sudo ./install.sh
```

The installer will:
- Check that nmap is installed (and tell you how to install it if not)
- Copy `tool0` to `/usr/local/bin/` so you can run it from anywhere
- Install the GUI to `~/.local/share/tool0/`
- Create a desktop shortcut

Or install manually:
```bash
sudo cp tool0 /usr/local/bin/tool0
sudo chmod +x /usr/local/bin/tool0
```

---

## GUI

tool0 includes a graphical interface — double-click `tool0` on the desktop, or launch it manually:

```bash
python3 tool0_gui.py
```

The GUI lets you tick one or more scan modes, fill in your target and options, then hit **Run Scan**. Output appears in real time with color coding. Requires Python 3 with tkinter (installed by default on most Linux distros).

---

## Usage

```
tool0 [mode ...] [target] [options]
```

Run a single mode or chain multiple modes together — they run in sequence on the same target:
```bash
tool0 quick web smb 192.168.1.1
```

### Modes

| Mode       | Description                                                        | Root? |
|------------|--------------------------------------------------------------------|-------|
| `quick`    | Top 1000 ports + service detection (OS detection if root)          | No    |
| `full`     | All 65535 ports + scripts + versions (OS detection if root)        | No    |
| `vuln`     | CVE detection, exploit scripts, auth checks                        | No    |
| `stealth`  | SYN stealth scan — low noise + OS detection                        | Yes   |
| `udp`      | Top 200 UDP ports                                                  | Yes   |
| `discover` | Ping sweep — find live hosts on a subnet                           | No    |
| `auto`     | Quick scan → vuln scan on discovered open ports                    | No    |
| `web`      | HTTP/HTTPS enumeration — headers, methods, directories, web CVEs   | No    |
| `smb`      | SMB shares, users, security mode, vuln scripts (EternalBlue, etc.) | No    |
| `os`       | OS fingerprinting via TCP/IP stack analysis                        | Yes   |

### Options

| Flag          | Description                              |
|---------------|------------------------------------------|
| `-p <ports>`  | Custom ports (e.g. `22,80,443` or `1-1024`) |
| `-t <1-5>`    | Timing: 1=slowest/stealthiest, 5=fastest |
| `-o <file>`   | Save a copy of results to a specific path |
| `-h`          | Show help                                |

### Targets

```
192.168.1.1          Single IP
192.168.1.0/24       Subnet (CIDR)
192.168.1.1-50       IP range
targets.txt          File with one IP/host per line
```

---

## Examples

```bash
# Fast scan of a single host
tool0 quick 10.10.10.5

# Full deep scan of a subnet
tool0 full 10.0.0.0/24 -t 4

# Vulnerability scan on specific ports
tool0 vuln 10.10.10.5 -p 80,443,8080

# Find all live hosts on a network
tool0 discover 10.0.0.0/24

# Stealth scan (requires sudo)
sudo tool0 stealth 10.10.10.5 -t 2

# UDP scan (requires sudo)
sudo tool0 udp 10.10.10.5

# Full auto: quick → vuln on open ports
tool0 auto 10.10.10.5

# Web/HTTP enumeration (headers, directories, web CVEs)
tool0 web 10.10.10.5

# SMB enumeration (shares, users, EternalBlue, etc.)
tool0 smb 10.10.10.5

# OS fingerprinting (requires sudo)
sudo tool0 os 10.10.10.5

# Interactive menu — no args needed
tool0

# Run multiple modes on the same target in one command
tool0 quick web smb 10.10.10.5
tool0 quick web os 10.10.10.5 -t 4
sudo tool0 quick smb os 10.10.10.5
```

When running multiple modes, tool0 prints a summary at the end showing every result file — all saved with the same timestamp so they're easy to find together.

---

## Output

Results are saved automatically to `~/tool0_results/`:

```
~/tool0_results/quick_10.10.10.5_20260622_143201.txt   ← human readable
~/tool0_results/quick_10.10.10.5_20260622_143201.xml   ← machine readable
```

The `.xml` files can be imported into Metasploit, Faraday, or parsed with custom scripts.

---

## Typical Workflows

**Basic recon on a single host**
```bash
tool0 quick 10.10.10.5
tool0 vuln 10.10.10.5 -p 22,80,443
```

**Network discovery → targeted scan**
```bash
tool0 discover 10.0.0.0/24
tool0 full 10.0.0.50
tool0 vuln 10.0.0.50
```

**Web app assessment**
```bash
tool0 quick 10.10.10.5        # finds open web ports
tool0 web 10.10.10.5          # enumerates HTTP/HTTPS in depth
tool0 vuln 10.10.10.5 -p 80,443
```

**SMB / Windows target**
```bash
tool0 smb 10.10.10.5          # enumerate shares, users, check EternalBlue
sudo tool0 os 10.10.10.5      # fingerprint the OS
```

**Quiet/stealthy assessment**
```bash
sudo tool0 stealth 10.10.10.5 -t 1
sudo tool0 udp 10.10.10.5
```

**Full recon in one command**
```bash
tool0 quick web smb 10.10.10.5
# runs quick → web → smb back to back, saves all results with the same timestamp
```

**Not sure where to start?**
```bash
tool0                           # launches the interactive menu (supports multi-select)
```

---

## Author

Made by **SINODA** — [github.com/Sinoda001](https://github.com/Sinoda001)

## License

MIT © SINODA
