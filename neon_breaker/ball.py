"""Ball: reine Logik, keine Zeichnung."""

import math

from neon_breaker.paddle import Paddle
from neon_breaker.settings import LOGICAL_H, LOGICAL_W

MAX_BOUNCE_ANGLE_DEG = 60.0
MIN_VERTICAL_RATIO = 0.25


class Ball:
    def __init__(self) -> None:
        self.x: float = 0.0
        self.y: float = 0.0
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.radius: float = 7.0
        self.speed: float = 420.0
        self.attached: bool = True

    def attach_to(self, paddle: Paddle) -> None:
        """Haftet den Ball mittig auf der Oberkante des Schlägers."""
        self.attached = True
        self.x = paddle.x + paddle.width / 2
        self.y = paddle.y - self.radius

    def launch(self) -> None:
        """Löst den Ball vom Schläger und schießt ihn senkrecht nach oben."""
        self.attached = False
        self.vx = 0.0
        self.vy = -self.speed

    def update(self, dt: float) -> None:
        if self.attached:
            return
        self.x += self.vx * dt
        self.y += self.vy * dt

    def bounce_walls(self) -> bool:
        """Prallt an Wänden und Decke ab. True, wenn der Ball unten verloren ist."""
        if self.x - self.radius < 0:
            self.x = self.radius
            self.vx = abs(self.vx)
        elif self.x + self.radius > LOGICAL_W:
            self.x = LOGICAL_W - self.radius
            self.vx = -abs(self.vx)

        if self.y - self.radius < 0:
            self.y = self.radius
            self.vy = abs(self.vy)

        return self.y - self.radius > LOGICAL_H

    def bounce_paddle(self, paddle: Paddle) -> None:
        """Lenkt den Ball je nach Treffpunkt auf dem Schläger ab (bis ±60° von der Senkrechten)."""
        half = paddle.width / 2
        paddle_center = paddle.x + half
        offset = max(-1.0, min(1.0, (self.x - paddle_center) / half))
        angle = math.radians(offset * MAX_BOUNCE_ANGLE_DEG)

        vx = self.speed * math.sin(angle)
        vy = -self.speed * math.cos(angle)

        # Vertikalen Mindestanteil erzwingen, Geschwindigkeitsbetrag bleibt erhalten.
        if abs(vy) / self.speed < MIN_VERTICAL_RATIO:
            vy = -MIN_VERTICAL_RATIO * self.speed
            horizontal = math.sqrt(max(0.0, self.speed**2 - vy**2))
            vx = math.copysign(horizontal, vx)

        self.vx = vx
        self.vy = vy
        self.y = paddle.y - self.radius
