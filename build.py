"""
Build script — creates a standalone .exe using PyInstaller.
The resulting executable runs on any Windows machine without Python installed.

Usage:
    python build.py
"""

import subprocess
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    # Ensure PyInstaller is available
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("Installing PyInstaller …")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",                       # single .exe
        "--windowed",                      # no console window
        "--name", "MatrixCalculator",
        "--add-data", f"theme.py{os.pathsep}.",
        "--add-data", f"engine.py{os.pathsep}.",
        "--add-data", f"widgets.py{os.pathsep}.",
        "--add-data", f"main_window.py{os.pathsep}.",
        "--hidden-import", "numpy",
        "--hidden-import", "PyQt6",
        "--hidden-import", "PyQt6.QtWidgets",
        "--hidden-import", "PyQt6.QtCore",
        "--hidden-import", "PyQt6.QtGui",
        "main.py",
    ]

    print("Building standalone executable …")
    print(" ".join(cmd))
    subprocess.check_call(cmd, cwd=SCRIPT_DIR)
    print()
    print("✅  Done!  Executable is at:")
    print(f"   {os.path.join(SCRIPT_DIR, 'dist', 'MatrixCalculator.exe')}")


if __name__ == "__main__":
    main()
