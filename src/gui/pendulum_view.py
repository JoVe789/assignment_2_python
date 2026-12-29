import math

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget


class PendulumWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.angle = 0.0
        self.setMinimumHeight(250)

    def set_angle(self, angle):
        self.angle = angle
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pivot_x = self.width() / 2
        pivot_y = self.height() * 0.18
        length = min(self.height() * 0.62, self.width() * 0.38)
        angle_radians = math.radians(self.angle)
        bob_x = pivot_x + length * math.sin(angle_radians)
        bob_y = pivot_y + length * math.cos(angle_radians)

        painter.setPen(QPen(QColor("black"), 2))
        painter.drawEllipse(int(pivot_x - 6), int(pivot_y - 6), 12, 12)
        painter.drawLine(int(pivot_x), int(pivot_y), int(bob_x), int(bob_y))

        painter.setBrush(QColor("steelblue"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(bob_x - 14), int(bob_y - 14), 28, 28)
