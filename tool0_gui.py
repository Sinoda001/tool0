#!/usr/bin/env python3
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox
import subprocess
import threading
import re
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOL_PATH  = os.path.join(SCRIPT_DIR, "tool0")

# ── Ghost animation frames ─────────────────────────────────────────────────────
GHOST_FRAMES = [
    (
        '         .-""""""""""--.\n'
        '        /               \\\n'
        '       /  O         O    \\\n'
        '      |                   |\n'
        '      |     \\______/      |\n'
        '       \\                 /\n'
        "        `-____________-'\n"
        '       /\\  /\\      /\\  /\\\n'
        '      /  \\/  \\    /  \\/  \\\n'
        '     (    (    )  (    )   )\n'
        '      \\  / \\  /    \\  / \\ /\n'
        '       \\/   \\/      \\/   \\/'
    ),
    (
        '         .-""""""""""--.\n'
        '        /               \\\n'
        '       /    O         O  \\\n'
        '      |                   |\n'
        '      |     \\______/      |\n'
        '       \\                 /\n'
        "        `-____________-'\n"
        '        /\\/\\        /\\/\\\n'
        '       /    \\      /    \\\n'
        '      (      )    (      )\n'
        '       \\    /      \\    /\n'
        '        \\/          \\/'
    ),
]

# ── Theme ─────────────────────────────────────────────────────────────────────
BG      = "#0f0f0f"
BG2     = "#1a1a1a"
BG3     = "#242424"
FG      = "#e0e0e0"
RED     = "#ff4444"
CYAN    = "#00cccc"
YELLOW  = "#ffcc00"
GREEN   = "#44ff88"
PURPLE  = "#cc66ff"
BLUE    = "#5599ff"
DIM     = "#555555"
BORDER  = "#2a2a2a"

FONT        = ("Courier New", 10)
FONT_BOLD   = ("Courier New", 10, "bold")
FONT_SMALL  = ("Courier New", 9)
FONT_OUT    = ("Courier New", 10)

ANSI = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

MODES = [
    ("quick",    "Top 1000 ports · fast",          CYAN,   False),
    ("full",     "All 65535 ports · deep",          BLUE,   False),
    ("vuln",     "CVE detection · exploits · auth", RED,    False),
    ("stealth",  "SYN stealth · low noise",         PURPLE, True),
    ("udp",      "Top 200 UDP ports",               YELLOW, True),
    ("discover", "Ping sweep · find hosts",         BLUE,   False),
    ("auto",     "Quick → Vuln auto mode",          RED,    False),
    ("web",      "HTTP/HTTPS enumeration",          CYAN,   False),
    ("smb",      "SMB shares · users · vulns",      FG,     False),
    ("os",       "OS fingerprinting",               GREEN,  True),
]

TIMING_LABELS = {1: "Paranoid", 2: "Polite", 3: "Normal", 4: "Aggressive", 5: "Insane"}


class Tool0GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("tool0 v2.0 — Port & Vulnerability Scanner")
        self.root.configure(bg=BG)
        self.root.geometry("1000x720")
        self.root.minsize(800, 580)

        self.process       = None
        self.running       = False
        self.mode_vars     = {}
        self.ghost_frame_idx = 0

        self._build_ui()
        self.root.after(200, self._animate_ghost)

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()

        main = tk.Frame(self.root, bg=BG, padx=12, pady=8)
        main.pack(fill="both", expand=True)

        left_outer = tk.Frame(main, bg=BG, width=350)
        left_outer.pack(side="left", fill="y", padx=(0, 10))
        left_outer.pack_propagate(False)

        right = tk.Frame(main, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        self._build_controls(left_outer)
        self._build_output(right)
        self._build_statusbar()

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=BG2, pady=6)
        hdr.pack(fill="x")

        # Ghost on the left, title block on the right — saves vertical space
        ghost_col = tk.Frame(hdr, bg=BG2)
        ghost_col.pack(side="left", padx=(20, 10))
        self.ghost_label = tk.Label(ghost_col, text=GHOST_FRAMES[0], bg=BG2, fg=RED,
                                    font=("Courier New", 8), justify="left")
        self.ghost_label.pack()

        title_col = tk.Frame(hdr, bg=BG2)
        title_col.pack(side="left", anchor="center")
        tk.Label(title_col, text="T O O L 0   v 2 . 0",
                 bg=BG2, fg=RED, font=("Courier New", 16, "bold")).pack(anchor="w")
        tk.Label(title_col, text="Port & Vulnerability Scanner",
                 bg=BG2, fg=CYAN, font=("Courier New", 10)).pack(anchor="w", pady=(2, 6))
        tk.Label(title_col,
                 text="[!]  Authorized use only — only scan systems you own\n"
                      "     or have permission to test",
                 bg=BG2, fg=YELLOW, font=("Courier New", 11, "bold"),
                 justify="left").pack(anchor="w")

    def _build_controls(self, parent):
        # Scrollable canvas so controls never get clipped
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0, bd=0)
        vsb = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _on_inner_configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
        inner.bind("<Configure>", _on_inner_configure)

        def _on_canvas_configure(e):
            canvas.itemconfig(win_id, width=e.width)
        canvas.bind("<Configure>", _on_canvas_configure)

        def _on_mousewheel(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        # Build everything into `inner`
        parent = inner

        # ── Target ────────────────────────────────────────────────
        self._section_label(parent, "TARGET")

        self.target_var = tk.StringVar()
        tk.Entry(parent, textvariable=self.target_var,
                 bg=BG3, fg=FG, insertbackground=CYAN,
                 font=FONT, relief="flat", bd=6).pack(fill="x", pady=(0, 2))
        tk.Label(parent, text="IP  ·  subnet /24  ·  range  ·  targets.txt",
                 bg=BG, fg=DIM, font=("Courier New", 8),
                 wraplength=320, justify="left").pack(anchor="w", pady=(0, 4))

        # ── Modes ─────────────────────────────────────────────────
        self._section_label(parent, "MODES  (pick one or more)")

        modes_frame = tk.Frame(parent, bg=BG)
        modes_frame.pack(fill="x", pady=(0, 4))

        for mode, desc, color, needs_root in MODES:
            var = tk.BooleanVar()
            self.mode_vars[mode] = var
            row = tk.Frame(modes_frame, bg=BG)
            row.pack(fill="x", pady=1)
            tk.Checkbutton(row, variable=var,
                           bg=BG, activebackground=BG, selectcolor=BG3,
                           fg=color, activeforeground=color,
                           text=f"  {mode:<10}", font=FONT_BOLD,
                           anchor="w", relief="flat", bd=0).pack(side="left")
            tk.Label(row, text=desc, bg=BG, fg=DIM,
                     font=("Courier New", 8)).pack(side="left")
            if needs_root:
                tk.Label(row, text=" [root]", bg=BG, fg=YELLOW,
                         font=("Courier New", 8, "bold")).pack(side="left")

        # Select all / clear all
        btn_row = tk.Frame(parent, bg=BG)
        btn_row.pack(fill="x", pady=(2, 8))
        tk.Button(btn_row, text="select all", bg=BG3, fg=DIM, font=("Courier New", 8),
                  relief="flat", bd=0, padx=6, pady=2,
                  command=lambda: [v.set(True) for v in self.mode_vars.values()]).pack(side="left")
        tk.Button(btn_row, text="clear all", bg=BG3, fg=DIM, font=("Courier New", 8),
                  relief="flat", bd=0, padx=6, pady=2,
                  command=lambda: [v.set(False) for v in self.mode_vars.values()]).pack(side="left", padx=4)

        # ── Options ───────────────────────────────────────────────
        self._section_label(parent, "OPTIONS")

        opts = tk.Frame(parent, bg=BG)
        opts.pack(fill="x", pady=(0, 8))

        self.ports_var = tk.StringVar()
        ports_row = tk.Frame(opts, bg=BG)
        ports_row.pack(fill="x", pady=2)
        tk.Label(ports_row, text="Ports  ", bg=BG, fg=DIM, font=FONT, width=7, anchor="w").pack(side="left")
        tk.Entry(ports_row, textvariable=self.ports_var,
                 bg=BG3, fg=FG, insertbackground=CYAN,
                 font=FONT, relief="flat", bd=4, width=18).pack(side="left")

        timing_row = tk.Frame(opts, bg=BG)
        timing_row.pack(fill="x", pady=2)
        tk.Label(timing_row, text="Timing ", bg=BG, fg=DIM, font=FONT, width=7, anchor="w").pack(side="left")
        self.timing_var = tk.IntVar(value=3)
        tk.Spinbox(timing_row, from_=1, to=5, textvariable=self.timing_var,
                   bg=BG3, fg=CYAN, buttonbackground=BG3,
                   insertbackground=CYAN, font=FONT, relief="flat", bd=4, width=3,
                   command=self._update_timing_label).pack(side="left")
        self.timing_lbl = tk.Label(timing_row, text="Normal", bg=BG, fg=DIM, font=FONT_SMALL)
        self.timing_lbl.pack(side="left", padx=6)

        outfile_row = tk.Frame(opts, bg=BG)
        outfile_row.pack(fill="x", pady=2)
        tk.Label(outfile_row, text="Save to", bg=BG, fg=DIM, font=FONT, width=7, anchor="w").pack(side="left")
        self.outfile_var = tk.StringVar()
        tk.Entry(outfile_row, textvariable=self.outfile_var,
                 bg=BG3, fg=FG, insertbackground=CYAN,
                 font=FONT, relief="flat", bd=4, width=13).pack(side="left")
        tk.Button(outfile_row, text="…", bg=BG3, fg=CYAN, font=FONT,
                  relief="flat", bd=0, padx=4,
                  command=self._browse_out).pack(side="left", padx=2)

        # ── Buttons ───────────────────────────────────────────────
        btn_frame = tk.Frame(parent, bg=BG)
        btn_frame.pack(fill="x", pady=(10, 0))

        self.run_btn = tk.Button(btn_frame, text="▶   RUN SCAN",
                                  bg=GREEN, fg="#000000",
                                  font=("Courier New", 12, "bold"),
                                  relief="flat", bd=0, pady=8,
                                  command=self.run_scan, cursor="hand2")
        self.run_btn.pack(fill="x", pady=(0, 4))

        self.stop_btn = tk.Button(btn_frame, text="■   STOP",
                                   bg=RED, fg="#000000",
                                   font=("Courier New", 10, "bold"),
                                   relief="flat", bd=0, pady=6,
                                   command=self.stop_scan, state="disabled",
                                   cursor="hand2")
        self.stop_btn.pack(fill="x", pady=(0, 4))

        tk.Button(btn_frame, text="⌫   CLEAR OUTPUT",
                  bg=BG3, fg=DIM, font=FONT_SMALL,
                  relief="flat", bd=0, pady=4,
                  command=self.clear_output, cursor="hand2").pack(fill="x")

    def _build_output(self, parent):
        tk.Label(parent, text="OUTPUT", bg=BG, fg=DIM,
                 font=("Courier New", 9, "bold")).pack(anchor="w")

        self.output = scrolledtext.ScrolledText(
            parent, bg=BG2, fg=FG, font=FONT_OUT,
            insertbackground=CYAN, relief="flat", bd=4,
            wrap="word", state="disabled",
        )
        self.output.pack(fill="both", expand=True)

        self.output.tag_config("red",    foreground=RED)
        self.output.tag_config("green",  foreground=GREEN)
        self.output.tag_config("yellow", foreground=YELLOW)
        self.output.tag_config("cyan",   foreground=CYAN)
        self.output.tag_config("purple", foreground=PURPLE)
        self.output.tag_config("dim",    foreground=DIM)

    def _build_statusbar(self):
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status_var,
                 bg=BG3, fg=DIM, font=("Courier New", 9),
                 anchor="w", padx=10, pady=3).pack(fill="x", side="bottom")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _animate_ghost(self):
        self.ghost_frame_idx = (self.ghost_frame_idx + 1) % len(GHOST_FRAMES)
        self.ghost_label.config(text=GHOST_FRAMES[self.ghost_frame_idx])
        self.root.after(200, self._animate_ghost)

    def _section_label(self, parent, title):
        f = tk.Frame(parent, bg=BG)
        f.pack(fill="x", pady=(10, 4))
        tk.Label(f, text=f"── {title} ", bg=BG, fg=CYAN,
                 font=("Courier New", 8, "bold")).pack(side="left")
        tk.Frame(f, bg=BORDER, height=1).pack(side="left", fill="x", expand=True)

    def _update_timing_label(self):
        self.timing_lbl.config(text=TIMING_LABELS.get(self.timing_var.get(), ""))

    def _browse_out(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if path:
            self.outfile_var.set(path)

    def _append(self, text):
        clean = ANSI.sub("", text)
        self.output.config(state="normal")

        tag = None
        low = clean.lower()
        if any(k in low for k in ["vulnerable", "exploitable", "cve-", "[!!!]"]):
            tag = "red"
        elif any(k in low for k in ["[✔]", "[+]", "scan complete", "open"]):
            tag = "green"
        elif any(k in low for k in ["[*]", "[!]", "phase"]):
            tag = "yellow"
        elif any(k in clean for k in ["──", "┌", "└", "│", "╔", "╚", "║", "╗", "╝"]):
            tag = "cyan"
        elif clean.strip().startswith("cmd:"):
            tag = "dim"

        self.output.insert("end", clean, tag or "")
        self.output.see("end")
        self.output.config(state="disabled")

    # ── Actions ───────────────────────────────────────────────────────────────

    def run_scan(self):
        target = self.target_var.get().strip()
        if not target:
            messagebox.showwarning("No Target", "Enter a target IP, subnet, or hostname.")
            return

        selected = [m for m, v in self.mode_vars.items() if v.get()]
        if not selected:
            messagebox.showwarning("No Mode", "Select at least one scan mode.")
            return

        cmd = ["bash", TOOL_PATH] + selected + [target]

        ports = self.ports_var.get().strip()
        if ports:
            cmd += ["-p", ports]

        cmd += ["-t", str(self.timing_var.get())]

        outfile = self.outfile_var.get().strip()
        if outfile:
            cmd += ["-o", outfile]

        self.clear_output()
        self._append(f"[*] {' '.join(cmd)}\n\n")

        self.run_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.running = True
        self.status_var.set(f"Scanning  {target}  ·  modes: {', '.join(selected)}")

        threading.Thread(target=self._worker, args=(cmd,), daemon=True).start()

    def _worker(self, cmd):
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
            for line in self.process.stdout:
                if not self.running:
                    break
                self.root.after(0, self._append, line)
            self.process.wait()
        except Exception as e:
            self.root.after(0, self._append, f"\n[!] Error: {e}\n")
        finally:
            self.root.after(0, self._done)

    def _done(self):
        self.running = False
        self.process = None
        self.run_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_var.set("Scan finished")
        self._append("\n── done ──\n")

    def stop_scan(self):
        if self.process:
            self.running = False
            self.process.terminate()
            self.status_var.set("Stopped")

    def clear_output(self):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    Tool0GUI(root)
    root.mainloop()
