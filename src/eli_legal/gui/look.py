"""ELI's ground, drawn as ELI Creation Station and ELI v3 draw it: near-black, a faint cyan grid, a
cyan glow above and a magenta glow below. The pages are see-through (gui/theme.py), so it is behind
every one of them."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QLineF, QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

from eli_legal.gui import theme


class Backdrop(QWidget):
    GRID = 34

    def paintEvent(self, event: Any) -> None:  # noqa: N802 - Qt's name
        p = QPainter(self)
        r = QRectF(self.rect())
        p.fillRect(r, QColor(theme.INK))
        glows = ((theme.BRAND_A, 0.82, -0.12, 0.75, 20), (theme.BRAND_B, -0.12, 1.12, 0.65, 14))
        for colour, cx, cy, rx, strength in glows:
            g = QRadialGradient(
                QPointF(r.width() * cx, r.height() * cy), max(r.width(), r.height()) * rx
            )
            c0 = QColor(colour)
            c0.setAlpha(strength)
            c1 = QColor(colour)
            c1.setAlpha(0)
            g.setColorAt(0.0, c0)
            g.setColorAt(1.0, c1)
            p.fillRect(r, g)
        p.setPen(QPen(QColor(34, 211, 238, 11), 1))
        lines = [QLineF(x, 0.0, x, r.height()) for x in range(0, int(r.width()) + 1, self.GRID)]
        lines += [QLineF(0.0, y, r.width(), y) for y in range(0, int(r.height()) + 1, self.GRID)]
        p.drawLines(lines)  # the whole grid in one call
        p.end()
