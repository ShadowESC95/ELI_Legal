"""The pictures on the pages of the Windows installer, from the program's own icon.

    python packaging/windows/wizard_images.py ICON.png OUTPUT_FOLDER

Without them Inno Setup shows its stock artwork. It takes only 24-bit BMP files; each picture is made
at the size of a normal screen and at twice that, and Inno Setup picks by the screen's scaling.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QImage, QPainter

PAGES = {"large": (164, 314), "small": (55, 58)}


def picture(icon: QImage, width: int, height: int) -> QImage:
    """The icon as wide as the page's picture, on its own background colour."""
    page = QImage(width, height, QImage.Format.Format_RGB888)
    page.fill(icon.pixelColor(0, 0))
    side = min(width, height)
    painter = QPainter(page)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    mark = icon.scaled(side, side, mode=Qt.TransformationMode.SmoothTransformation)
    painter.drawImage(QRect((width - side) // 2, (height - side) // 2, side, side), mark)
    painter.end()
    return page


def main(source: str, output: str) -> int:
    icon = QImage(source)
    if icon.isNull():
        print(f"no picture at {source}", file=sys.stderr)
        return 1
    folder = Path(output)
    folder.mkdir(parents=True, exist_ok=True)
    for name, (width, height) in PAGES.items():
        for scale, suffix in ((1, ""), (2, "_2x")):
            path = folder / f"{name}{suffix}.bmp"
            if not picture(icon, width * scale, height * scale).save(str(path), "BMP"):
                print(f"could not write {path}", file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
