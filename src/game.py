import pygame

from src.ai.enemy_ai import EnemyAI
from src.assets import Assets
from src.constants import (
    COLOR_BG,
    COLOR_HUD_BG,
    COLOR_HUD_TEXT,
    FIELD_SIZE,
    GameState,
    HUD_HEIGHT,
    MAP_TILES,
    PLAYER_LIVES,
    PLAYER_SPAWN,
    SCALE,
    TILE_SIZE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    Direction,
    TileType,
)
from src.entities.base import Base
from src.entities.bullet import Bullet
from src.entities.explosion import Explosion
from src.entities.tank import Tank
from src.map.tilemap import TileMap
from src.systems.collision import update_bullets
from src.systems.spawner import EnemySpawner


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Battle City")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.field_surface = pygame.Surface((FIELD_SIZE, FIELD_SIZE))
        self.hud_surface = pygame.Surface((FIELD_SIZE, HUD_HEIGHT))
        self.assets = Assets()
        self.assets.load()
        self.font = pygame.font.SysFont("consolas", 14)

        self.state = GameState.TITLE
        self.level_index = 0
        self.lives = PLAYER_LIVES
        self.message_timer = 0
        self.message_text = ""

        self.tilemap = TileMap()
        self.base: Base | None = None
        self.player: Tank | None = None
        self.enemies: list[Tank] = []
        self.bullets: list[Bullet] = []
        self.explosions: list[Explosion] = []
        self.spawner = EnemySpawner()
        self.ai = EnemyAI()

    def run(self) -> None:
        running = True
        while running:
            dt = self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self._handle_key(event.key)

            self._update()
            self._draw()
            pygame.display.flip()
        pygame.quit()

    def _handle_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            if self.state in (GameState.PLAYING, GameState.GAME_OVER, GameState.LEVEL_CLEAR):
                self.state = GameState.TITLE
            return

        if self.state == GameState.TITLE:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self._start_new_game()
            return

        if self.state == GameState.GAME_OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.state = GameState.TITLE
            return

        if self.state == GameState.LEVEL_CLEAR:
            return

        if self.state != GameState.PLAYING or not self.player or not self.player.alive:
            return

        if key == pygame.K_SPACE:
            self._try_shoot(self.player)

    def _start_new_game(self) -> None:
        self.level_index = 0
        self.lives = PLAYER_LIVES
        Tank.reset_id_counter()
        self._load_level()

    def _load_level(self) -> None:
        self.tilemap.load_level(self.level_index)
        self.enemies.clear()
        self.bullets.clear()
        self.explosions.clear()
        self.spawner.reset()
        self.ai.reset()

        if self.tilemap.base_pos:
            self.base = Base(*self.tilemap.base_pos)
        else:
            self.base = Base(12 * TILE_SIZE, 24 * TILE_SIZE)

        self.player = Tank(*PLAYER_SPAWN, Direction.UP, is_player=True)
        self.player.flash_timer = 90
        self.state = GameState.PLAYING

    def _update(self) -> None:
        if self.state == GameState.LEVEL_CLEAR:
            self.message_timer -= 1
            if self.message_timer <= 0:
                self.level_index += 1
                if self.level_index >= TileMap.level_count():
                    self.level_index = 0
                self._load_level()
            return

        if self.state == GameState.GAME_OVER:
            return

        if self.state == GameState.TITLE:
            return

        self._update_playing()

    def _update_playing(self) -> None:
        keys = pygame.key.get_pressed()
        if self.player and self.player.alive and not self.player.is_spawning:
            direction = None
            if keys[pygame.K_UP]:
                direction = Direction.UP
            elif keys[pygame.K_DOWN]:
                direction = Direction.DOWN
            elif keys[pygame.K_LEFT]:
                direction = Direction.LEFT
            elif keys[pygame.K_RIGHT]:
                direction = Direction.RIGHT

            all_tanks = self._all_tanks()
            if direction is not None:
                moved = self.player.try_move(direction, self.tilemap, all_tanks)
                if moved:
                    tx = int(self.player.x + 7) // TILE_SIZE
                    ty = int(self.player.y + 7) // TILE_SIZE
                    self.player.sliding = self.tilemap.is_ice(tx, ty)
                else:
                    self.player.sliding = False
            elif self.player.sliding:
                if not self.player.try_move(self.player.direction, self.tilemap, all_tanks):
                    self.player.sliding = False
                else:
                    tx = int(self.player.x + 7) // TILE_SIZE
                    ty = int(self.player.y + 7) // TILE_SIZE
                    if not self.tilemap.is_ice(tx, ty):
                        self.player.sliding = False

        for tank in self._all_tanks():
            tank.tick_cooldowns()

        new_enemy = self.spawner.update(self.enemies)
        if new_enemy:
            self.enemies.append(new_enemy)

        for enemy in self.enemies:
            if enemy.alive:
                shoot_dir = self.ai.update(enemy, self.tilemap, self._all_tanks())
                if shoot_dir is not None:
                    enemy.direction = shoot_dir
                    self._try_shoot(enemy)

        base_rect = self.base.rect if self.base else None
        base_hit, destroyed = update_bullets(
            self.bullets,
            self.tilemap,
            self._all_tanks(),
            base_rect,
            self.tilemap.base_destroyed,
        )

        if base_hit:
            self.tilemap.hit_base()
            if self.base:
                self._spawn_explosion(self.base.x + 8, self.base.y + 8)
            self._trigger_game_over("BASE DESTROYED")
            return

        for tank in destroyed:
            self._spawn_explosion(tank.x, tank.y)
            if tank.is_player:
                self.lives -= 1
                if self.lives <= 0:
                    self._trigger_game_over("GAME OVER")
                else:
                    self._respawn_player()
            else:
                self.enemies.remove(tank)

        self.bullets = [b for b in self.bullets if b.active]

        for explosion in self.explosions:
            explosion.update()
        self.explosions = [e for e in self.explosions if e.active]

        alive_enemies = sum(1 for e in self.enemies if e.alive or e.is_spawning)
        if self.spawner.remaining == 0 and alive_enemies == 0:
            self.state = GameState.LEVEL_CLEAR
            self.message_timer = 180
            self.message_text = f"STAGE {self.level_index + 1} CLEAR!"

    def _respawn_player(self) -> None:
        self.player = Tank(*PLAYER_SPAWN, Direction.UP, is_player=True)
        self.player.flash_timer = 120
        self.bullets = [b for b in self.bullets if b.is_enemy]

    def _trigger_game_over(self, message: str) -> None:
        self.state = GameState.GAME_OVER
        self.message_text = message

    def _all_tanks(self) -> list[Tank]:
        tanks: list[Tank] = []
        if self.player:
            tanks.append(self.player)
        tanks.extend(self.enemies)
        return tanks

    def _spawn_explosion(self, x: float, y: float) -> None:
        self.explosions.append(Explosion(x, y))

    def _try_shoot(self, tank: Tank) -> None:
        if not tank.can_shoot:
            return
        owner_bullets = [b for b in self.bullets if b.owner_id == tank.id and b.active]
        if owner_bullets:
            return
        bx, by = tank.bullet_spawn_pos()
        bullet = Bullet(bx, by, tank.direction, tank.id, is_enemy=not tank.is_player)
        self.bullets.append(bullet)
        tank.shoot()

    def _draw(self) -> None:
        self.screen.fill(COLOR_BG)
        if self.state == GameState.TITLE:
            self._draw_title()
            return

        self._draw_field()
        self._draw_hud()

        scaled_field = pygame.transform.scale(self.field_surface, (FIELD_SIZE * SCALE, FIELD_SIZE * SCALE))
        scaled_hud = pygame.transform.scale(self.hud_surface, (FIELD_SIZE * SCALE, HUD_HEIGHT * SCALE))
        self.screen.blit(scaled_hud, (0, 0))
        self.screen.blit(scaled_field, (0, HUD_HEIGHT * SCALE))

        if self.state == GameState.LEVEL_CLEAR:
            self._draw_overlay(self.message_text)
        elif self.state == GameState.GAME_OVER:
            self._draw_overlay(self.message_text + " - ENTER")

    def _draw_title(self) -> None:
        title_font = pygame.font.SysFont("consolas", 48)
        sub_font = pygame.font.SysFont("consolas", 20)
        title = title_font.render("BATTLE CITY", True, (220, 180, 40))
        sub = sub_font.render("Press ENTER to Start", True, COLOR_HUD_TEXT)
        hint = sub_font.render("Arrows: Move | Space: Fire | Esc: Menu", True, (160, 160, 160))
        cx = WINDOW_WIDTH // 2
        self.screen.blit(title, title.get_rect(center=(cx, WINDOW_HEIGHT // 2 - 60)))
        self.screen.blit(sub, sub.get_rect(center=(cx, WINDOW_HEIGHT // 2 + 20)))
        self.screen.blit(hint, hint.get_rect(center=(cx, WINDOW_HEIGHT // 2 + 60)))

    def _draw_overlay(self, text: str) -> None:
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))
        label = self.font.render(text, True, (255, 255, 80))
        big_font = pygame.font.SysFont("consolas", 28)
        surf = big_font.render(text, True, (255, 255, 80))
        self.screen.blit(surf, surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))

    def _draw_hud(self) -> None:
        self.hud_surface.fill(COLOR_HUD_BG)
        stage = self.font.render(f"STAGE {self.level_index + 1}", True, COLOR_HUD_TEXT)
        lives = self.font.render(f"P1  {'♥' * max(0, self.lives)}", True, (220, 60, 60))
        remaining = self.font.render(f"ENEMY {self.spawner.remaining:02d}", True, COLOR_HUD_TEXT)
        self.hud_surface.blit(stage, (8, 8))
        self.hud_surface.blit(lives, (120, 8))
        self.hud_surface.blit(remaining, (FIELD_SIZE - 100, 8))

    def _draw_field(self) -> None:
        self.field_surface.fill(COLOR_BG)
        assets = self.assets

        for row in range(MAP_TILES):
            for col in range(MAP_TILES):
                x, y = col * TILE_SIZE, row * TILE_SIZE
                tile = self.tilemap.terrain[row][col]

                if tile == TileType.BRICK:
                    mask = self.tilemap.brick_mask[row][col]
                    half = TILE_SIZE // 2
                    for q in range(4):
                        if mask & (1 << q):
                            qx = x + (q % 2) * half
                            qy = y + (q // 2) * half
                            self.field_surface.blit(assets.brick_quadrants[q], (qx, qy))
                elif tile == TileType.STEEL:
                    self.field_surface.blit(assets.tile_surfaces["steel"], (x, y))
                elif tile == TileType.WATER:
                    self.field_surface.blit(assets.tile_surfaces["water"], (x, y))
                elif tile == TileType.ICE:
                    self.field_surface.blit(assets.tile_surfaces["ice"], (x, y))

        if self.base:
            base_surf = (
                assets.base_destroyed if self.tilemap.base_destroyed else assets.base_intact
            )
            self.field_surface.blit(base_surf, (self.base.x, self.base.y))

        for tank in self._all_tanks():
            if not tank.alive:
                continue
            if tank.is_spawning and (tank.spawn_timer // 4) % 2 == 0:
                continue
            if tank.flash_timer > 0 and (tank.flash_timer // 4) % 2 == 0:
                continue
            sprites = assets.player_tanks if tank.is_player else assets.enemy_tanks
            sprite = sprites[tank.direction]
            self.field_surface.blit(sprite, (int(tank.x) - 1, int(tank.y) - 1))

        for bullet in self.bullets:
            if not bullet.active:
                continue
            sprites = assets.bullet_enemy if bullet.is_enemy else assets.bullet_player
            surf = sprites[bullet.direction]
            bx = int(bullet.x) - surf.get_width() // 2
            by = int(bullet.y) - surf.get_height() // 2
            self.field_surface.blit(surf, (bx, by))

        for explosion in self.explosions:
            frame = assets.explosion_frames[explosion.sprite_index]
            self.field_surface.blit(frame, (int(explosion.x) - 1, int(explosion.y) - 1))

        for row in range(MAP_TILES):
            for col in range(MAP_TILES):
                if self.tilemap.grass[row][col]:
                    x, y = col * TILE_SIZE, row * TILE_SIZE
                    self.field_surface.blit(assets.tile_surfaces["grass"], (x, y))
