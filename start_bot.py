"""Windows bootstrap. Only the standard library is needed outside .venv."""
import ctypes
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROBE = (
    "import sys; assert sys.prefix != sys.base_prefix; "
    "import cv2, numpy, pytesseract, PIL.Image, packaging.version; "
    "from PySide6 import QtCore, QtGui, QtWidgets, QtWebChannel, QtWebEngineCore, QtWebEngineWidgets"
)


def run(root, python, *args):
    return subprocess.run(
        [str(python), "-I", "-B", "-X", "utf8", *args], cwd=root,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        encoding="utf8", errors="replace", creationflags=subprocess.CREATE_NO_WINDOW,
    )


def require(result, message):
    if result.returncode:
        raise RuntimeError(message + "\n\n" + result.stdout.strip()[-1800:])


def prepare(root, notify=lambda message: None):
    env = root / ".venv"
    python = env / "Scripts" / "python.exe"
    if not python.is_file() or not python.with_name("pythonw.exe").is_file():
        notify("Đang tạo môi trường Python cho TFT Auto Bot…")
        base = Path(sys.base_prefix) / "python.exe"
        require(run(root, base, "-m", "venv", str(env)), "Không tạo được .venv. Kiểm tra quyền ghi thư mục.")
    probe = run(root, python, "-c", PROBE)
    if not probe.returncode:
        return python
    notify("Đang cài thư viện cho TFT Auto Bot. Lần đầu có thể mất vài phút…")
    if run(root, python, "-m", "pip", "--version").returncode:
        require(run(root, python, "-m", "ensurepip", "--upgrade"),
                "Không khởi tạo được pip. Kiểm tra Python 3.11 và thư mục .venv.")
    require(run(root, python, "-m", "pip", "--require-virtualenv", "--disable-pip-version-check", "--no-input",
                "install", "--only-binary=:all:", "--no-user", "-r", str(root / "requirements.txt")),
            "Không cài được thư viện. Kiểm tra mạng và dung lượng ổ đĩa rồi mở lại tool.")
    require(run(root, python, "-c", PROBE), "Đã chạy pip nhưng vẫn không nạp được thư viện.")
    return python


def main():
    check = "--check" in sys.argv
    notice = None

    def notify(message):
        nonlocal notice
        if sys.stdout:
            print(message, flush=True)
        elif notice is None and not check:
            # A separate process keeps the progress window responsive during pip.
            notice = subprocess.Popen(
                [str(Path(sys.base_prefix) / "python.exe"), "-I", "-B", str(Path(__file__).resolve()), "--progress"],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW)

    try:
        for relative in ("gui_tool.py", "requirements.txt", "web/dist/index.html"):
            if not (ROOT / relative).is_file():
                raise RuntimeError("Thiếu " + relative + ". Hãy giữ đầy đủ thư mục tool.")
        python = prepare(ROOT, notify)
        if check:
            require(run(ROOT, python, "-c", "import sys; sys.path.insert(0,'.'); import gui_tool"),
                    "Không nạp được giao diện.")
            notify("OK")
        else:
            subprocess.Popen([str(python.with_name("pythonw.exe")), "-E", "-s", "-B", "gui_tool.py"],
                             cwd=ROOT, creationflags=subprocess.CREATE_NO_WINDOW)
        return 0
    except (OSError, RuntimeError) as exc:
        message = str(exc)
        if sys.stderr:
            print(message, file=sys.stderr)
        if not check:
            ctypes.windll.user32.MessageBoxW(None, message, "TFT Auto Bot", 0x10)
        return 1
    finally:
        if notice:
            notice.stdin.close()


def progress():
    import threading
    import tkinter as tk
    from tkinter import ttk
    root = tk.Tk()
    root.title("TFT Auto Bot")
    root.resizable(False, False)
    ttk.Label(root, text="Đang chuẩn bị thư viện cho TFT Auto Bot…\nLần đầu có thể mất vài phút.",
              padding=20, font=("Segoe UI", 11)).pack()
    bar = ttk.Progressbar(root, mode="indeterminate")
    bar.pack(fill="x", padx=20, pady=(0,20))
    bar.start()
    def wait_for_parent():
        sys.stdin.buffer.read(1)
        root.after(0, root.destroy)
    threading.Thread(target=wait_for_parent, daemon=True).start()
    root.mainloop()


if __name__ == "__main__":
    if "--progress" in sys.argv:
        progress()
    else:
        sys.exit(main())
