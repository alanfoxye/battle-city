import pygame

from src.constants import (
    ENEMY_SHOOT_COOLDOWN,
    ENEMY_SPEED,
    FIELD_SIZE,
    PLAYER_SHOOT_COOLDOWN,
    PLAYER_SPEED,
    TANK_SIZE,
    Direction,
)


class Tank:
    _next_id = 1

    def __init__(
        self,
        x: float,
        y: float,
        direction: Direction = Direction.UP,
        *,
        is_player: bool = False,
        speed: int | None = None,
    ) -> None:
        self.id = Tank._next_id
        Tank._next_id += 1
        self.x = float(x)
        self.y = float(y)
        self.direction = direction
        self.is_player = is_player
        self.speed = speed if speed is not None else (PLAYER_SPEED if is_player else ENEMY_SPEED)
        self.alive = True
        self.shoot_cooldown = 0
        self.sliding = False
        self.spawn_timer = 60 if not is_player else 0
        self.flash_timer = 0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), TANK_SIZE, TANK_SIZE)

    @property
    def can_shoot(self) -> bool:
        return self.alive and self.shoot_cooldown <= 0 and self.spawn_timer <= 0

    @property
    def is_spawning(self) -> bool:
        return self.spawn_timer > 0

    def tick_cooldowns(self) -> None:
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.spawn_timer > 0:
            self.spawn_timer -= 1
        if self.flash_timer > 0:
            self.flash_timer -= 1

    def shoot(self) -> None:
        cooldown = PLAYER_SHOOT_COOLDOWN if self.is_player else ENEMY_SHOOT_COOLDOWN
        self.shoot_cooldown = cooldown

    def bullet_spawn_pos(self) -> tuple[float, float]:
        cx = self.x + TANK_SIZE / 2
        cy = self.y + TANK_SIZE / 2
        offset = TANK_SIZE // 2 + 2
        if self.direction == Direction.UP:
            return cx, cy - offset
        if self.direction == Direction.DOWN:
            return cx, cy + offset
        if self.direction == Direction.LEFT:
            return cx - offset, cy
        return cx + offset, cy

    def try_move(self, direction: Direction, tilemap, other_tanks: list["Tank"]) -> bool:
        if not self.alive or self.spawn_timer > 0:
            return False

        self.direction = direction
        dx, dy = _direction_delta(direction, self.speed)
        new_x = self.x + dx
        new_y = self.y + dy

        if not _can_place(new_x, new_y, tilemap, other_tanks, self.id):
            self.sliding = False
            return False

        self.x = max(0, min(new_x, FIELD_SIZE - TANK_SIZE))
        self.y = max(0, min(new_y, FIELD_SIZE - TANK_SIZE))
        return True

    def destroy(self) -> None:
        self.alive = False

    @classmethod
    def reset_id_counter(cls) -> None:
        cls._next_id = 1


def _direction_delta(direction: Direction, speed: int) -> tuple[int, int]:
    if direction == Direction.UP:
        return 0, -speed
    if direction == Direction.DOWN:
        return 0, speed
    if direction == Direction.LEFT:
        return -speed, 0
    return speed, 0


def _can_place(x: float, y: float, tilemap, other_tanks: list[Tank], self_id: int) -> bool:
    rect = pygame.Rect(int(x), int(y), TANK_SIZE, TANK_SIZE)
    for px, py in _collision_points(rect):
        if tilemap.is_blocking_tank_at_pixel(px, py):
            return False

    for other in other_tanks:
        if other.id == self_id or not other.alive or other.is_spawning:
            continue
        if rect.colliderect(other.rect):
            return False
    return True


def _collision_points(rect: pygame.Rect) -> list[tuple[int, int]]:
    return [
        (rect.left, rect.top),
        (rect.right - 1, rect.top),
        (rect.left, rect.bottom - 1),
        (rect.right - 1, rect.bottom - 1),
        (rect.centerx, rect.top),
        (rect.centerx, rect.bottom - 1),
        (rect.left, rect.centery),
        (rect.right - 1, rect.centery),
    ]
