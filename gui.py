import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import os
import sys
import re

class TimelineGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Timeline Engine - GUI")
        self.root.geometry("760x640")

        # --- Input / Output frame ---
        top = tk.Frame(root)
        top.pack(pady=8, fill="x", padx=10)

        tk.Label(top, text="Evidence folder (input):").grid(row=0, column=0, sticky="w")
        self.input_entry = tk.Entry(top, width=60)
        self.input_entry.grid(row=0, column=1, padx=6)
        tk.Button(top, text="Browse", command=self.browse_input).grid(row=0, column=2)

        tk.Label(top, text="Output folder:").grid(row=1, column=0, sticky="w", pady=6)
        self.output_entry = tk.Entry(top, width=60)
        self.output_entry.grid(row=1, column=1, padx=6)
        tk.Button(top, text="Browse", command=self.browse_output).grid(row=1, column=2)

        # --- Time filters ---
        timef = tk.LabelFrame(root, text="Time filters (optional)", padx=8, pady=8)
        timef.pack(fill="x", padx=10, pady=6)

        tk.Label(timef, text="Last (relative):").grid(row=0, column=0, sticky="w")
        self.last_entry = tk.Entry(timef, width=12)
        self.last_entry.grid(row=0, column=1, padx=6)
        tk.Label(timef, text="(e.g. 24h, 7d, 30m)").grid(row=0, column=2, sticky="w")

        tk.Label(timef, text="From (YYYY-MM-DD):").grid(row=1, column=0, sticky="w", pady=6)
        self.from_entry = tk.Entry(timef, width=20)
        self.from_entry.grid(row=1, column=1, padx=6)

        tk.Label(timef, text="To   (YYYY-MM-DD):").grid(row=1, column=2, sticky="w")
        self.to_entry = tk.Entry(timef, width=20)
        self.to_entry.grid(row=1, column=3, padx=6)

        # --- Source checkboxes ---
        srcf = tk.LabelFrame(root, text="Source selection (tick to include only those)", padx=8, pady=8)
        srcf.pack(fill="x", padx=10, pady=6)

        self.only_browser = tk.BooleanVar()
        self.only_chats = tk.BooleanVar()
        self.only_images = tk.BooleanVar()
        self.only_files = tk.BooleanVar()
        self.only_windows = tk.BooleanVar()
        self.only_linux = tk.BooleanVar()

        tk.Checkbutton(srcf, text="Browser", variable=self.only_browser).grid(row=0, column=0, sticky="w", padx=6)
        tk.Checkbutton(srcf, text="Chats", variable=self.only_chats).grid(row=0, column=1, sticky="w", padx=6)
        tk.Checkbutton(srcf, text="Images", variable=self.only_images).grid(row=0, column=2, sticky="w", padx=6)
        tk.Checkbutton(srcf, text="Files", variable=self.only_files).grid(row=1, column=0, sticky="w", padx=6, pady=4)
        tk.Checkbutton(srcf, text="Windows logs", variable=self.only_windows).grid(row=1, column=1, sticky="w", padx=6, pady=4)
        tk.Checkbutton(srcf, text="Linux logs", variable=self.only_linux).grid(row=1, column=2, sticky="w", padx=6, pady=4)

        # --- Run + options frame ---
        runf = tk.Frame(root)
        runf.pack(fill="x", padx=10, pady=6)

        self.run_btn = tk.Button(runf, text="Generate Timeline", bg="#1976D2", fg="white", command=self.run_main)
        self.run_btn.pack(side="left", padx=(0,8))

        self.clear_btn = tk.Button(runf, text="Clear Log", command=self.clear_log)
        self.clear_btn.pack(side="left", padx=(0,8))

        self.open_output_btn = tk.Button(runf, text="Open Output Folder", command=self.open_output_folder)
        self.open_output_btn.pack(side="left")

        # --- Log area ---
        tk.Label(root, text="Run log / Output:").pack(anchor="w", padx=12)
        self.logbox = scrolledtext.ScrolledText(root, height=20, width=92, state="disabled")
        self.logbox.pack(padx=10, pady=(0,10))

        # small helpful tips
        self.log("Tip: fill either 'Last' OR 'From/To' (you can use both but --last will be prioritized if set).")
        self.log("Tip: Leave all checkboxes unchecked to run all extractors (default).")

    def browse_input(self):
        folder = filedialog.askdirectory()
        if folder:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, folder)

    def browse_output(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder)

    def open_output_folder(self):
        path = self.output_entry.get().strip() or "output"
        if not os.path.exists(path):
            messagebox.showinfo("Open output", f"Output folder does not exist: {path}")
            return
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.run(["open", path])
        else:
            subprocess.run(["xdg-open", path])

    def log(self, text):
        self.logbox.config(state="normal")
        self.logbox.insert(tk.END, text + "\n")
        self.logbox.see(tk.END)
        self.logbox.config(state="disabled")

    def clear_log(self):
        self.logbox.config(state="normal")
        self.logbox.delete(1.0, tk.END)
        self.logbox.config(state="disabled")

    def _validate_last(self, s):
        """Allow formats like 24h, 7d, 30m"""
        if not s:
            return True
        return bool(re.fullmatch(r"\d+[hdm]$", s.strip()))

    def run_main(self):
        inp = self.input_entry.get().strip()
        out = self.output_entry.get().strip() or "output"
        last = self.last_entry.get().strip()
        from_d = self.from_entry.get().strip()
        to_d = self.to_entry.get().strip()

        # basic checks
        if not inp or not os.path.isdir(inp):
            messagebox.showerror("Error", "Select a valid input evidence folder.")
            return

        if not self._validate_last(last):
            messagebox.showerror("Error", "Invalid --last value. Use formats like 24h, 7d, 30m")
            return

        # build command using same python interpreter
        cmd = [sys.executable, "main.py", "--input", inp, "--output", out]

        # add time args (priority: --last over --from/--to)
        if last:
            cmd += ["--last", last]
        else:
            if from_d:
                cmd += ["--from", from_d]
            if to_d:
                cmd += ["--to", to_d]

        # source filters
        if self.only_browser.get(): cmd.append("--only-browser")
        if self.only_chats.get(): cmd.append("--only-chats")
        if self.only_images.get(): cmd.append("--only-images")
        if self.only_files.get(): cmd.append("--only-files")
        if self.only_windows.get(): cmd.append("--only-windows")
        if self.only_linux.get(): cmd.append("--only-linux")

        # ensure output folder exists (main.py also does this, but nicer UX to create it here)
        if not os.path.exists(out):
            try:
                os.makedirs(out, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create output folder: {e}")
                return

        self.log(f"Running: {' '.join(cmd)}")
        self.run_btn.config(state="disabled")
        try:
            # run synchronously, capture output
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.stdout:
                self.log(proc.stdout.strip())
            if proc.stderr:
                self.log("[stderr] " + proc.stderr.strip())
            if proc.returncode == 0:
                self.log("[OK] Process finished successfully.")
            else:
                self.log(f"[ERR] Process exited with code {proc.returncode}")
                messagebox.showwarning("Process finished", f"Process ended with exit code {proc.returncode}. See log for details.")
        except Exception as e:
            self.log("[ERROR] " + str(e))
            messagebox.showerror("Execution error", str(e))
        finally:
            self.run_btn.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = TimelineGUI(root)
    root.mainloop()
