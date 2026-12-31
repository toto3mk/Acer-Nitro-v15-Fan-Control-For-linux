#!/usr/bin/env python3
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox

HELPER = ["sudo", "-n", "/usr/local/bin/nitro-fan"]

PROFILES = [
    ("Auto (Firmware)", "auto", None, "#2e7d32"),
    ("Quiet (45%)", "set", 115, "#1565c0"),
    ("Balanced (65%)", "set", 166, "#0277bd"),
    ("Gaming (85%)", "set", 217, "#ef6c00"),
    ("Max Boost (100%)", "set", 255, "#c62828"),
]

class NitroFanApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nitro AN515-58 Fan Control")
        self.geometry("380x420")
        self.resizable(False, False)
        self.configure(bg="#18181b")

        self.active_label = tk.StringVar(value="Mode: Checking...")
        self.fan1_var = tk.StringVar(value="Fan 1 (CPU): -- RPM")
        self.fan2_var = tk.StringVar(value="Fan 2 (GPU): -- RPM")
        self.pwm_var = tk.IntVar(value=128)

        self._build_ui()
        self.refresh_status()

    def _build_ui(self):
        header = tk.Label(
            self, text="Nitro Fan Profiles", font=("Sans", 15, "bold"),
            fg="#f4f4f5", bg="#18181b"
        )
        header.pack(pady=(16, 4))

        tk.Label(
            self, textvariable=self.active_label, font=("Sans", 10),
            fg="#a1a1aa", bg="#18181b"
        ).pack(pady=(0, 12))

        rpm_frame = tk.Frame(self, bg="#27272a", padx=14, pady=10)
        rpm_frame.pack(fill="x", padx=20, pady=(0, 14))

        tk.Label(
            rpm_frame, textvariable=self.fan1_var, font=("Monospace", 11, "bold"),
            fg="#38bdf8", bg="#27272a", anchor="w"
        ).pack(fill="x")
        tk.Label(
            rpm_frame, textvariable=self.fan2_var, font=("Monospace", 11, "bold"),
            fg="#fb923c", bg="#27272a", anchor="w", pady=2
        ).pack(fill="x")

        for label, action, val, color in PROFILES:
            btn = tk.Button(
                self, text=label, font=("Sans", 10, "bold"),
                fg="white", bg=color, activebackground=color,
                relief="flat", cursor="hand2", pady=7,
                command=lambda a=action, v=val, l=label: self.apply_profile(a, v, l)
            )
            btn.pack(fill="x", padx=20, pady=4)

        slider_frame = tk.Frame(self, bg="#18181b")
        slider_frame.pack(fill="x", padx=20, pady=(12, 4))

        tk.Label(
            slider_frame, text="Custom Speed:", font=("Sans", 9),
            fg="#d4d4d8", bg="#18181b"
        ).pack(side="left")

        self.pct_label = tk.Label(
            slider_frame, text="50%", font=("Sans", 9, "bold"),
            fg="#f4f4f5", bg="#18181b"
        )
        self.pct_label.pack(side="right")

        scale = ttk.Scale(
            self, from_=0, to=255, orient="horizontal",
            variable=self.pwm_var, command=self._on_slide
        )
        scale.pack(fill="x", padx=20)

        tk.Button(
            self, text="Apply Custom Speed", font=("Sans", 9, "bold"),
            fg="#f4f4f5", bg="#3f3f46", relief="flat", cursor="hand2", pady=5,
            command=self.apply_custom
        ).pack(fill="x", padx=20, pady=(6, 14))

    def _on_slide(self, _val):
        pct = round((self.pwm_var.get() / 255) * 100)
        self.pct_label.config(text=f"{pct}%")

    def run_helper(self, *args):
        try:
            res = subprocess.run(
                HELPER + list(args), capture_output=True, text=True, check=True
            )
            return res.stdout.strip()
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Fan Control Error", e.stderr or str(e))
            return None

    def apply_profile(self, action, val, label):
        if action == "auto":
            self.run_helper("auto")
        else:
            self.run_helper("set", str(val))
        self.active_label.set(f"Selected: {label}")
        self.after(400, self.refresh_status)

    def apply_custom(self):
        val = int(self.pwm_var.get())
        pct = round((val / 255) * 100)
        self.apply_profile("set", val, f"Custom ({pct}%)")

    def refresh_status(self):
        out = self.run_helper("status")
        if out:
            data = dict(line.split("=", 1) for line in out.splitlines() if "=" in line)
            self.fan1_var.set(f"Fan 1: {data.get('fan1', '?')} RPM")
            self.fan2_var.set(f"Fan 2: {data.get('fan2', '?')} RPM")
            mode = "Auto" if data.get("mode1") == "2" else f"Manual (PWM {data.get('pwm1')}/255)"
            self.active_label.set(f"Current: {mode}")
        self.after(1500, self.refresh_status)

if __name__ == "__main__":
    app = NitroFanApp()
    app.mainloop()
