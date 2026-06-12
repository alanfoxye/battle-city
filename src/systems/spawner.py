from src.constants import ENEMIES_PER_LEVEL, MAX_ENEMIES_ON_SCREEN, SPAWN_POINTS, Direction
from src.entities.tank import Tank


class EnemySpawner:
    def __init__(self) -> None:
        self.total_enemies = ENEMIES_PER_LEVEL
        self.spawned_count = 0
        self.spawn_cooldown = 0
        self.spawn_index = 0

    def reset(self) -> None:
        self.total_enemies = ENEMIES_PER_LEVEL
        self.spawned_count = 0
        self.spawn_cooldown = 60
        self.spawn_index = 0

    @property
    def remaining(self) -> int:
        return self.total_enemies - self.spawned_count

    def update(self, enemies: list[Tank]) -> Tank | None:
        alive_on_screen = sum(1 for e in enemies if e.alive or e.is_spawning)
        if self.spawned_count >= self.total_enemies:
            return None
        if alive_on_screen >= MAX_ENEMIES_ON_SCREEN:
            return None

        if self.spawn_cooldown > 0:
            self.spawn_cooldown -= 1
            return None

        x, y = SPAWN_POINTS[self.spawn_index % len(SPAWN_POINTS)]
        self.spawn_index += 1
        self.spawned_count += 1
        self.spawn_cooldown = 90
        return Tank(x, y, Direction.DOWN, is_player=False)
