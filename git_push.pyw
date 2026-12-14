import base64
import os
import struct
import subprocess
import sys
import tempfile
import threading
import traceback
import tkinter as tk
import xml.etree.ElementTree as ET
import zlib
from tkinter import messagebox, ttk

# App icon. Edit freely: the renderer supports rect, circle, line,
# opacity and two-stop vertical linearGradient.
ICON_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <linearGradient id="top"><stop stop-color="#8B7CFF"/><stop stop-color="#3B5BFF"/></linearGradient>
  <rect x="4" y="8" width="56" height="54" rx="15" fill="#1E1A78"/>
  <rect x="4" y="2" width="56" height="54" rx="15" fill="url(#top)"/>
  <rect x="11" y="5" width="42" height="3" rx="1.5" fill="#FFFFFF" opacity="0.35"/>
  <line x1="22" y1="18" x2="22" y2="45" stroke="#FFFFFF" stroke-width="5"/>
  <line x1="22" y1="40" x2="42" y2="29" stroke="#FFFFFF" stroke-width="5"/>
  <line x1="42" y1="29" x2="42" y2="15" stroke="#5CFFC6" stroke-width="5"/>
  <line x1="35" y1="21" x2="42" y2="14" stroke="#5CFFC6" stroke-width="5"/>
  <line x1="49" y1="21" x2="42" y2="14" stroke="#5CFFC6" stroke-width="5"/>
  <circle cx="22" cy="18" r="6" fill="#FFFFFF"/>
  <circle cx="22" cy="45" r="6" fill="#FFFFFF"/>
</svg>
"""

BG, CARD, EDGE, WELL = "#161929", "#222740", "#343B5E", "#0D0F1B"
TEXT, MUTED = "#EEF0FF", "#8D93B8"


def _rgb(color: str):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def render_svg(svg: str, size: int) -> tk.PhotoImage:
    """Rasterize the small SVG subset above into a transparent PhotoImage."""
    root = ET.fromstring(svg.strip())
    scale = float(root.get("viewBox").split()[2]) / size
    grads, shapes = {}, []

    for el in root:
        tag = el.tag.split("}")[-1]
        if tag == "linearGradient":
            grads[el.get("id")] = [_rgb(s.get("stop-color")) for s in el]
            continue
        n = {k: float(v) for k, v in el.attrib.items()
             if k not in ("fill", "stroke")}
        if tag == "rect":
            x, y, w, h, r = (n.get(k, 0) for k in ("x", "y", "width", "height", "rx"))
            box = (x, y, x + w, y + h)

            def hit(px, py, x=x, y=y, w=w, h=h, r=r):
                dx = max(x + r - px, 0, px - (x + w - r))
                dy = max(y + r - py, 0, py - (y + h - r))
                return x <= px <= x + w and y <= py <= y + h and dx * dx + dy * dy <= r * r
        elif tag == "circle":
            cx, cy, r = n["cx"], n["cy"], n["r"]
            box = (cx - r, cy - r, cx + r, cy + r)

            def hit(px, py, cx=cx, cy=cy, r=r):
                return (px - cx) ** 2 + (py - cy) ** 2 <= r * r
        elif tag == "line":
            x1, y1, x2, y2 = n["x1"], n["y1"], n["x2"], n["y2"]
            r = n["stroke-width"] / 2
            box = (min(x1, x2) - r, min(y1, y2) - r, max(x1, x2) + r, max(y1, y2) + r)

            def hit(px, py, x1=x1, y1=y1, dx=x2 - x1, dy=y2 - y1, r=r):
                t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
                return (px - x1 - t * dx) ** 2 + (py - y1 - t * dy) ** 2 <= r * r
        else:
            continue
        paint = el.get("stroke") or el.get("fill")
        colors = grads[paint[5:-1]] if paint.startswith("url(") else [_rgb(paint)] * 2
        shapes.append((hit, box, colors, n.get("opacity", 1.0)))

    ss = 3
    raw = bytearray()
    for iy in range(size):
        raw.append(0)  # PNG filter byte
        for ix in range(size):
            total = [0.0, 0.0, 0.0, 0.0]
            for sy in range(ss):
                for sx in range(ss):
                    px = (ix + (sx + 0.5) / ss) * scale
                    py = (iy + (sy + 0.5) / ss) * scale
                    r = g = b = a = 0.0
                    for hit, (bx1, by1, bx2, by2), (c1, c2), op in shapes:
                        if bx1 <= px <= bx2 and by1 <= py <= by2 and hit(px, py):
                            t = (py - by1) / (by2 - by1)
                            r, g, b = (
                                (c1[i] + (c2[i] - c1[i]) * t) * op + old * (1 - op)
                                for i, old in enumerate((r, g, b)))
                            a = op + a * (1 - op)
                    for i, v in enumerate((r, g, b, a)):
                        total[i] += v
            alpha = total[3] / (ss * ss)
            for i in range(3):
                raw.append(min(255, round(total[i] / total[3])) if total[3] else 0)
            raw.append(round(alpha * 255))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw)))
           + chunk(b"IEND", b""))
    return tk.PhotoImage(data=base64.b64encode(png))


class GitPushModal:
    W, H = 500, 436

    def __init__(self, root: tk.Tk, repo_dir: str):
        self.root = root
        self.repo_dir = repo_dir
        self.is_running = False
        self.s = max(1.0, root.winfo_fpixels("1i") / 96)
        self.buttons = {}
        self.steps = {}

        root.title("Git Push")
        root.configure(bg=BG)
        root.resizable(False, False)
        root.attributes("-topmost", True)
        w, h = self.px(self.W), self.px(self.H)
        x = max(0, (root.winfo_screenwidth() - w) // 2)
        y = max(0, (root.winfo_screenheight() - h) // 2)
        root.geometry(f"{w}x{h}+{x}+{y}")

        self.icon_big = render_svg(ICON_SVG, 64)
        self.icon_head = render_svg(ICON_SVG, self.px(52))
        root.iconphoto(True, self.icon_big)

        self._build_ui()

        self.msg_entry.bind("<Return>", self._on_enter_key)
        root.bind("<Escape>", lambda _e: self._on_close())
        root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.msg_entry.focus_set()

    # ---------- drawing helpers ----------
    def px(self, v: float) -> int:
        return round(v * self.s)

    def font(self, size: int, weight: str = "normal", family: str = "Segoe UI"):
        return (family, -self.px(size), weight)

    def round_rect(self, x1, y1, x2, y2, r, fill, **kw):
        x1, y1, x2, y2, r = (v * self.s for v in (x1, y1, x2, y2, r))
        pts = (x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
               x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
               x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
               x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1)
        return self.cv.create_polygon(pts, smooth=True, fill=fill, outline="", **kw)

    def text(self, x, y, value, size=13, color=TEXT, weight="normal", anchor="w", **kw):
        return self.cv.create_text(self.px(x), self.px(y), text=value, fill=color,
                                   anchor=anchor, font=self.font(size, weight), **kw)

    def raised(self, x1, y1, x2, y2, r=14):
        self.round_rect(x1 + 2, y1 + 7, x2 + 2, y2 + 7, r, "#0E101C")
        self.round_rect(x1, y1 + 3, x2, y2 + 3, r, "#10121F")
        self.round_rect(x1, y1, x2, y2, r, EDGE)  # lit top edge
        self.round_rect(x1, y1 + 2, x2, y2, r, CARD)

    def button(self, name, box, label, face, side, hover, command):
        x1, y1, x2, y2 = box
        tag, top = f"btn_{name}", f"top_{name}"
        self.round_rect(x1, y1 + 6, x2, y2 + 6, 11, "#0E101C", tags=tag)
        self.round_rect(x1, y1 + 5, x2, y2 + 5, 11, side, tags=tag)
        face_id = self.round_rect(x1, y1, x2, y2, 11, face, tags=(tag, top))
        label_id = self.text((x1 + x2) / 2, (y1 + y2) / 2, label, 13, "#FFFFFF",
                             "bold", "center", tags=(tag, top))
        b = {"face": face_id, "label": label_id, "color": face, "enabled": True, "down": False}
        self.buttons[name] = b

        def press(_e):
            if b["enabled"]:
                b["down"] = True
                self.cv.move(top, 0, self.px(4))

        def release(e):
            if not b["down"]:
                return
            b["down"] = False
            self.cv.move(top, 0, -self.px(4))
            if (self.px(x1) <= e.x <= self.px(x2)
                    and self.px(y1) <= e.y <= self.px(y2 + 6)):
                command()

        def paint(color, cursor):
            if b["enabled"]:
                self.cv.itemconfig(face_id, fill=color)
                self.cv.config(cursor=cursor)

        self.cv.tag_bind(tag, "<ButtonPress-1>", press)
        self.cv.tag_bind(tag, "<ButtonRelease-1>", release)
        self.cv.tag_bind(tag, "<Enter>", lambda _e: paint(hover, "hand2"))
        self.cv.tag_bind(tag, "<Leave>", lambda _e: paint(face, ""))

    def enable(self, name, enabled: bool):
        b = self.buttons[name]
        b["enabled"] = enabled
        self.cv.itemconfig(b["face"], fill=b["color"] if enabled else "#454B6B")
        self.cv.itemconfig(b["label"], fill="#FFFFFF" if enabled else MUTED)
        self.cv.config(cursor="")

    # ---------- layout ----------
    def _build_ui(self):
        self.cv = tk.Canvas(self.root, width=self.px(self.W), height=self.px(self.H),
                            bg=BG, highlightthickness=0)
        self.cv.pack()

        self.cv.create_image(self.px(18), self.px(16), image=self.icon_head, anchor="nw")
        self.text(82, 33, "Git Push", 21, weight="bold")
        self.text(83, 56, os.path.basename(self.repo_dir) or self.repo_dir, 12, MUTED)

        self.round_rect(346, 28, 482, 58, 15, WELL)
        self.led_glow = self.cv.create_oval(*map(self.px, (357, 36, 371, 50)), outline="")
        self.led = self.cv.create_oval(*map(self.px, (360, 39, 368, 47)), outline="")
        self.status_id = self.text(424, 43, "", 11, weight="bold", anchor="center")

        self.raised(18, 84, 482, 190)
        self.text(36, 106, "Commit message", 12, MUTED)
        self.input_ring = self.round_rect(34, 120, 350, 166, 11, EDGE)
        self.round_rect(36, 122, 348, 164, 10, WELL)
        self.msg_entry = tk.Entry(
            self.cv, font=self.font(13), bg=WELL, fg=TEXT, insertbackground=TEXT,
            disabledbackground=WELL, disabledforeground=MUTED,
            relief="flat", bd=0, highlightthickness=0)
        self.cv.create_window(self.px(46), self.px(143), window=self.msg_entry,
                              anchor="w", width=self.px(292), height=self.px(30))
        self.msg_entry.bind("<FocusIn>", lambda _e: self.cv.itemconfig(self.input_ring, fill="#7C8CFF"))
        self.msg_entry.bind("<FocusOut>", lambda _e: self.cv.itemconfig(self.input_ring, fill=EDGE))
        self.button("push", (364, 121, 464, 161), "Push", "#5567FF", "#2A329E",
                    "#6B7BFF", self.start_push)

        # Pipeline: one key per git command, joined by a rail
        self.cv.create_line(self.px(90), self.px(221), self.px(410), self.px(221),
                            fill=EDGE, width=self.px(4))
        for i, (key, label) in enumerate((("add", "Stage"), ("commit", "Commit"), ("push", "Push"))):
            x = 18 + i * 166
            side = self.round_rect(x, 209, x + 132, 242, 10, "#10121F")
            face = self.round_rect(x, 205, x + 132, 237, 10, CARD)
            word = self.text(x + 66, 221, label, 12, MUTED, "bold", "center")
            self.steps[key] = (side, face, word)

        # Recessed terminal
        self.round_rect(18, 256, 482, 384, 14, EDGE)
        self.round_rect(18, 254, 482, 382, 14, "#090A13")
        self.round_rect(20, 257, 480, 382, 13, WELL)
        frame = tk.Frame(self.cv, bg=WELL)
        self.log_box = tk.Text(
            frame, font=self.font(12, family="Consolas"), bg=WELL, fg="#C9CDEA",
            relief="flat", bd=0, highlightthickness=0, state="disabled", wrap="word")
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.layout("Log.Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {
            "sticky": "ns", "children": [("Vertical.Scrollbar.thumb", {"expand": "1"})]})])
        style.configure("Log.Vertical.TScrollbar", troughcolor=WELL, background=EDGE,
                        bordercolor=WELL, lightcolor=EDGE, darkcolor=EDGE, width=self.px(8))
        bar = ttk.Scrollbar(frame, style="Log.Vertical.TScrollbar", command=self.log_box.yview)
        self.log_box.config(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.log_box.pack(side="left", fill="both", expand=True)
        self.cv.create_window(self.px(32), self.px(266), window=frame, anchor="nw",
                              width=self.px(440), height=self.px(108))
        for tag, color in (("cmd", "#8EA2FF"), ("ok", "#5CFFC6"), ("err", "#FF8095")):
            self.log_box.tag_config(tag, foreground=color)

        path = self.repo_dir if len(self.repo_dir) <= 50 else "..." + self.repo_dir[-47:]
        self.text(22, 410, path, 11, MUTED)
        self.button("close", (392, 395, 482, 421), "Close", "#3B4266", "#1F2339",
                    "#49517C", self._on_close)

        self.set_status("Ready", MUTED)

    # ---------- state ----------
    def set_status(self, text: str, color: str):
        glow = {MUTED: "#2A2F4A", "#FFD166": "#57481F",
                "#5CFFC6": "#175242", "#FF8095": "#572633"}[color]
        self.cv.itemconfig(self.led, fill=color)
        self.cv.itemconfig(self.led_glow, fill=glow)
        self.cv.itemconfig(self.status_id, text=text, fill=color)

    def set_step(self, key: str, state: str):
        face, side, word = {
            "idle": (CARD, "#10121F", MUTED),
            "run": ("#FFD166", "#8A6A18", "#231A00"),
            "ok": ("#2FD6A0", "#12785A", "#032A1E"),
            "err": ("#FF6B81", "#93283A", "#2D030A"),
        }[state]
        side_id, face_id, word_id = self.steps[key]
        self.cv.itemconfig(side_id, fill=side)
        self.cv.itemconfig(face_id, fill=face)
        self.cv.itemconfig(word_id, fill=word)

    def append_log(self, text: str, tag: str | None = None):
        self.log_box.config(state="normal")
        self.log_box.insert("end", text, (tag,) if tag else ())
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def clear_log(self):
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")

    def _set_busy(self, busy: bool):
        self.is_running = busy
        self.msg_entry.config(state="disabled" if busy else "normal")
        self.enable("push", not busy)
        self.enable("close", not busy)

    def _on_enter_key(self, _event):
        self.start_push()
        return "break"

    def _on_close(self):
        if self.is_running:
            self.append_log("\nPush in progress. Wait before closing.\n", "err")
            return
        self.root.destroy()

    # ---------- git ----------
    def start_push(self):
        if self.is_running:
            return
        comment = self.msg_entry.get().strip()
        self.clear_log()
        for key in self.steps:
            self.set_step(key, "idle")
        if not comment:
            self.set_status("Message needed", "#FF8095")
            self.append_log("Enter a commit message, then press Push.\n", "err")
            self.msg_entry.focus_set()
            return
        self._set_busy(True)
        self.set_status("Pushing", "#FFD166")
        threading.Thread(target=self._run_pipeline, args=(comment,), daemon=True).start()

    def _run_cmd(self, args: list[str]) -> int:
        self.root.after(0, self.append_log, f"$ {' '.join(args)}\n", "cmd")
        env = os.environ.copy()
        env["GIT_TERMINAL_PROMPT"] = "0"
        try:
            proc = subprocess.Popen(
                args, cwd=self.repo_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", bufsize=1, env=env,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            for line in proc.stdout:
                self.root.after(0, self.append_log, line)
            return proc.wait()
        except OSError as exc:
            self.root.after(0, self.append_log, f"Could not run git: {exc}\n", "err")
            return -1

    def _run_pipeline(self, comment: str):
        for cmd in (["git", "add", "."], ["git", "commit", "-m", comment], ["git", "push"]):
            step = cmd[1]
            self.root.after(0, self.set_step, step, "run")
            code = self._run_cmd(cmd)
            if code != 0:
                self.root.after(0, self._on_fail, step, code)
                return
            self.root.after(0, self.set_step, step, "ok")
        self.root.after(0, self._on_complete)

    def _on_complete(self):
        self._set_busy(False)
        self.msg_entry.delete(0, "end")
        self.set_status("Pushed", "#5CFFC6")
        self.append_log("\nPush complete.\n", "ok")
        self.msg_entry.focus_set()

    def _on_fail(self, step: str, code: int):
        self._set_busy(False)
        self.set_step(step, "err")
        self.set_status("Failed", "#FF8095")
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


def report_crash() -> None:
    """Save the traceback to a log file and show it (pythonw has no console)."""
    details = traceback.format_exc()
    log = os.path.join(tempfile.gettempdir(), "git_push_error.log")
    try:
        with open(log, "w", encoding="utf-8") as f:
            f.write(f"Python {sys.version}\n{details}")
    except OSError:
        pass
    messagebox.showerror("Git Push Error", f"{details[-1500:]}\nSaved to: {log}")


def main():
    try:
        root = tk.Tk()
        root.report_callback_exception = lambda *_: report_crash()
        GitPushModal(root, resolve_repo_dir())
        root.mainloop()
    except Exception:
        report_crash()


if __name__ == "__main__":
    main()
