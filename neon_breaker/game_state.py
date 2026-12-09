"""Spielzustand: Leben, Punkte, Kollisionen, Levelwechsel. Reine Logik, keine Zeichnung."""

import math
import random

from neon_breaker.ball import Ball
from neon_breaker.boss import Boss, Projectile
from neon_breaker.bricks import BRICK_H, BRICK_W, Brick
from neon_breaker.laser import Laser
from neon_breaker.levels import load_level
from neon_breaker import powerups
from neon_breaker.paddle import Paddle
from neon_breaker.powerups import PowerUp
from neon_breaker.settings import LOGICAL_H

POINTS: dict[str, int] = {"normal": 10, "tough": 20, "gold": 50, "explosive": 30, "ring": 40}
BOSS_LEVEL = 10
CORE_HIT_POINTS = 100
CORE_DEFEAT_POINTS = 1000
MAX_STEP_PX = 6.0
LASER_COOLDOWN = 0.4


BASE_BALL_SPEED = 420.0
SPEED_RAMP_START = 5
SPEED_RAMP_FACTOR = 1.15


def ball_speed_for_level(level: int) -> float:
    """Ballgeschwindigkeit je Level: 420 bis Level 5, danach × 1.15 je Level."""
    if level <= SPEED_RAMP_START:
        return BASE_BALL_SPEED
    return BASE_BALL_SPEED * SPEED_RAMP_FACTOR ** (level - SPEED_RAMP_START)


class GameState:
    def __init__(self, level: int = 1, seed: int | None = None) -> None:
        self.rng: random.Random = random.Random(seed)
        self.level: int = level
        self.lives: int = 3
        self.score: int = 0
        self.status: str = "playing"
        self.paddle: Paddle = Paddle()
        self.boss: Boss | None = None
        self.projectiles: list[Projectile] = []
        self.bricks: list[Brick] = []
        self._setup_level()
        self.balls: list[Ball] = [self._new_ball()]
        self.events: list[tuple[str, float, float]] = []
        self.powerups: list[PowerUp] = []
        self.timers: dict[str, float] = {}
        self.lasers: list[Laser] = []
        self.laser_cooldown: float = 0.0

    @classmethod
    def new(cls, level: int = 1, seed: int | None = None) -> "GameState":
        return cls(level, seed)

    def _setup_level(self) -> None:
        if self.level == BOSS_LEVEL:
            self.boss = Boss()
            self.bricks = []
        else:
            self.boss = None
            self.bricks = load_level(self.level)

    def _new_ball(self) -> Ball:
        ball = Ball()
        ball.speed = ball_speed_for_level(self.level)
        ball.attach_to(self.paddle)
        return ball

    def launch(self) -> None:
        if self.status != "playing":
            return
        for ball in self.balls:
            if ball.attached:
                ball.launch()

    def next_level(self) -> None:
        self.level += 1
        self._setup_level()
        self._clear_effects()
        self.balls = [self._new_ball()]
        self.status = "playing"

    def step(self, dt: float) -> None:
        self.events = []
        if self.status != "playing":
            return

        self.step_timers(dt)
        self.laser_cooldown = max(0.0, self.laser_cooldown - dt)
        self._step_lasers(dt)
        if self.status != "playing":
            return

        for ball in list(self.balls):
            if ball.attached:
                ball.attach_to(self.paddle)
                continue
            if self._step_ball(ball, dt):
                self.balls.remove(ball)

        if self.status != "playing":
            return  # z. B. Boss-Sieg: kein Powerup/Projektil darf ihn mehr kippen
        self._step_powerups(dt)
        self._step_boss(dt)

        if self.status != "playing":
            return
        if self.boss is None and not self.bricks:
            self.status = "level_cleared"
        elif not self.balls:
            self._lose_life()

    # --- Power-ups --------------------------------------------------------

    def apply_powerup(self, kind: str) -> None:
        if kind == "wide":
            self.paddle.widen(1.5)
            self.timers["wide"] = powerups.DURATION
        elif kind == "multiball":
            self._multiball()
        elif kind == "slow":
            self.timers["slow"] = powerups.DURATION
            self._set_ball_speed(ball_speed_for_level(self.level) * 0.5)
        elif kind == "life":
            self.lives += 1
        elif kind == "laser":
            self.timers["laser"] = powerups.DURATION

    def fire_lasers(self) -> None:
        if (
            self.timers.get("laser", 0) <= 0
            or self.status != "playing"
            or self.laser_cooldown > 0
        ):
            return
        y = float(self.paddle.y)
        self.lasers.append(Laser(self.paddle.x + 8, y))
        self.lasers.append(Laser(self.paddle.x + self.paddle.width - 8, y))
        self.laser_cooldown = LASER_COOLDOWN
        self.events.append(("laser", self.paddle.x + self.paddle.width / 2, y))

    def _step_lasers(self, dt: float) -> None:
        for laser in list(self.lasers):
            laser.update(dt)
            if laser.rect().bottom < 0:
                self.lasers.remove(laser)
                continue
            lrect = laser.rect()
            for brick in self._targets():
                if brick.alive and lrect.colliderect(brick.rect):
                    if brick.hit():
                        self._destroy(brick)
                    self.lasers.remove(laser)
                    break
            else:
                if self._core_exposed() and lrect.colliderect(self.boss.core_rect()):
                    self.lasers.remove(laser)
                    self._hit_core()

    def step_timers(self, dt: float) -> None:
        for name in list(self.timers):
            self.timers[name] -= dt
            if self.timers[name] <= 0:
                del self.timers[name]
                if name == "wide":
                    self.paddle.reset_width()
                elif name == "slow":
                    self._set_ball_speed(ball_speed_for_level(self.level))

    def _multiball(self) -> None:
        if not self.balls:
            return
        if self.balls[0].attached:
            for ball in self.balls:
                if ball.attached:
                    ball.launch()
        first = self.balls[0]
        for deg in (20.0, -20.0):
            a = math.radians(deg)
            new = Ball()
            new.attached = False
            new.x, new.y = first.x, first.y
            new.speed = first.speed
            new.vx = first.vx * math.cos(a) - first.vy * math.sin(a)
            new.vy = first.vx * math.sin(a) + first.vy * math.cos(a)
            new.enforce_min_vertical()
            self.balls.append(new)

    def _set_ball_speed(self, speed: float) -> None:
        for ball in self.balls:
            current = math.hypot(ball.vx, ball.vy)
            if current > 0:
                ball.vx *= speed / current
                ball.vy *= speed / current
            ball.speed = speed

    def _clear_effects(self) -> None:
        self.powerups = []
        self.timers = {}
        self.lasers = []
        self.projectiles = []
        self.laser_cooldown = 0.0
        self.paddle.reset_width()
        self._set_ball_speed(ball_speed_for_level(self.level))

    def _step_powerups(self, dt: float) -> None:
        paddle_rect = self.paddle.rect()
        for p in list(self.powerups):
            p.update(dt)
            if p.rect().colliderect(paddle_rect):
                self.powerups.remove(p)
                self.apply_powerup(p.kind)
                self.events.append(("powerup", p.x, p.y))
            elif p.y > LOGICAL_H:
                self.powerups.remove(p)

    # --- intern ---------------------------------------------------------

    def _step_ball(self, ball: Ball, dt: float) -> bool:
        """Bewegt einen Ball in Teilschritten. True, wenn er unten verloren ging."""
        dist = math.hypot(ball.vx, ball.vy) * dt
        n = max(1, math.ceil(dist / MAX_STEP_PX))
        sub = dt / n
        for _ in range(n):
            ball.update(sub)
            if ball.bounce_walls():
                return True
            self._collide_brick(ball)
            self._collide_paddle(ball)
        return False

    def _collide_paddle(self, ball: Ball) -> None:
        if ball.vy <= 0:
            return
        if _circle_hits_rect(ball, self.paddle.rect()):
            ball.bounce_paddle(self.paddle)
            self.events.append(("paddle", ball.x, ball.y))

    def _targets(self) -> list[Brick]:
        """Alle treffbaren Steine: normale Steine plus lebende Ringsteine des Bosses."""
        if self.boss is None:
            return self.bricks
        return self.bricks + [b for b in self.boss.ring if b.alive]

    def _core_exposed(self) -> bool:
        return self.boss is not None and self.boss.core_exposed and not self.boss.defeated

    def _hit_core(self) -> None:
        boss = self.boss
        self.score += CORE_HIT_POINTS
        self.events.append(("boss_hit", float(boss.core_rect().centerx), float(boss.core_rect().centery)))
        if boss.hit_core():
            self.score += CORE_DEFEAT_POINTS
            self.status = "victory"

    def _step_boss(self, dt: float) -> None:
        if self.boss is None:
            return
        self.projectiles.extend(self.boss.update(dt))
        paddle_rect = self.paddle.rect()
        for p in list(self.projectiles):
            p.update(dt)
            if p.rect().colliderect(paddle_rect):
                self.projectiles.remove(p)
                self.balls = []
                self._lose_life()
                return
            if p.y > LOGICAL_H:
                self.projectiles.remove(p)

    def _collide_brick(self, ball: Ball) -> None:
        if self._core_exposed():
            core = self.boss.core_rect()
            if _circle_hits_rect(ball, core):
                self._reflect(ball, core)
                self._hit_core()
                return
        for brick in self._targets():
            if not _circle_hits_rect(ball, brick.rect):
                continue
            self._reflect(ball, brick.rect)
            if brick.hit():
                self._destroy(brick)
            return  # höchstens ein Stein pro Ball und Teilschritt

    def _reflect(self, ball: Ball, r) -> None:
        """Reflektiert den Ball an der Seite mit der geringsten Eindringtiefe."""
        pen_x = min(ball.x + ball.radius - r.left, r.right - (ball.x - ball.radius))
        pen_y = min(ball.y + ball.radius - r.top, r.bottom - (ball.y - ball.radius))
        if pen_x < pen_y:
            if ball.x < r.centerx:
                ball.vx = -abs(ball.vx)
                ball.x -= pen_x
            else:
                ball.vx = abs(ball.vx)
                ball.x += pen_x
        else:
            if ball.y < r.centery:
                ball.vy = -abs(ball.vy)
                ball.y -= pen_y
            else:
                ball.vy = abs(ball.vy)
                ball.y += pen_y

    def _destroy(self, brick: Brick) -> None:
        """Entfernt einen zerstörten Stein; explosive Steine reißen Nachbarn mit (Kettenreaktion)."""
        queue = [brick]
        while queue:
            b = queue.pop()
            if b.kind != "ring":  # Ringsteine liegen im Boss, nicht in self.bricks
                if b not in self.bricks:
                    continue
                self.bricks.remove(b)
            b.hp = 0
            self.score += POINTS[b.kind]
            self.events.append(("brick", float(b.rect.centerx), float(b.rect.centery)))
            if self.rng.random() < powerups.DROP_CHANCE:
                kind = self.rng.choice(powerups.KINDS)
                self.powerups.append(PowerUp(kind, float(b.rect.centerx), float(b.rect.centery)))
            if b.kind == "explosive":
                for other in self.bricks:
                    if (
                        abs(other.rect.centerx - b.rect.centerx) <= BRICK_W
                        and abs(other.rect.centery - b.rect.centery) <= BRICK_H
                    ):
                        queue.append(other)

    def _lose_life(self) -> None:
        self.lives -= 1
        self._clear_effects()
        self.events.append(("life_lost", self.paddle.x + self.paddle.width / 2, self.paddle.y))
        if self.lives <= 0:
            self.lives = 0
            self.status = "game_over"
        else:
            self.balls.append(self._new_ball())


def _circle_hits_rect(ball: Ball, rect) -> bool:
    cx = max(rect.left, min(ball.x, rect.right))
    cy = max(rect.top, min(ball.y, rect.bottom))
    return (ball.x - cx) ** 2 + (ball.y - cy) ** 2 < ball.radius**2
