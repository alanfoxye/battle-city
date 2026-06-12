import pygame

from src.constants import (
    COLOR_BASE,
    COLOR_BRICK,
    COLOR_BRICK_DARK,
    COLOR_BULLET,
    COLOR_BULLET_ENEMY,
    COLOR_ENEMY,
    COLOR_ENEMY_DARK,
    COLOR_GRASS,
    COLOR_ICE,
    COLOR_PLAYER,
    COLOR_PLAYER_DARK,
    COLOR_STEEL,
    COLOR_STEEL_DARK,
    COLOR_WATER,
    COLOR_WATER_LIGHT,
    Direction,
    TILE_SIZE,
)


def _make_surface(size: int, draw_fn) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    draw_fn(surf)
    return surf


def _draw_tank(surf: pygame.Surface, body: tuple, dark: tuple, direction: Direction) -> None:
    surf.fill((0, 0, 0, 0))
    pygame.draw.rect(surf, body, (2, 2, 12, 12))
    pygame.draw.rect(surf, dark, (4, 4, 8, 8))
    barrel = {
        Direction.UP: ((6, 0), (8, 6)),
        Direction.DOWN: ((6, 10), (8, 16)),
        Direction.LEFT: ((0, 6), (6, 10)),
        Direction.RIGHT: ((10, 6), (16, 10)),
    }[direction]
    pygame.draw.rect(surf, dark, pygame.Rect(*barrel))


def _draw_brick_quadrant(surf: pygame.Surface, quadrant: int) -> None:
    """quadrant: 0=TL, 1=TR, 2=BL, 3=BR"""
    surf.fill((0, 0, 0, 0))
    half = TILE_SIZE // 2
    ox = (quadrant % 2) * half
    oy = (quadrant // 2) * half
    pygame.draw.rect(surf, COLOR_BRICK, (ox, oy, half, half))
    pygame.draw.line(surf, COLOR_BRICK_DARK, (ox, oy), (ox + half, oy + half), 1)
    pygame.draw.line(surf, COLOR_BRICK_DARK, (ox + half, oy), (ox, oy + half), 1)


class Assets:
    def __init__(self) -> None:
        self.tile_surfaces: dict[str, pygame.Surface] = {}
        self.brick_quadrants: list[pygame.Surface] = []
        self.player_tanks: dict[Direction, pygame.Surface] = {}
        self.enemy_tanks: dict[Direction, pygame.Surface] = {}
        self.bullet_player: pygame.Surface | None = None
        self.bullet_enemy: pygame.Surface | None = None
        self.base_intact: pygame.Surface | None = None
        self.base_destroyed: pygame.Surface | None = None

    def load(self) -> None:
        self._load_tiles()
        self._load_tanks()
        self._load_bullets()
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
            _draw_tank(player, COLOR_PLAYER, COLOR_PLAYER_DARK, direction)
            self.player_tanks[direction] = player

            enemy = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            _draw_tank(enemy, COLOR_ENEMY, COLOR_ENEMY_DARK, direction)
            self.enemy_tanks[direction] = enemy

    def _load_bullets(self) -> None:
        self.bullet_player = pygame.Surface((4, 4))
        self.bullet_player.fill(COLOR_BULLET)
        self.bullet_enemy = pygame.Surface((4, 4))
        self.bullet_enemy.fill(COLOR_BULLET_ENEMY)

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
