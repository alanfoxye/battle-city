import random

from src.constants import Direction
from src.entities.tank import Tank


class EnemyAI:
    def __init__(self) -> None:
        self.direction_timer: dict[int, int] = {}

    def reset(self) -> None:
        self.direction_timer.clear()

    def update(self, enemy: Tank, tilemap, all_tanks: list[Tank]) -> Direction | None:
        if not enemy.alive or enemy.is_spawning:
            return None

        timer = self.direction_timer.get(enemy.id, 0)
        if timer <= 0:
            direction = random.choice(list(Direction))
            if enemy.try_move(direction, tilemap, all_tanks):
                self.direction_timer[enemy.id] = random.randint(30, 90)
            else:
                for _ in range(4):
                    alt = random.choice(list(Direction))
                    if enemy.try_move(alt, tilemap, all_tanks):
                        self.direction_timer[enemy.id] = random.randint(20, 60)
                        break
                else:
                    self.direction_timer[enemy.id] = 15
        else:
            self.direction_timer[enemy.id] = timer - 1
            enemy.try_move(enemy.direction, tilemap, all_tanks)

        if random.random() < 0.02 and enemy.can_shoot:
            return enemy.direction
        return None
