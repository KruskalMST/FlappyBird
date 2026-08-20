'''
contains all pure game logic, object states, and collision rules
'''

import random

class Bird:
    def __init__(self, x_frac: float = 0.2, y_frac: float = 0.4):
        self._x_frac = x_frac
        self._y_frac = y_frac
        self._vel = 0.0
        self._alive = True
        self._theta = 0.0
        self._anim_index = 0
        self._anim_counter = 0

    @property
    def anim_index(self) -> int:
        """Returns the current animation frame index (0, 1, or 2)."""
        return self._anim_index

    def x_frac(self) -> float:
        return self._x_frac

    def y_frac(self) -> float:
        return self._y_frac

    def velocity(self) -> float:
        return self._vel

    def is_alive(self) -> bool:
        return self._alive

    def angle(self) -> float:
        return self._theta

    def anim_index(self) -> int:
        return self._anim_index

    def flap(self) -> None:
        ''' triggers upward impulse if alive '''
        if self._alive:
            self._vel = -0.012

    def kill(self) -> None:
        ''' sets the bird into a dead state '''
        if self._alive:
            self._alive = False
            self._theta = self._vel * - 20

    def update(self, display_limit_frac: float) -> None:
        ''' updates physics, rotation, and animation state '''
        # gravity update
        self._vel += 0.0006
        if self._vel > 0.018:
            self._vel = 0.018

        if self._y_frac + self._vel <= display_limit_frac:
            self._y_frac += self._vel
        else:
            self._y_frac = display_limit_frac

        # state updates:
        if self._alive:
            self._theta = self._vel * -150
            self._advance_animation()
        else:
            if self._y_frac < display_limit_frac:
                self._theta -= 4

    def _advance_animation(self) -> None:
        self._anim_counter += 1
        if self._anim_counter > 5:
            self._anim_counter = 0
            self.anim_index = (self._anim_index + 1) % 3

class PipePair:
    def __init__(self, x_frac: float, gap_y_frac: float, gap_size_frac: float = 0.2):
        self._x_frac = x_frac
        self._gap_y_frac = gap_y_frac
        self._gap_size_frac = gap_size_frac
        self._passed = False

    def x_frac(self) -> float:
        return self._x_frac

    def gap_y_frac(self) -> float:
        return self._gap_y_frac

    def gap_size_frac(self) -> float:
        return self._gap_size_frac

    def is_passed(self) -> bool:
        return self._passed

    def mark_passed(self) -> None:
        self._passed = True

    def move(self, speed_frac: float) -> None:
        self._x_frac -= speed_frac

class FlappyState:
    def __init__(self, ground_level_frac: float = 0.8):
        self._ground_level_frac = ground_level_frac
        self._bird = Bird()
        self._pipes: list[PipePair] = []
        self._score = 0
        self._game_started = False
        self._game_over = False
        self._last_pipe_ticks = 0

    def bird(self) -> Bird:
        return self._bird

    def pipes(self) -> list[PipePair]:
        return self._pipes

    def score(self) -> int:
        return self._score

    def is_started(self) -> bool:
        return self._game_started

    def is_game_over(self) -> bool:
        return self._game_over

    def start_game(self) -> None:
        self._game_started = True
        self._game_over = False

    def trigger_flap(self) -> bool:
        ''' flaps bird; returns True if jump sound should play '''
        if not self._game_started:
            self.start_game()
            self._bird.flap()
            return True
        elif self._bird.is_alive():
            self._bird.flap()
            return True
        return False

    def spawn_pipe(self) -> None:
        # gap center randomized between 30% and 60% height
        gap_y = random.uniform(0.3, 0.6)
        self._pipes.append(PipePair(x_frac=1.0, gap_y_frac=gap_y))

    def update(self, current_time_ms: int) -> dict[str, bool]:
        '''
        advances full game state frame-by-frame
        returns event triggers (ex, sound cues)
        '''

        events = {"point": False, "hit": False}

        if not self._game_started or self._game_over:
            return events

        # update bird
        self._bird.update(self._ground_level_frac)

        # ground collision check
        if self._bird.y_frac() >= self._ground_level_frac:
            if self._bird.is_alive():
                events["hit"] = True
                self._bird.kill()
            self._game_over = True

        # move and clean pipes
        speed = 0.005
        for pipe in self._pipes:
            pipe.move(speed)

        # remove off-screen pipes
        self._pipes = [p for p in self._pipes if p.x_frac() > -0.2]

        # pipe pass & scoring logic
        pipe_width = 0.18
        bird_x = self._bird.x_frac()
        bird_y = self._bird.y_frac()
        for pipe in self._pipes:

            if not pipe.is_passed() and self._bird.is_alive():
                if bird_x > pipe.x_frac() + pipe_width:
                    pipe.mark_passed()
                    self._score += 1
                    events["point"] = True

            # standard bounding-box pipe collision
            pipe_left = pipe.x_frac()
            pipe_right = pipe.x_frac() + pipe_width
            if pipe_left <= bird_x <= pipe_right:
                top_pipe_bottom = pipe.gap_y_frac() - (pipe.gap_size_frac() / 2)
                bottom_pipe_top = pipe.gap_y_frac() + (pipe.gap_size_frac() / 2)

                if bird_y <= top_pipe_bottom or bird_y >= bottom_pipe_top:
                    if self._bird.is_alive():
                        events["hit"] = True
                        self._bird.kill()

        return events

