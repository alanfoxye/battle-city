import pygame

from src.constants import TILE_SIZE, TileType
from src.entities.bullet import Bullet
from src.entities.tank import Tank


def update_bullets(
    bullets: list[Bullet],
    tilemap,
    tanks: list[Tank],
    base_rect: pygame.Rect | None,
    base_destroyed: bool,
) -> tuple[bool, list[Tank]]:
    """Returns (base_hit, destroyed_tanks)."""
    base_hit = False
    destroyed: list[Tank] = []

    for bullet in bullets:
        if not bullet.active:
            continue
        bullet.update()
        if not bullet.active:
            continue

        rect = bullet.rect
        if _bullet_hits_steel(rect, tilemap):
            bullet.deactivate()
            continue

        if _bullet_hits_brick(rect, tilemap):
            bullet.deactivate()
            continue

        if base_rect and not base_destroyed and rect.colliderect(base_rect):
            bullet.deactivate()
            base_hit = True
            continue

        for tank in tanks:
            if not tank.alive or tank.is_spawning:
                continue
            if tank.is_player and tank.flash_timer > 0:
                continue
            if tank.id == bullet.owner_id:
                continue
            if rect.colliderect(tank.rect):
                bullet.deactivate()
                # Friendly fire off: player bullet hits enemy, enemy bullet hits player
                if tank.is_player == bullet.is_enemy:
                    tank.destroy()
                    destroyed.append(tank)
                break

    return base_hit, destroyed


def _bullet_hits_steel(rect: pygame.Rect, tilemap) -> bool:
    for px, py in _sample_points(rect):
        tx, ty = px // TILE_SIZE, py // TILE_SIZE
        if tilemap.get_tile(tx, ty) == TileType.STEEL:
            return True
    return False


def _bullet_hits_brick(rect: pygame.Rect, tilemap) -> bool:
    hit = False
    for px, py in _sample_points(rect):
        if tilemap.destroy_brick_at_pixel(px, py):
            hit = True
    return hit


def _sample_points(rect: pygame.Rect) -> list[tuple[int, int]]:
    return [
        (rect.centerx, rect.centery),
        (rect.left, rect.top),
        (rect.right - 1, rect.bottom - 1),
    ]
