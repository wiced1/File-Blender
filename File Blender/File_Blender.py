# bleeder_simple.py
"""
Bleeder Simple — safe, simplified bundler.
Updated: generated launcher and spec are placed into `build/` and PyInstaller work files
are stored there. Final single-file executable appears in `dist/`.

LEGITIMATE USE ONLY.
"""
import sys
import os
import base64
import json
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

from PyQt5 import QtWidgets, QtCore

LAUNCHER_TEMPLATE = r'''# Auto-generated launcher (do not edit)
# Embedded files: {files_list}
import base64, tempfile, subprocess, os, sys, shutil, platform
from pathlib import Path

_embedded = {embedded_dict}

def write_embedded(tmpdir):
    written = []
    for name, b64 in _embedded.items():
        out = Path(tmpdir) / name
        out.write_bytes(base64.b64decode(b64))
        try:
            out.chmod(0o700)
        except Exception:
            pass
        written.append(out)
    return written

def open_with_default(path: Path):
    if platform.system() == "Windows":
        os.startfile(str(path))
    elif platform.system() == "Darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])

def main():
    # This launcher extracts embedded files into a temp dir and opens them with the system default app.
    tmpdir = tempfile.mkdtemp(prefix="bundle_")
    try:
        files = write_embedded(tmpdir)
        # Print out tempdir for debugging purposes
        try:
            print("Extracted files to:", tmpdir)
        except Exception:
            pass
        for f in files:
            if f.suffix.lower() == ".py":
                subprocess.Popen([sys.executable, str(f)])
            elif f.suffix.lower() in (".exe", ".bat", ".cmd", ".com"):
                subprocess.Popen([str(f)])
            else:
                open_with_default(f)
    except Exception as e:
        print("Launcher error:", e)

if __name__ == "__main__":
    main()
'''

class BleederSimple(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        # Title: only the program name and github as requested (File not F1LE)
        self.setWindowTitle("╔═[ File Blender ]═╗  github.com/wiced1")
        self.setMinimumSize(560, 260)
        self._build_ui()

        # Hacker-like black & green theme (cosmetic only)
        qss = """
        QWidget {
            background-color: #000000;
            color: #00ff41;
            font-family: "Consolas", "Courier New", monospace;
            font-size: 11px;
        }
        QLineEdit, QPlainTextEdit {
            background-color: #001100;
            color: #00ff41;
            border: 1px solid #003300;
        }
        QPlainTextEdit {
            selection-background-color: #004400;
        }
        QPushButton {
            background-color: #002200;
            color: #00ff41;
            border: 1px solid #004400;
            padding: 4px;
        }
        QPushButton:hover {
            background-color: #003300;
        }
        QLabel {
            color: #00ff41;
        }
        QToolTip {
            background-color: #002200;
            color: #00ff41;
            border: 1px solid #004400;
        }
        """
        self.setStyleSheet(qss)

    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        form = QtWidgets.QFormLayout()

        self.file1_edit = QtWidgets.QLineEdit()
        b1 = QtWidgets.QPushButton("Browse...")
        b1.clicked.connect(lambda: self._browse(self.file1_edit))
        hb1 = QtWidgets.QHBoxLayout()
        hb1.addWidget(self.file1_edit)
        hb1.addWidget(b1)
        form.addRow("File 1:", hb1)

        self.file2_edit = QtWidgets.QLineEdit()
        b2 = QtWidgets.QPushButton("Browse...")
        b2.clicked.connect(lambda: self._browse(self.file2_edit))
        hb2 = QtWidgets.QHBoxLayout()
        hb2.addWidget(self.file2_edit)
        hb2.addWidget(b2)
        form.addRow("File 2:", hb2)

        self.icon_edit = QtWidgets.QLineEdit()
        bi = QtWidgets.QPushButton("Browse .ico (optional)")
        bi.clicked.connect(lambda: self._browse(self.icon_edit, filter="Icons (*.ico);;All Files (*)"))
        hbi = QtWidgets.QHBoxLayout()
        hbi.addWidget(self.icon_edit)
        hbi.addWidget(bi)
        form.addRow("Icon:", hbi)

        self.output_edit = QtWidgets.QLineEdit("launcher.py")
        form.addRow("Output launcher name (base):", self.output_edit)

        layout.addLayout(form)

        self.bleed_btn = QtWidgets.QPushButton("Blend — Create EXE (creates launcher then builds exe)")
        self.bleed_btn.clicked.connect(self.on_bleed)
        layout.addWidget(self.bleed_btn)

        self.log = QtWidgets.QPlainTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

    def _browse(self, line_edit, filter="All Files (*)"):
        fn, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select file", str(Path.cwd()), filter)
        if fn:
            line_edit.setText(fn)

    def append_log(self, *parts):
        self.log.appendPlainText(" ".join(str(p) for p in parts))
        QtWidgets.QApplication.processEvents()

    def on_bleed(self):
        f1 = self.file1_edit.text().strip()
        f2 = self.file2_edit.text().strip()
        icon = self.icon_edit.text().strip()
        out_base = self.output_edit.text().strip() or "launcher"

        if not f1 or not Path(f1).exists():
            self.append_log("Error: File 1 missing or does not exist.")
            return
        if not f2 or not Path(f2).exists():
            self.append_log("Error: File 2 missing or does not exist.")
            return
        if icon and not Path(icon).exists():
            self.append_log("Error: Icon file does not exist.")
            return
        if icon and not icon.lower().endswith(".ico"):
            self.append_log("Warning: Non-.ico icons may fail on Windows with PyInstaller.")

        try:
            # Prepare build and dist dirs
            project_root = Path.cwd()
            build_dir = project_root / "build"
            dist_dir = project_root / "dist"
            build_dir.mkdir(exist_ok=True)
            dist_dir.mkdir(exist_ok=True)

            # Create timestamped launcher file inside build_dir
            stamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
            launcher_name = f"{out_base}_{stamp}.py"
            launcher_path = build_dir / launcher_name

            files = [f1, f2]
            embedded = {}
            for p in files:
                pth = Path(p)
                b64 = base64.b64encode(pth.read_bytes()).decode("ascii")
                embedded[pth.name] = b64
                self.append_log(f"Embedded {pth.name} ({pth.stat().st_size} bytes)")

            embedded_dict_str = json.dumps(embedded, indent=4)
            content = LAUNCHER_TEMPLATE.format(files_list=", ".join([Path(x).name for x in files]),
                                              embedded_dict=embedded_dict_str)

            launcher_path.write_text(content, encoding="utf-8")
            self.append_log("Written generated launcher:", launcher_path.resolve())

            # Now run PyInstaller on that generated launcher, with PyInstaller work/spec files put into build_dir,
            # and final exe placed into dist_dir.
            if shutil.which("pyinstaller") is None:
                self.append_log("PyInstaller not found on PATH. Install with: pip install pyinstaller")
                return

            cmd = [
                "pyinstaller",
                "--onefile",
                "--distpath", str(dist_dir.resolve()),   # where final exe goes
                "--workpath", str((build_dir / "pyinstaller_work").resolve()),  # PyInstaller work folder
                "--specpath", str(build_dir.resolve()),  # where the .spec will be written
                str(launcher_path.resolve())
            ]
            # Add icon if provided
            if icon:
                cmd += ["--icon", str(Path(icon).resolve())]

            self.append_log("Running PyInstaller:", " ".join(cmd))
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            # Stream PyInstaller output to GUI
            try:
                for line in proc.stdout:
                    self.append_log(line.rstrip())
            except Exception:
                pass
            proc.wait()
            if proc.returncode != 0:
                self.append_log("PyInstaller failed with code", proc.returncode)
                return

            # The .spec is placed inside build_dir; launcher .py is also inside build_dir by design.
            spec_path = build_dir / (launcher_path.stem + ".spec")
            if spec_path.exists():
                self.append_log("Spec file placed at:", spec_path.resolve())
            else:
                self.append_log("Warning: spec file not found at expected location:", spec_path)

            exe_name = dist_dir / (launcher_path.stem + (".exe" if os.name == "nt" else ""))
            if exe_name.exists():
                self.append_log("Build succeeded:", exe_name.resolve())
            else:
                self.append_log("Build finished but executable not found in dist/. Check PyInstaller output above.")
        except Exception as e:
            self.append_log("Error during bleed:", e)


def main():
    app = QtWidgets.QApplication(sys.argv)
    w = BleederSimple()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
