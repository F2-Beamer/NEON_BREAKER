import random

import pygame

from neon_breaker import graphics
from neon_breaker.particles import Particle, burst
from neon_breaker.settings import LOGICAL_H, LOGICAL_W, NEON_CYAN, NEON_PINK


def test_burst_creates_requested_count():
    ps = burst(100, 100, (255, 0, 255), count=12)
    assert len(ps) == 12


def test_particles_die_after_lifetime():
    ps = burst(100, 100, (255, 0, 255), count=5)
    for p in ps:
        p.update(10.0)
    assert all(not p.alive for p in ps)


def _snapshot(surf):
    return pygame.image.tobytes(surf, "RGB")


def test_burst_with_seeded_rng_is_deterministic():
    a = burst(100, 100, NEON_PINK, count=8, rng=random.Random(42))
    b = burst(100, 100, NEON_PINK, count=8, rng=random.Random(42))
    assert [(p.x, p.y, p.vx, p.vy) for p in a] == [(p.x, p.y, p.vx, p.vy) for p in b]


def test_burst_speeds_are_within_range():
    ps = burst(0, 0, NEON_PINK, count=50, rng=random.Random(1))
    for p in ps:
        speed = (p.vx**2 + p.vy**2) ** 0.5
        assert 80 - 1e-6 <= speed <= 260 + 1e-6


def test_particle_update_applies_gravity_and_lifetime():
    p = Particle(0, 0, 0, 0, NEON_CYAN, life=0.5)
    assert p.alive
    p.update(0.1)
    assert p.vy > 0  # Schwerkraft zieht nach unten (y wächst)
    assert p.alive
    p.update(0.5)
    assert not p.alive


def test_particle_draw_changes_pixel():
    surf = pygame.Surface((LOGICAL_W, LOGICAL_H))
    surf.fill((0, 0, 0))
    before = _snapshot(surf)
    Particle(200, 200, 0, 0, NEON_CYAN, life=0.5).draw(surf)
    assert _snapshot(surf) != before


def test_draw_glow_rect_changes_pixels():
    surf = pygame.Surface((LOGICAL_W, LOGICAL_H))
    surf.fill((0, 0, 0))
    before = _snapshot(surf)
    graphics.draw_glow_rect(surf, pygame.Rect(300, 300, 200, 80), NEON_CYAN, width=2)
    assert _snapshot(surf) != before


def test_draw_glow_circle_changes_pixels():
    surf = pygame.Surface((LOGICAL_W, LOGICAL_H))
    surf.fill((0, 0, 0))
    before = _snapshot(surf)
    graphics.draw_glow_circle(surf, (480, 360), 12, NEON_PINK)
    assert _snapshot(surf) != before


def test_draw_grid_changes_pixels_and_scrolls():
    surf_a = pygame.Surface((LOGICAL_W, LOGICAL_H))
    surf_b = pygame.Surface((LOGICAL_W, LOGICAL_H))
    graphics.draw_grid(surf_a, 0.0)
    graphics.draw_grid(surf_b, 0.0)
    assert _snapshot(surf_a) == _snapshot(surf_b)
    graphics.draw_grid(surf_b, 0.5)
    assert _snapshot(surf_a) != _snapshot(surf_b)
