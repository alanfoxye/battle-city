import pygame

from src.constants import (
    COLOR_BASE,
    COLOR_BRICK,
    COLOR_BRICK_DARK,
    COLOR_BULLET_ENEMY,
    COLOR_BULLET_PLAYER,
    COLOR_ENEMY_BODY,
    COLOR_ENEMY_TRACK,
    COLOR_ENEMY_TURRET,
    COLOR_GRASS,
    COLOR_ICE,
    COLOR_PLAYER_BODY,
    COLOR_PLAYER_TRACK,
    COLOR_PLAYER_TURRET,
    COLOR_STEEL,
    COLOR_STEEL_DARK,
    COLOR_WATER,
    COLOR_WATER_LIGHT,
    Direction,
    TILE_SIZE,
)


def _draw_brick_quadrant(surf: pygame.Surface, quadrant: int) -> None:
    half = TILE_SIZE // 2
    ox = (quadrant % 2) * half
    oy = (quadrant // 2) * half
    pygame.draw.rect(surf, COLOR_BRICK, (ox, oy, half, half))
    pygame.draw.line(surf, COLOR_BRICK_DARK, (ox, oy), (ox + half, oy + half), 1)
    pygame.draw.line(surf, COLOR_BRICK_DARK, (ox + half, oy), (ox, oy + half), 1)


def _draw_nes_tank(
    surf: pygame.Surface,
    direction: Direction,
    *,
    body: tuple[int, int, int],
    track: tuple[int, int, int],
    turret: tuple[int, int, int],
) -> None:
    """16x16 NES-style tank: treads, hull, turret, barrel."""
    surf.fill((0, 0, 0, 0))
    w, h = TILE_SIZE, TILE_SIZE

    # Tracks (left & right columns)
    for ty in range(2, h - 2):
        if ty % 2 == 0:
            surf.set_at((1, ty), track)
            surf.set_at((2, ty), track)
            surf.set_at((w - 2, ty), track)
            surf.set_at((w - 3, ty), track)

    # Hull
    pygame.draw.rect(surf, body, (3, 3, 10, 10))
    pygame.draw.rect(surf, track, (3, 3, 10, 2))
    pygame.draw.rect(surf, track, (3, h - 5, 10, 2))

    # Turret
    pygame.draw.rect(surf, turret, (5, 5, 6, 6))
    pygame.draw.rect(surf, body, (6, 6, 4, 4))

    # Barrel by facing
    barrel_color = turret
    if direction == Direction.UP:
        pygame.draw.rect(surf, barrel_color, (7, 0, 2, 6))
    elif direction == Direction.DOWN:
        pygame.draw.rect(surf, barrel_color, (7, 10, 2, 6))
    elif direction == Direction.LEFT:
        pygame.draw.rect(surf, barrel_color, (0, 7, 6, 2))
    elif direction == Direction.RIGHT:
        pygame.draw.rect(surf, barrel_color, (10, 7, 6, 2))


def _draw_bullet(surf: pygame.Surface, direction: Direction, color: tuple[int, int, int]) -> None:
    surf.fill((0, 0, 0, 0))
    if direction in (Direction.UP, Direction.DOWN):
        pygame.draw.rect(surf, color, (1, 0, 4, 6))
        pygame.draw.rect(surf, (255, 255, 255), (2, 1, 2, 4))
    else:
        pygame.draw.rect(surf, color, (0, 1, 6, 4))
        pygame.draw.rect(surf, (255, 255, 255), (1, 2, 4, 2))


def _draw_explosion_frame(surf: pygame.Surface, frame: int) -> None:
    surf.fill((0, 0, 0, 0))
    cx, cy = 8, 8
    colors = [
        [(255, 255, 200), (255, 200, 80)],
        [(255, 220, 100), (255, 140, 40)],
        [(255, 160, 60), (200, 80, 20)],
        [(140, 80, 40), (80, 40, 20)],
    ]
    inner, outer = colors[frame]
    radius = 6 - frame
    if radius < 2:
        radius = 2
    pygame.draw.circle(surf, outer, (cx, cy), radius + 2)
    pygame.draw.circle(surf, inner, (cx, cy), radius)
    if frame < 2:
        pygame.draw.rect(surf, (255, 255, 255), (cx - 1, cy - 1, 2, 2))


class Assets:
    def __init__(self) -> None:
        self.tile_surfaces: dict[str, pygame.Surface] = {}
        self.brick_quadrants: list[pygame.Surface] = []
        self.player_tanks: dict[Direction, pygame.Surface] = {}
        self.enemy_tanks: dict[Direction, pygame.Surface] = {}
        self.bullet_player: dict[Direction, pygame.Surface] = {}
        self.bullet_enemy: dict[Direction, pygame.Surface] = {}
        self.explosion_frames: list[pygame.Surface] = []
        self.base_intact: pygame.Surface | None = None
        self.base_destroyed: pygame.Surface | None = None

    def load(self) -> None:
        self._load_tiles()
        self._load_tanks()
        self._load_bullets()
        self._load_explosions()
        self._load_base()

    def _load_tiles(self) -> None:
        steel = pygame.Surface((TILE_SIZE, TILE_SIZE))
        steel.fill(COLOR_STEEL)
        for i in range(0, TILE_SIZE, 4):
            pygame.draw.line(steel, COLOR_STEEL_DARK, (i, 0), (i, TILE_SIZE))
            pygame.draw.line(steel, COLOR_STEEL_DARK, (0, i), (TILE_SIZE, i))
        self.tile_surfaces["steel"] = steel

        water = pygame.Surface((TILE_SIZE, TILE_SIZE))
        water.fill(COLOR_WATER)
        for y in range(0, TILE_SIZE, 4):
            pygame.draw.line(water, COLOR_WATER_LIGHT, (0, y), (TILE_SIZE, y), 2)
        self.tile_surfaces["water"] = water

        grass = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        for x in range(0, TILE_SIZE, 4):
            for y in range(0, TILE_SIZE, 4):
                if (x + y) % 8 == 0:
                    pygame.draw.rect(grass, COLOR_GRASS, (x, y, 3, 3))
        self.tile_surfaces["grass"] = grass

        ice = pygame.Surface((TILE_SIZE, TILE_SIZE))
        ice.fill(COLOR_ICE)
        pygame.draw.line(ice, (255, 255, 255), (2, 14), (14, 2), 1)
        self.tile_surfaces["ice"] = ice

        for q in range(4):
            quad = pygame.Surface((TILE_SIZE // 2, TILE_SIZE // 2))
            _draw_brick_quadrant(quad, q)
            self.brick_quadrants.append(quad)

    def _load_tanks(self) -> None:
        for direction in Direction:
            player = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            _draw_nes_tank(
                player,
                direction,
                body=COLOR_PLAYER_BODY,
                track=COLOR_PLAYER_TRACK,
                turret=COLOR_PLAYER_TURRET,
            )
            self.player_tanks[direction] = player

            enemy = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            _draw_nes_tank(
                enemy,
                direction,
                body=COLOR_ENEMY_BODY,
                track=COLOR_ENEMY_TRACK,
                turret=COLOR_ENEMY_TURRET,
            )
            self.enemy_tanks[direction] = enemy

    def _load_bullets(self) -> None:
        for direction in Direction:
            player = pygame.Surface((6, 6), pygame.SRCALPHA)
            _draw_bullet(player, direction, COLOR_BULLET_PLAYER)
            self.bullet_player[direction] = player

            enemy = pygame.Surface((6, 6), pygame.SRCALPHA)
            _draw_bullet(enemy, direction, COLOR_BULLET_ENEMY)
            self.bullet_enemy[direction] = enemy

    def _load_explosions(self) -> None:
        for frame in range(4):
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            _draw_explosion_frame(surf, frame)
            self.explosion_frames.append(surf)

    def _load_base(self) -> None:
        self.base_intact = pygame.Surface((TILE_SIZE * 2, TILE_SIZE * 2))
        self.base_intact.fill(COLOR_BASE)
        pygame.draw.polygon(
            self.base_intact,
            (200, 40, 40),
            [(16, 4), (28, 16), (16, 28), (4, 16)],
        )
        pygame.draw.rect(self.base_intact, (80, 40, 0), (0, 0, 32, 32), 2)

        self.base_destroyed = pygame.Surface((TILE_SIZE * 2, TILE_SIZE * 2))
        self.base_destroyed.fill((60, 60, 60))
        pygame.draw.line(self.base_destroyed, (30, 30, 30), (0, 0), (32, 32), 3)
        pygame.draw.line(self.base_destroyed, (30, 30, 30), (32, 0), (0, 32), 3)
