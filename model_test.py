'''
unit tests for model_test.py
tests Bird state transitions, gravity updates, and death mechanics
'''

import unittest
from flappy_model import Bird, PipePair, FlappyState

class TestBird(unittest.TestCase):
    def setUp(self) -> None:
        ''' ensures a new Bird object is created '''
        self.bird = Bird(x_frac = 0.2, y_frac = 0.4)

    # tests

    # tests for flap
    def test_flap_sets_upward_velocity(self) -> None:
        ''' verify that flapping bird sets a negative (upward) velocity when alive '''
        initial_vel = self.bird.velocity()

        self.bird.flap()

        # upward velocity in Pygame is negative
        self.assertEqual(self.bird.velocity(), -0.012)
        self.assertLess(self.bird.velocity(), initial_vel)

    def test_flap_ignored_when_dead(self) -> None:
        ''' verify that dead birds cannot flap or change velocity '''
        self.bird.kill()
        dead_vel = self.bird.velocity()

        # attempting to flap while dead should do nothing
        self.bird.flap()
        self.assertEqual(self.bird.velocity(), dead_vel)

    # tests for kill
    def test_kill_marks_bird_as_not_alive(self) -> None:
        ''' verify that calling kill() changes is_alive() to False '''
        self.assertTrue(self.bird.is_alive())

        self.bird.kill()

        self.assertFalse(self.bird.is_alive())

    def test_kill_calculates_rotation_angle(self) -> None:
        ''' verify that kill() updates theta (rotation angle) based on velocity '''
        # give the bird some downward momentum first
        self.bird.update(display_limit_frac=0.8)
        current_vel = self.bird.velocity()

        self.bird.kill()

        # in flappy_model.py: theta = vel * -20
        expected_theta = current_vel * - 20
        self.assertAlmostEqual(self.bird.angle(), expected_theta, places=5)

    def test_kill_is_idempotent(self) -> None:
        ''' verify that calling kill() muliple times doesn't recalculate theta '''
        self.bird.kill()
        initial_dead_angle = self.bird.angle()

        # calling kill again should be ignored
        self.bird.kill()

        self.assertEqual(self.bird.angle(), initial_dead_angle)

class TestPipePair(unittest.TestCase):
    def setUp(self) -> None:
        # standard pipe created at right edge (x=1.0) with gap centered at 50% screen height
        self.pipe = PipePair(x_frac = 1.0, gap_y_frac = 0.5, gap_size_frac = 0.2)

    def test_pipe_initial_state(self) -> None:
        ''' verify pipe initializes with correct coordinates and unpassed status '''
        self.assertEqual(self.pipe.x_frac(),  1.0)
        self.assertEqual(self.pipe.gap_y_frac(), 0.5)
        self.assertEqual(self.pipe.gap_size_frac(), 0.2)
        self.assertFalse(self.pipe.is_passed())

    def test_pipe_move_decreases_x_position(self) -> None:
        ''' verify move() correctly shifts pipe leftward across the screen '''
        speed = 0.005
        self.pipe.move(speed)

        self.assertAlmostEqual(self.pipe.x_frac(), 0.995, places = 5)

    def test_mark_passed(self) -> None:
        ''' verify mark_passed updates the internal flag '''
        self.pipe.mark_passed()
        self.assertTrue(self.pipe.is_passed())


class TestFlappyState(unittest.TestCase):

    def setUp(self) -> None:
        self.state = FlappyState(ground_level_frac = 0.8)

    # ------------------------------------------------------------------
    # Game State & Start Tests
    # ------------------------------------------------------------------

    def test_initial_game_state(self) -> None:
        """Verify new game begins unstarted, with zero score and no pipes."""
        self.assertFalse(self.state.is_started())
        self.assertFalse(self.state.is_game_over())
        self.assertEqual(self.state.score(), 0)
        self.assertEqual(len(self.state.pipes()), 0)

    def test_trigger_flap_starts_game(self) -> None:
        """First click/flap should start the game and play jump cue."""
        sound_triggered = self.state.trigger_flap()

        self.assertTrue(sound_triggered)
        self.assertTrue(self.state.is_started())

    # ------------------------------------------------------------------
    # Pipe Spawning & Passage Tests
    # ------------------------------------------------------------------

    def test_spawn_pipe_adds_to_list(self) -> None:
        """Verify spawn_pipe creates a new PipePair at the right screen edge."""
        self.state.spawn_pipe()
        pipes = self.state.pipes()

        self.assertEqual(len(pipes), 1)
        self.assertEqual(pipes[0].x_frac(), 1.0)

    def test_scoring_when_bird_passes_pipe(self) -> None:
        """Verify bird increments score and triggers point event when passing pipe."""
        self.state.start_game()

        # Position a pipe directly behind the bird (Bird default x_frac = 0.2)
        # Pipe width is 0.18, so x_frac = 0.01 puts pipe end at 0.19 (behind bird x=0.2)
        pipe = PipePair(x_frac = 0.01, gap_y_frac = 0.4, gap_size_frac = 0.2)
        self.state.pipes().append(pipe)

        events = self.state.update(current_time_ms = 1000)

        self.assertEqual(self.state.score(), 1)
        self.assertTrue(events["point"])
        self.assertTrue(pipe.is_passed())

    # ------------------------------------------------------------------
    # Collision Tests
    # ------------------------------------------------------------------

    def test_pipe_collision_kills_bird(self) -> None:
        """Verify bird entering top/bottom pipe bounds triggers hit event and kills bird."""
        self.state.start_game()

        # Place pipe right on top of bird (x=0.2) with gap far away from bird (y=0.4)
        colliding_pipe = PipePair(x_frac = 0.15, gap_y_frac = 0.9, gap_size_frac = 0.1)
        self.state.pipes().append(colliding_pipe)

        events = self.state.update(current_time_ms = 1000)

        self.assertTrue(events["hit"])
        self.assertFalse(self.state.bird().is_alive())

    def test_ground_collision_triggers_game_over(self) -> None:
        """Verify dropping to or past ground level ends the game."""
        self.state.start_game()

        # Force bird down to ground level
        bird = self.state.bird()
        bird._y_frac = 0.8  # Matches set ground_level_frac

        events = self.state.update(current_time_ms = 1000)

        self.assertTrue(events["hit"])
        self.assertTrue(self.state.is_game_over())

    def test_offscreen_pipe_cleanup(self) -> None:
        """Verify pipes that travel off the left edge (x <= -0.2) are purged."""
        self.state.start_game()

        offscreen_pipe = PipePair(x_frac = -0.25, gap_y_frac = 0.5)
        self.state.pipes().append(offscreen_pipe)

        self.state.update(current_time_ms = 1000)

        self.assertEqual(len(self.state.pipes()), 0)


if __name__ == '__main__':
    unittest.main()
