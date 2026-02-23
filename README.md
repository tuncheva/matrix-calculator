# Matrix Calculator

A professional, modern GUI application for matrix and determinant calculations, built with **PyQt6** and **NumPy**.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![PyQt6](https://img.shields.io/badge/GUI-PyQt6-green) ![NumPy](https://img.shields.io/badge/Math-NumPy-orange)

## Features

### General Operations
| Operation | Description |
|---|---|
| **Matrix Addition** | Element-wise addition of two same-dimension matrices |
| **Matrix Subtraction** | Element-wise subtraction of two same-dimension matrices |
| **Scalar Multiplication** | Multiply every element by a scalar value |
| **Matrix Multiplication** | Dot-product multiplication (A cols must equal B rows) |
| **Transpose** | Flip rows ↔ columns |
| **Rank** | Number of linearly independent rows/columns |

### Square Matrix Operations
| Operation | Description |
|---|---|
| **Determinant** | Scalar value indicating invertibility (2×2, 3×3, and larger) |
| **Minor Matrix** | Matrix of determinants of sub-matrices |
| **Cofactor Matrix** | Signed minor matrix |
| **Inverse** | A⁻¹ such that A·A⁻¹ = I (when det ≠ 0) |

### UI Highlights
- 🎀 Subtle pinkish, professional colour palette
- 📐 Scalable window — works in fullscreen and minimized
- 📖 Side panel with **step-by-step explanations** for every operation
- 🔘 Smart button states — disabled (greyed out) when inputs are incomplete
- ⚠️ Inline error banner explaining **why** an operation can't be performed
- ✨ Subtle fade-in animations
- 🧮 Supports matrices up to 10×10
- 🔄 **FlowLayout** — operation buttons wrap instead of clipping on small windows

## Getting Started

### Requirements
- Python 3.9+
- pip

### Installation
```bash
pip install -r requirements.txt
```

### Run
```bash
python main.py
```

### Build standalone .exe (no Python needed)
```bash
python build.py
```
The executable will be created at `dist/MatrixCalculator.exe`.
It can be copied to **any Windows computer** and run without installing Python.

## Project Structure
```
matrix-calculator/
├── main.py              # Entry point
├── main_window.py       # Main window / UI assembly
├── engine.py            # NumPy computation engine + step explanations
├── widgets.py           # Reusable widgets (matrix grid, result, flow layout)
├── theme.py             # Colour palette, operation info, global stylesheet
├── build.py             # PyInstaller build script → standalone .exe
├── requirements.txt     # Python dependencies
└── README.md            # This file
```
