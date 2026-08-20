'''
handles the user interface: window initialization, asset loading, event loops, and Pygame drawing
'''

import random
import pygame
import flappy_model


class FlappyGame:
    def __init__(self):
        self._running = True
        self._state = flappy_model.FlappyState()
        self._screen_size = (288, 512)
        self._surface: pygame.Surface = pygame.display.set_mode((288, 512))
        self._last_spawn_time = 0
        self._spawn_frequency_ms = 1600

    def get_size(self) -> tuple[int, int]:
        width, height = self._screen_size
        return width, height

    def run(self) -> None:
        pygame.init()
        pygame.mixer.init()

        # Window setup
        self._surface = pygame.display.set_mode(
            self._screen_size, pygame.NOFRAME | pygame.SCALED
        )
        pygame.display.set_caption("Grumpy Bird")

        self._load_assets()
        clock = pygame.time.Clock()

        while self._running:
            clock.tick(60)
            current_time = pygame.time.get_ticks()

            self._handle_events()
            self._update_game_logic(current_time)
            self._redraw()

        pygame.quit()

    def _load_assets(self) -> None:
        """Loads and caches audio/images."""
        # Sounds
        self._wing_fx = pygame.mixer.Sound("Sounds/wing.wav")
        self._hit_fx = pygame.mixer.Sound("Sounds/hit.wav")
        self._die_fx = pygame.mixer.Sound("Sounds/die.wav")
        self._point_fx = pygame.mixer.Sound("Sounds/point.wav")

        # Static Visuals
        self._bg_img = pygame.image.load("Assets/background-day.png").convert()
        self._base_img = pygame.image.load("Assets/base.png").convert_alpha()
        self._pipe_img = pygame.image.load("Assets/pipe-green.png").convert_alpha()
        self._gameover_img = pygame.image.load("Assets/gameover.png").convert_alpha()
        self._logo_img = pygame.image.load("Assets/flappybird.png").convert_alpha()
        self._logo_img = pygame.transform.scale(self._logo_img, (200, 80))

        # Bird Frames
        bird_color = random.choice(["red", "blue", "yellow"])
        self._bird_imgs = [
            pygame.image.load(f"Assets/Grumpy/{bird_color}{i}.png").convert_alpha()
            for i in range(1, 4)
        ]

        # Score Digits
        self._digit_imgs = [
            pygame.image.load(f"Assets/Score/{i}.png").convert_alpha()
            for i in range(10)
        ]

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    self._running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self._state.is_game_over():
                    # Reset game state on click after death
                    self._state = flappy_model.FlappyState()
                else:
                    if self._state.trigger_flap():
                        self._wing_fx.play()

    def _update_game_logic(self, current_time: int) -> None:
        if self._state.is_started() and not self._state.is_game_over():
            if current_time - self._last_spawn_time >= self._spawn_frequency_ms:
                self._state.spawn_pipe()
                self._last_spawn_time = current_time

        events = self._state.update(current_time)

        # Trigger audio effects from state updates
        if events["hit"]:
            self._hit_fx.play()
            self._die_fx.play()
        if events["point"]:
            self._point_fx.play()

    def _redraw(self) -> None:
        width, height = self.get_size()

        # 1. Background
        scaled_bg = pygame.transform.scale(self._bg_img, (width, height))
        self._surface.blit(scaled_bg, (0, 0))

        # 2. Pipes
        self._draw_pipes(width, height)

        # 3. Moving Base/Ground
        base_y = int(height * 0.8)
        self._surface.blit(
            pygame.transform.scale(self._base_img, (width, height - base_y)),
            (0, base_y),
        )

        # 4. Characters & UI Overlays
        if not self._state.is_started():
            self._surface.blit(self._logo_img, (width // 2 - 100, height // 4))

        self._draw_bird(width, height)
        self._draw_score(width)

        if self._state.is_game_over():
            self._surface.blit(
                self._gameover_img,
                (width // 2 - self._gameover_img.get_width() // 2, height // 3),
            )

        pygame.display.flip()

    def _draw_bird(self, width: int, height: int) -> None:
        bird = self._state.bird()

        idx = bird.anim_index() if callable(bird.anim_index) else bird.anim_index

        raw_img = self._bird_imgs[idx]

        #raw_img = self._bird_imgs[bird.anim_index]
        rotated_img = pygame.transform.rotate(raw_img, bird.angle())

        center_x = bird.x_frac() * width
        center_y = bird.y_frac() * height
        rect = rotated_img.get_rect(center=(center_x, center_y))

        self._surface.blit(rotated_img, rect)

    def _draw_pipes(self, width: int, height: int) -> None:
        for pipe in self._state.pipes():
            x_pixel = pipe.x_frac() * width
            gap_center_y = pipe.gap_y_frac() * height
            half_gap = (pipe.gap_size_frac() * height) / 2

            # Top inverted pipe
            flipped_pipe = pygame.transform.flip(self._pipe_img, False, True)
            top_rect = flipped_pipe.get_rect(
                bottomleft=(x_pixel, gap_center_y - half_gap)
            )
            self._surface.blit(flipped_pipe, top_rect)

            # Bottom pipe
            bottom_rect = self._pipe_img.get_rect(
                topleft=(x_pixel, gap_center_y + half_gap)
            )
            self._surface.blit(self._pipe_img, bottom_rect)

    def _draw_score(self, width: int) -> None:
        score_str = str(self._state.score())
        total_width = sum(self._digit_imgs[int(d)].get_width() for d in score_str)
        start_x = (width - total_width) // 2

        current_x = start_x
        for char in score_str:
            img = self._digit_imgs[int(char)]
            self._surface.blit(img, (current_x, 40))
            current_x += img.get_width()


if __name__ == "__main__":
    FlappyGame().run()