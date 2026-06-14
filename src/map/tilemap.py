from pathlib import Path

from src.constants import MAP_TILES, TILE_CHARS, TILE_SIZE, TileType


LEVELS_DIR = Path(__file__).parent / "levels"


class TileMap:
    def __init__(self) -> None:
        self.terrain: list[list[TileType]] = []
        self.grass: list[list[bool]] = []
        self.brick_mask: list[list[int]] = []
        self.base_pos: tuple[int, int] | None = None
        self.base_destroyed = False

    def load_level(self, level_index: int) -> None:
        level_files = sorted(LEVELS_DIR.glob("level_*.txt"))
        if not level_files:
            raise FileNotFoundError("No level files found")
        path = level_files[level_index % len(level_files)]
        self._load_from_file(path)

    def _load_from_file(self, path: Path) -> None:
        lines = [line.rstrip("\n") for line in path.read_text(encoding="utf-8").splitlines()]
        lines = [line for line in lines if line.strip()]
        if len(lines) != MAP_TILES:
            raise ValueError(f"Level {path.name} must have {MAP_TILES} rows, got {len(lines)}")

        self.terrain = [[TileType.EMPTY] * MAP_TILES for _ in range(MAP_TILES)]
        self.grass = [[False] * MAP_TILES for _ in range(MAP_TILES)]
        self.brick_mask = [[0xF] * MAP_TILES for _ in range(MAP_TILES)]
        self.base_pos = None
        self.base_destroyed = False

        for row, line in enumerate(lines):
            if len(line) != MAP_TILES:
                raise ValueError(f"Row {row} in {path.name} must have {MAP_TILES} columns")
            for col, char in enumerate(line):
                tile = TILE_CHARS.get(char, TileType.EMPTY)
                if tile == TileType.GRASS:
                    self.grass[row][col] = True
                elif tile == TileType.BASE:
                    if self.base_pos is None:
                        self.base_pos = (col * TILE_SIZE, row * TILE_SIZE)
                    self.terrain[row][col] = TileType.EMPTY
                else:
                    self.terrain[row][col] = tile
                    if tile == TileType.BRICK:
                        self.brick_mask[row][col] = 0xF

    def get_tile(self, tx: int, ty: int) -> TileType:
        if tx < 0 or ty < 0 or tx >= MAP_TILES or ty >= MAP_TILES:
            return TileType.STEEL
        return self.terrain[ty][tx]

    def is_blocking_tank(self, tx: int, ty: int) -> bool:
        tile = self.get_tile(tx, ty)
        if tile == TileType.BRICK:
            return self.brick_mask[ty][tx] != 0
        return tile in (TileType.STEEL, TileType.WATER)

    def is_blocking_tank_at_pixel(self, px: int, py: int) -> bool:
        """Per-quadrant brick collision so destroyed halves do not block tanks."""
        tx, ty = px // TILE_SIZE, py // TILE_SIZE
        if tx < 0 or ty < 0 or tx >= MAP_TILES or ty >= MAP_TILES:
            return True
        tile = self.terrain[ty][tx]
        if tile == TileType.STEEL or tile == TileType.WATER:
            return True
        if tile == TileType.BRICK:
            local_x = px % TILE_SIZE
            local_y = py % TILE_SIZE
            quadrant = (1 if local_x >= TILE_SIZE // 2 else 0) + (2 if local_y >= TILE_SIZE // 2 else 0)
            return bool(self.brick_mask[ty][tx] & (1 << quadrant))
        return False

    def is_ice(self, tx: int, ty: int) -> bool:
        if tx < 0 or ty < 0 or tx >= MAP_TILES or ty >= MAP_TILES:
            return False
        return self.terrain[ty][tx] == TileType.ICE

    def destroy_brick_at_pixel(self, px: int, py: int) -> bool:
        tx, ty = px // TILE_SIZE, py // TILE_SIZE
        if tx < 0 or ty < 0 or tx >= MAP_TILES or ty >= MAP_TILES:
            return False
        if self.terrain[ty][tx] != TileType.BRICK:
            return False
        local_x = px % TILE_SIZE
        local_y = py % TILE_SIZE
        quadrant = (1 if local_x >= TILE_SIZE // 2 else 0) + (2 if local_y >= TILE_SIZE // 2 else 0)
        mask = self.brick_mask[ty][tx]
        if mask & (1 << quadrant):
            self.brick_mask[ty][tx] = mask & ~(1 << quadrant)
            if self.brick_mask[ty][tx] == 0:
                self.terrain[ty][tx] = TileType.EMPTY
            return True
        return False

    def hit_base(self) -> None:
        self.base_destroyed = True

    @staticmethod
    def level_count() -> int:
        return len(list(LEVELS_DIR.glob("level_*.txt")))
