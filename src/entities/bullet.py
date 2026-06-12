import pygame

from src.constants import BULLET_SIZE, BULLET_SPEED, Direction, FIELD_SIZE


class Bullet:
    __slots__ = ("x", "y", "direction", "owner_id", "active", "is_enemy")

    def __init__(self, x: float, y: float, direction: Direction, owner_id: int, is_enemy: bool) -> None:
        self.x = x
        self.y = y
        self.direction = direction
        self.owner_id = owner_id
        self.is_enemy = is_enemy
        self.active = True

    @property
    def rect(self) -> pygame.Rect:
        cx = int(self.x)
        cy = int(self.y)
        return pygame.Rect(cx - BULLET_SIZE // 2, cy - BULLET_SIZE // 2, BULLET_SIZE, BULLET_SIZE)

    def update(self) -> None:
        if self.direction == Direction.UP:
            self.y -= BULLET_SPEED
        elif self.direction == Direction.DOWN:
            self.y += BULLET_SPEED
        elif self.direction == Direction.LEFT:
            self.x -= BULLET_SPEED
        elif self.direction == Direction.RIGHT:
            self.x += BULLET_SPEED

        if self.x < 0 or self.y < 0 or self.x >= FIELD_SIZE or self.y >= FIELD_SIZE:
            self.active = False

    def deactivate(self) -> None:
        self.active = False
