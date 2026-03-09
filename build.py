"""
Build script — creates a standalone .exe using PyInstaller.
Includes metadata to help prevent Antivirus false-positives.
"""

import subprocess
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def create_version_info():
    """Generates a version info file to make the EXE look legitimate to Antivirus."""
    version_file_path = os.path.join(SCRIPT_DIR, "file_version_info.txt")
    content = """# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          u'040904B0',
          [StringStruct(u'CompanyName', u'Matrix App Developer'),
          StringStruct(u'FileDescription', u'Matrix Calculator Desktop App'),
          StringStruct(u'FileVersion', u'1.0.0.0'),
          StringStruct(u'InternalName', u'MatrixCalculator'),
          StringStruct(u'LegalCopyright', u'Copyright (c) 2026'),
          StringStruct(u'OriginalFilename', u'MatrixCalculator.exe'),
          StringStruct(u'ProductName', u'Matrix Calculator'),
          StringStruct(u'ProductVersion', u'1.0.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""
    with open(version_file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return version_file_path

def main():
    # Ensure PyInstaller is available
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("Installing PyInstaller …")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # Create the version metadata file
    version_file = create_version_info()

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",                       # single .exe
        "--windowed",                      # no console window
        "--name", "MatrixCalculator",
        "--version-file", version_file,    # <--- Attach metadata here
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
    
    # Clean up the generated text file
    if os.path.exists(version_file):
        os.remove(version_file)

    print()
    print("✅  Done!  Executable is at:")
    print(f"   {os.path.join(SCRIPT_DIR, 'dist', 'MatrixCalculator.exe')}")

if __name__ == "__main__":
    main()