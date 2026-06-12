import pygame

from src.constants import TILE_SIZE


class Base:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.size = TILE_SIZE * 2

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.size, self.size)
