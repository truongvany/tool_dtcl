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


def main(args=None):
    args = sys.argv[1:] if args is None else args
    mode = args[0] if args else "--run"
    if mode not in ("--install", "--run", "--check"):
        return 2
    try:
        for relative in ("gui_tool.py", "web/dist/index.html"):
            if not (ROOT / relative).is_file():
                raise RuntimeError("Thiếu " + relative + ". Hãy giữ đầy đủ thư mục tool.")
        if mode == "--install":
            if not (ROOT / "requirements.txt").is_file():
                raise RuntimeError("Thiếu requirements.txt trong thư mục tool.")
            python = prepare(ROOT, lambda message: print(message, flush=True))
        else:
            python = ROOT / ".venv" / "Scripts" / "python.exe"
        gui_python = python.with_name("pythonw.exe")
        if not python.is_file() or not gui_python.is_file():
            raise RuntimeError("Chưa có môi trường Python cho tool.")
        require(run(ROOT, python, "-c", "import sys; sys.path.insert(0,'.'); import gui_tool"),
                "Không nạp được giao diện.")
        if mode == "--run":
            subprocess.Popen([str(gui_python), "-E", "-s", "-B", "gui_tool.py"],
                             cwd=ROOT, creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            print("OK", flush=True)
        return 0
    except (OSError, RuntimeError) as exc:
        message = str(exc)
        if mode != "--install":
            message = "Hãy chạy 01 - Cai thu vien.cmd trong thư mục chay, sau đó mở lại file 02.\n\n" + message
        if sys.stderr:
            print(message, file=sys.stderr)
        if mode == "--run":
            ctypes.windll.user32.MessageBoxW(None, message, "TFT Auto Bot", 0x10)
        return 1


if __name__ == "__main__":
    sys.exit(main())
