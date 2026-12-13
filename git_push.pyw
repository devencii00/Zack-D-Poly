import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext


class GitPushModal:
    def __init__(self, root: tk.Tk, repo_dir: str):
        self.root = root
        self.repo_dir = repo_dir
        self.is_running = False

        self.root.title("Git Push")
        self.root.geometry("460x265")
        self.root.resizable(False, False)
        self.root.configure(bg="#111111")
        self.root.attributes("-topmost", True)

        self._build_ui()
        self._center_window()
        self.msg_entry.focus_set()

        self.msg_entry.bind("<Return>", self._on_enter_key)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _center_window(self):
        self.root.update_idletasks()
        w = 460
        h = 265
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(0, (sw // 2) - (w // 2))
        y = max(0, (sh // 2) - (h // 2))
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        pad = 12

        # Top prompt + status
        top = tk.Frame(self.root, bg="#111111")
        top.pack(fill="x", padx=pad, pady=(12, 6))

        tk.Label(
            top,
            text="Push comment:",
            font=("Segoe UI", 11, "bold"),
            fg="#F3F4F6",
            bg="#111111",
        ).pack(side="left")

        self.status_lbl = tk.Label(
            top,
            text="READY",
            font=("Segoe UI", 9, "bold"),
            fg="#9CA3AF",
            bg="#1F2937",
            padx=8,
            pady=2,
        )
        self.status_lbl.pack(side="right")

        # Input + Push button
        row = tk.Frame(self.root, bg="#111111")
        row.pack(fill="x", padx=pad, pady=(0, 8))

        self.msg_entry = tk.Entry(
            row,
            font=("Segoe UI", 10),
            bg="#1A1A1A",
            fg="#FFFFFF",
            insertbackground="#FFFFFF",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#333333",
            highlightcolor="#60A5FA",
        )
        self.msg_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))

        self.push_btn = tk.Button(
            row,
            text="Push",
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=5,
            command=self.start_push,
        )
        self.push_btn.pack(side="right")

        # Fixed-dimension scrollable progress box (does not resize modal)
        log_frame = tk.Frame(self.root, width=436, height=130, bg="#0A0A0A")
        log_frame.pack(padx=pad, pady=(0, 8))
        log_frame.pack_propagate(False)

        self.log_box = scrolledtext.ScrolledText(
            log_frame,
            font=("Consolas", 10),
            bg="#0A0A0A",
            fg="#E5E7EB",
            insertbackground="#E5E7EB",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#262626",
            state="disabled",
            wrap="word",
        )
        self.log_box.pack(fill="both", expand=True)

        self.log_box.tag_config("cmd", foreground="#60A5FA")
        self.log_box.tag_config("ok", foreground="#34D399")
        self.log_box.tag_config("err", foreground="#F87171")

        # Footer with repo name and Close button
        bottom = tk.Frame(self.root, bg="#111111")
        bottom.pack(fill="x", padx=pad, pady=(0, 10))

        folder_name = os.path.basename(self.repo_dir) or self.repo_dir
        tk.Label(
            bottom,
            text=folder_name,
            font=("Segoe UI", 9),
            fg="#6B7280",
            bg="#111111",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

        self.close_btn = tk.Button(
            bottom,
            text="Close",
            font=("Segoe UI", 9),
            bg="#262626",
            fg="#E5E7EB",
            activebackground="#374151",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=3,
            command=self._on_close,
        )
        self.close_btn.pack(side="right")

    def _on_enter_key(self, _event):
        if not self.is_running:
            self.start_push()
        return "break"

    def _on_close(self):
        if self.is_running:
            self.append_log("\nPush in progress. Wait before closing.\n", "err")
            return
        self.root.destroy()

    def set_status(self, text: str, fg: str, bg: str):
        self.status_lbl.config(text=text, fg=fg, bg=bg)

    def append_log(self, text: str, tag: str | None = None):
        self.log_box.config(state="normal")
        if tag:
            self.log_box.insert("end", text, tag)
        else:
            self.log_box.insert("end", text)
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def clear_log(self):
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

    def start_push(self):
        if self.is_running:
            return

        comment = self.msg_entry.get().strip()
        if not comment:
            self.clear_log()
            self.set_status("EMPTY", "#FCA5A5", "#450A0A")
            self.append_log("Enter a push comment first.\n", "err")
            self.msg_entry.focus_set()
            return

        self.is_running = True
        self.msg_entry.config(state="disabled")
        self.push_btn.config(state="disabled")
        self.close_btn.config(state="disabled")
        self.clear_log()
        self.set_status("PUSHING", "#FDE047", "#422006")

        threading.Thread(target=self._run_pipeline, args=(comment,), daemon=True).start()

    def _run_cmd(self, args: list[str]) -> int:
        self.root.after(0, self.append_log, f"$ {' '.join(args)}\n", "cmd")

        creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        env = os.environ.copy()
        env["GIT_TERMINAL_PROMPT"] = "0"

        proc = subprocess.Popen(
            args,
            cwd=self.repo_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            creationflags=creationflags,
            env=env,
        )

        assert proc.stdout is not None
        for line in proc.stdout:
            self.root.after(0, self.append_log, line)

        proc.wait()
        return proc.returncode

    def _run_pipeline(self, comment: str):
        commands = [
            ["git", "add", "."],
            ["git", "commit", "-m", comment],
            ["git", "push"],
        ]

        for cmd in commands:
            code = self._run_cmd(cmd)
            if code != 0:
                self.root.after(0, self._on_fail, cmd[1], code)
                return

        self.root.after(0, self._on_complete)

    def _on_complete(self):
        self.is_running = False
        self.push_btn.config(state="normal")
        self.close_btn.config(state="normal")
        self.set_status("PUSH COMPLETE", "#6EE7B7", "#064E3B")
        self.append_log("\nPUSH COMPLETE\n", "ok")
        self.close_btn.focus_set()

    def _on_fail(self, step: str, code: int):
        self.is_running = False
        self.msg_entry.config(state="normal")
        self.push_btn.config(state="normal")
        self.close_btn.config(state="normal")
        self.set_status("FAILED", "#FCA5A5", "#450A0A")
        self.append_log(f"\ngit {step} failed (exit code {code}).\n", "err")
        self.msg_entry.focus_set()


def resolve_repo_dir() -> str:
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        return os.path.abspath(sys.argv[1])
    cwd = os.getcwd()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(os.path.join(cwd, ".git")) and os.path.exists(os.path.join(script_dir, ".git")):
        return script_dir
    return cwd


def main():
    try:
        repo_dir = resolve_repo_dir()
        root = tk.Tk()
        GitPushModal(root, repo_dir)
        root.mainloop()
    except Exception as exc:
        err_root = tk.Tk()
        err_root.withdraw()
        messagebox.showerror("Git Push Error", f"{type(exc).__name__}: {exc}")
        err_root.destroy()


if __name__ == "__main__":
    main()