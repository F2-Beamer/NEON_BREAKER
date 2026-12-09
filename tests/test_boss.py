import pygame

from neon_breaker.boss import Boss, Projectile
from neon_breaker.bricks import Brick
from neon_breaker.game_state import BOSS_LEVEL, GameState
from neon_breaker.settings import LOGICAL_H


def test_boss_starts_in_phase_one_with_slow_ring():
    b = Boss()
    assert b.phase == 1
    a0 = b.angle
    b.update(1.0)
    assert 0 < b.angle - a0 < 1.0


def test_phase_two_when_ring_half_destroyed():
    b = Boss()
    for brick in b.ring[:4]:
        brick.hp = 0
    b.update(0.016)
    assert b.phase == 2


def test_core_exposed_only_in_phase_three():
    b = Boss()
    assert b.core_exposed is False
    for brick in b.ring:
        brick.hp = 0
    b.update(0.016)
    assert b.phase == 3 and b.core_exposed is True


def test_core_dies_after_ten_hits():
    b = Boss()
    for brick in b.ring:
        brick.hp = 0
    b.update(0.016)
    results = [b.hit_core() for _ in range(10)]
    assert results[-1] is True and not any(results[:-1])
    assert b.defeated


def test_hit_core_noop_while_not_exposed():
    b = Boss()
    assert b.hit_core() is False
    assert b.core_hp == 10


def test_ring_brick_takes_two_hits_and_is_48_wide():
    r = Brick(0, 0, "ring")
    assert r.rect.size == (48, 24)
    assert Brick(0, 0, "normal").rect.size == (72, 24)
    assert r.hit() is False
    assert r.hit() is True


def test_ring_geometry():
    b = Boss()
    assert len(b.ring) == 8
    assert b.ring[0].rect.center == (610, 230)


def test_no_projectiles_in_phase_one():
    b = Boss()
    assert b.update(5.0) == []


def test_projectiles_from_phase_two_every_1_2_seconds():
    b = Boss()
    for brick in b.ring[:4]:
        brick.hp = 0
    out = []
    for _ in range(125):
        out += b.update(0.01)
    assert len(out) == 1
    for _ in range(120):
        out += b.update(0.01)
    assert len(out) == 2
    p = out[0]
    assert isinstance(p, Projectile) and p.vy == 260
    assert p.rect().size == (8, 14)


def _boss_state():
    s = GameState.new(level=BOSS_LEVEL, seed=1)
    return s


def test_new_boss_level_has_boss_and_no_bricks():
    s = _boss_state()
    assert s.boss is not None and s.bricks == []
    s.step(0.016)
    assert s.status == "playing"
    assert GameState.new(level=1).boss is None


def test_projectile_hitting_paddle_costs_life():
    s = _boss_state()
    p = Projectile(s.paddle.rect().centerx, s.paddle.rect().top - 5)
    s.projectiles.append(p)
    s.step(0.05)
    assert s.lives == 2
    assert s.projectiles == []
    assert any(e[0] == "life_lost" for e in s.events)
    assert len(s.balls) == 1 and s.balls[0].attached


def test_projectile_below_screen_removed():
    s = _boss_state()
    s.projectiles.append(Projectile(10, LOGICAL_H + 5))
    s.step(0.016)
    assert s.projectiles == []
    assert s.lives == 3


def _expose_core(s):
    for r in s.boss.ring:
        r.hp = 0
    s.boss.update(0.016)


def test_ball_hits_exposed_core_scores_until_victory():
    s = _boss_state()
    _expose_core(s)
    core = s.boss.core_rect()
    for i in range(10):
        ball = s.balls[0]
        ball.attached = False
        ball.x, ball.y = float(core.centerx), float(core.bottom + 3)
        ball.vx, ball.vy = 0.0, -300.0
        before = s.score
        s.step(0.016)
        assert ("boss_hit" in [e[0] for e in s.events]) or i == 9
        assert s.score >= before + 100
        if s.status == "victory":
            break
    assert s.status == "victory"
    assert s.boss.defeated
    assert s.score >= 1000 + 1000


def test_ball_ignores_unexposed_core():
    s = _boss_state()
    core = s.boss.core_rect()
    ball = s.balls[0]
    ball.attached = False
    ball.x, ball.y = float(core.centerx), float(core.centery)
    ball.vx, ball.vy = 0.0, 0.0
    s.step(0.016)
    assert s.boss.core_hp == 10


def test_ball_destroys_ring_brick_after_two_hits_with_points():
    s = _boss_state()
    s.boss.update(0.0)
    target = s.boss.ring[0]
    target.hp = 1
    ball = s.balls[0]
    ball.attached = False
    ball.x, ball.y = float(target.rect.centerx), float(target.rect.centery)
    ball.vx, ball.vy = 0.0, -100.0
    s.step(0.001)
    assert not target.alive
    assert s.score == 40
    assert any(e[0] == "brick" for e in s.events)


def test_laser_hits_ring_and_core():
    from neon_breaker.laser import Laser

    s = _boss_state()
    target = s.boss.ring[0]
    s.lasers.append(Laser(target.rect.centerx, target.rect.centery))
    s.step(0.0)
    assert target.hp == 1
    assert s.lasers == []
    _expose_core(s)
    core = s.boss.core_rect()
    s.lasers.append(Laser(core.centerx, core.centery))
    s.step(0.0)
    assert s.boss.core_hp == 9
    assert s.score >= 100


def test_next_level_into_boss_and_clear_effects():
    s = GameState.new(level=BOSS_LEVEL - 1, seed=1)
    s.next_level()
    assert s.level == BOSS_LEVEL and s.boss is not None and s.bricks == []
    s.projectiles.append(Projectile(1, 1))
    s._clear_effects()
    assert s.projectiles == []


def test_boss_victory_not_overwritten_by_projectile_in_same_step():
    for lives in (1, 3):
        g = GameState.new(level=BOSS_LEVEL)
        g.lives = lives
        for brick in g.boss.ring:
            brick.hp = 0
        g.boss.update(0.016)
        g.boss.core_hp = 1
        core = g.boss.core_rect()
        ball = g.balls[0]
        ball.attached = False
        ball.x, ball.y = float(core.centerx), float(core.bottom + 2)
        ball.vx, ball.vy = 0.0, -420.0
        paddle_rect = g.paddle.rect()
        g.projectiles.append(Projectile(paddle_rect.centerx, paddle_rect.centery))
        g.step(0.016)
        assert g.status == "victory"
        assert g.lives == lives
