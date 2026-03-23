"""
Reusable widgets -- matrix grids, result display, chat-style step viewer,
flow layout, and error dialog.
"""

from typing import Optional, List, Dict

import numpy as np
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QFrame, QLayout, QSizePolicy, QGraphicsOpacityEffect, QScrollArea,
    QMessageBox,
)
from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, QRect, QSize, QPoint,
    pyqtSignal,
)

from theme import COLORS
from engine import MatrixEngine


# --- Flow Layout ---
class FlowLayout(QLayout):
    def __init__(self, parent=None, margin=0, h_spacing=6, v_spacing=6):
        super().__init__(parent)
        self._h = h_spacing
        self._v = v_spacing
        self._items: list = []
        self.setContentsMargins(margin, margin, margin, margin)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._do_layout(QRect(0, 0, width, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        m = self.contentsMargins()
        size += QSize(m.left() + m.right(), m.top() + m.bottom())
        return size

    def _do_layout(self, rect, test_only):
        m = self.contentsMargins()
        eff = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x, y, row_h = eff.x(), eff.y(), 0
        for item in self._items:
            w = item.sizeHint()
            nx = x + w.width() + self._h
            if nx - self._h > eff.right() and row_h > 0:
                x = eff.x()
                y += row_h + self._v
                nx = x + w.width() + self._h
                row_h = 0
            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), w))
            x = nx
            row_h = max(row_h, w.height())
        return y + row_h - rect.y() + m.bottom()


# --- Card Frame ---
class CardFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setContentsMargins(10, 10, 10, 10)


# --- Matrix Input Grid ---
class MatrixInputWidget(QWidget):
    matrixChanged = pyqtSignal()

    def __init__(self, label: str = "A", parent=None):
        super().__init__(parent)
        self._label = label
        self._rows = 0
        self._cols = 0
        self._cells: List[List[QLineEdit]] = []

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(3)

        self._title = QLabel(f"Matrix {label}")
        self._title.setObjectName("sectionTitle")
        self._layout.addWidget(self._title)

        # Warning label
        self._warning_label = QLabel("")
        self._warning_label.setWordWrap(True)
        self._warning_label.setStyleSheet(
            f"color: {COLORS['error']}; font-size: 11px; font-weight: 500;"
            f" background: {COLORS['error_bg']}; padding: 6px 8px; border-radius: 4px;"
            f" border: 1px solid {COLORS.get('error_border', '#E84A5F')};"
        )
        self._warning_label.hide()
        self._layout.addWidget(self._warning_label)

        self._grid_container = QWidget()
        self._grid_container.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.MinimumExpanding)
        self._grid_layout = QGridLayout(self._grid_container)
        self._grid_layout.setSpacing(4)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        self._layout.addWidget(self._grid_container)

    def set_size(self, rows: int, cols: int):
        for rc in self._cells:
            for c in rc:
                c.deleteLater()
        self._cells.clear()
        while self._grid_layout.count():
            item = self._grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._rows, self._cols = rows, cols
        if rows == 0 or cols == 0:
            return

        for j in range(cols):
            lbl = QLabel(f"c{j+1}")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; font-weight: 600;")
            self._grid_layout.addWidget(lbl, 0, j + 1)

        for i in range(rows):
            rl = QLabel(f"r{i+1}")
            rl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            rl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; font-weight: 600;")
            self._grid_layout.addWidget(rl, i + 1, 0)

            row_cells: List[QLineEdit] = []
            for j in range(cols):
                cell = QLineEdit()
                cell.setMinimumSize(46, 30)
                cell.setMaximumSize(72, 38)
                cell.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                cell.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cell.setPlaceholderText("0")
                cell.textChanged.connect(self.matrixChanged.emit)
                self._grid_layout.addWidget(cell, i + 1, j + 1)
                row_cells.append(cell)
            self._cells.append(row_cells)

        self._animate_in()

    def get_matrix(self) -> Optional[np.ndarray]:
        if self._rows == 0 or self._cols == 0:
            return None
        try:
            data = []
            for i in range(self._rows):
                row = []
                for j in range(self._cols):
                    txt = self._cells[i][j].text().strip()
                    if txt == "":
                        return None
                    row.append(float(txt))
                data.append(row)
            return np.array(data, dtype=float)
        except ValueError:
            return None

    def is_filled(self) -> bool:
        return self.get_matrix() is not None

    def show_warning(self, message: str):
        """Display a warning message above the input grid."""
        self._warning_label.setText(message)
        self._warning_label.show()

    def hide_warning(self):
        """Hide the warning message."""
        self._warning_label.hide()
        self._warning_label.setText("")

    def set_label(self, label: str):
        self._label = label
        self._title.setText(f"Matrix {label}")

    def _animate_in(self):
        eff = QGraphicsOpacityEffect(self._grid_container)
        self._grid_container.setGraphicsEffect(eff)
        anim = QPropertyAnimation(eff, b"opacity")
        anim.setDuration(250)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        self._fade = anim


# --- Result Display ---
class ResultMatrixWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(4)

        self._title = QLabel("Result")
        self._title.setObjectName("sectionTitle")
        self._layout.addWidget(self._title)

        self._content = QLabel("")
        self._content.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self._content.setWordWrap(True)
        self._set_normal_style()
        self._layout.addWidget(self._content)
        self.hide()

    def show_matrix(self, m: np.ndarray, title: str = "Result"):
        self._set_normal_style()
        self._title.setText(title)
        self._content.setText(MatrixEngine._matrix_str(m))
        self.show()
        self._animate_in()

    def show_scalar(self, value, title: str = "Result"):
        self._set_normal_style()
        self._title.setText(title)
        self._content.setText(f"  {MatrixEngine._fmt(value)}")
        self.show()
        self._animate_in()

    def show_error(self, msg: str):
        self._title.setText("!!  Error")
        self._content.setText(msg)
        self._content.setStyleSheet(
            f"font-family: 'Consolas', 'Courier New', monospace; font-size: 13px;"
            f" color: {COLORS['error']}; background: {COLORS['error_bg']};"
            f" padding: 10px; border-radius: 8px; border: 1px solid {COLORS.get('error_border', '#E84A5F')};"
        )
        self.show()
        self._animate_in()

    def clear(self):
        self._content.setText("")
        self.hide()

    def _set_normal_style(self):
        self._content.setStyleSheet(
            f"font-family: 'Consolas', 'Courier New', monospace; font-size: 13px;"
            f" color: {COLORS['text']}; background: {COLORS['bg_alt']};"
            f" padding: 10px; border-radius: 8px; border: 1px solid {COLORS['border']};"
        )

    def _animate_in(self):
        eff = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(eff)
        anim = QPropertyAnimation(eff, b"opacity")
        anim.setDuration(300)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        self._fade = anim


# --- Chat-Style Step Viewer ---
class StepBubble(QFrame):
    def __init__(self, step: Dict[str, str], parent=None):
        super().__init__(parent)
        stype = step.get("type", "text")
        content = step.get("content", "")

        STYLE_MAP = {
            "title": (
                f"background: {COLORS['accent_bg_solid']}; border: 1px solid {COLORS['accent_hover']};"
                f" border-radius: 8px; padding: 10px 14px;"
            ),
            "text": (
                f"background: {COLORS['surface']}; border: 1px solid {COLORS['border']};"
                f" border-radius: 8px; padding: 10px 14px;"
            ),
            "matrix": (
                f"background: {COLORS['bg_alt']}; border: 1px solid {COLORS['border']};"
                f" border-radius: 8px; padding: 10px 14px;"
                f" font-family: 'Consolas', 'Courier New', monospace;"
            ),
            "calc": (
                f"background: {COLORS['bg_alt']}; border-left: 3px solid {COLORS['accent_hover']};"
                f" border-radius: 4px; padding: 10px 14px;"
                f" font-family: 'Consolas', 'Courier New', monospace;"
            ),
            "result": (
                f"background: {COLORS['accent_bg_solid']}; border: 2px solid {COLORS['accent_hover']};"
                f" border-radius: 8px; padding: 12px 14px;"
                f" font-family: 'Consolas', 'Courier New', monospace;"
            ),
            "error": (
                f"background: {COLORS['error_bg']}; border: 1px solid {COLORS.get('error_border', '#E84A5F')};"
                f" border-radius: 8px; padding: 10px 14px;"
            ),
        }

        style = STYLE_MAP.get(stype, STYLE_MAP["text"])
        self.setStyleSheet(style)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        lbl = QLabel(content)
        lbl.setWordWrap(True)
        lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        if stype == "title":
            lbl.setStyleSheet(f"color: {COLORS['accent']}; font-size: 14px; font-weight: 700; background: transparent; padding: 0;")
        elif stype in ("matrix", "calc"):
            lbl.setStyleSheet(f"color: {COLORS['text']}; font-size: 12px; font-family: 'Consolas', 'Courier New', monospace; background: transparent; padding: 0; line-height: 1.4;")
        elif stype == "result":
            lbl.setStyleSheet(f"color: {COLORS['accent']}; font-size: 13px; font-weight: 600; font-family: 'Consolas', 'Courier New', monospace; background: transparent; padding: 0;")
        elif stype == "error":
            lbl.setStyleSheet(f"color: {COLORS['error']}; font-size: 13px; font-weight: 500; background: transparent; padding: 0;")
        else:
            lbl.setStyleSheet(f"color: {COLORS['text']}; font-size: 13px; background: transparent; padding: 0; line-height: 1.5;")

        lay.addWidget(lbl)


class ChatStepsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(self._scroll)

        self._container = QWidget()
        self._inner = QVBoxLayout(self._container)
        self._inner.setContentsMargins(4, 4, 4, 4)
        self._inner.setSpacing(8)
        
        # Add the placeholder
        self._placeholder = QLabel("Run an operation to see step-by-step explanation...")
        self._placeholder.setWordWrap(True)
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 13px; padding: 40px 20px; background: transparent;")
        self._inner.addWidget(self._placeholder)
        
        # Add the stretch at the very bottom
        self._inner.addStretch()
        self._scroll.setWidget(self._container)

    def set_steps(self, steps: List[Dict[str, str]]):
        # 1. Safely remove old bubbles (Skip the placeholder and the stretch)
        for i in reversed(range(self._inner.count())):
            item = self._inner.itemAt(i)
            if item and item.widget():
                w = item.widget()
                if w != self._placeholder:
                    self._inner.takeAt(i)
                    w.deleteLater()

        # 2. Hide the placeholder
        self._placeholder.hide()

        # 3. Insert new bubbles just before the stretch space at the end
        for step in steps:
            bubble = StepBubble(step)
            self._inner.insertWidget(self._inner.count() - 1, bubble)

        # 4. Scroll back to the top
        self._scroll.verticalScrollBar().setValue(0)

    def clear(self):
        # Safely remove all bubbles (Skip the placeholder and the stretch)
        for i in reversed(range(self._inner.count())):
            item = self._inner.itemAt(i)
            if item and item.widget():
                w = item.widget()
                if w != self._placeholder:
                    self._inner.takeAt(i)
                    w.deleteLater()
                    
        # Bring the placeholder back
        self._placeholder.show()

# --- Error Dialog Utility ---
def show_error_dialog(parent, title: str, message: str):
    """Show a modal error dialog box with the given title and message."""
    dlg = QMessageBox(parent)
    dlg.setWindowTitle(title)
    dlg.setIcon(QMessageBox.Icon.Warning)
    dlg.setText(message)
    dlg.setStandardButtons(QMessageBox.StandardButton.Ok)
    
    # Apply standard app colors to the dialog to keep the theme consistent
    dlg.setStyleSheet(
        f"QMessageBox {{ background-color: {COLORS['bg']}; color: {COLORS['text']}; }}"
        f"QLabel {{ color: {COLORS['text']}; font-size: 13px; }}"
        f"QPushButton {{ background-color: {COLORS['surface']}; color: {COLORS['text']};"
        f" border: 1px solid {COLORS['border']}; border-radius: 4px; padding: 6px 16px; }}"
        f"QPushButton:hover {{ background-color: {COLORS['surface_hover']}; }}"
    )
    
    dlg.exec()