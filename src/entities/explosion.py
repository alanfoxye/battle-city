class Explosion:
    __slots__ = ("x", "y", "frame", "active")

    FRAMES = 8

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y
        self.frame = 0
        self.active = True

    def update(self) -> None:
        self.frame += 1
        if self.frame >= self.FRAMES:
            self.active = False

    @property
    def sprite_index(self) -> int:
        return min(self.frame // 2, 3)
