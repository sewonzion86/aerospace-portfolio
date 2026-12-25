"""Checks of the model. Run with: python -m unittest -v"""
import unittest
import numpy as np
import multirotor as m


class Model(unittest.TestCase):
    def test_mixer_returns_the_requested_force_and_moments(self):
        want = np.array([m.M * m.G, 0.02, -0.03, 0.004])
        for n in (4, 6, 8):
            B = m.allocation(n)
            np.testing.assert_allclose(B @ (np.linalg.pinv(B) @ want), want, atol=1e-12)

    def test_hover_is_an_equilibrium(self):
        np.testing.assert_allclose(m.derivatives(np.zeros(12), m.M * m.G, np.zeros(3)), 0, atol=1e-12)

    def test_free_fall(self):
        self.assertAlmostEqual(m.derivatives(np.zeros(12), 0, np.zeros(3))[8], m.G)

    def test_nose_up_accelerates_backwards_and_right_roll_to_the_right(self):
        x = np.zeros(12)
        x[4] = 0.1
        self.assertLess(m.derivatives(x, m.M * m.G, np.zeros(3))[6], 0)
        x[3:5] = 0.1, 0
        self.assertGreater(m.derivatives(x, m.M * m.G, np.zeros(3))[7], 0)

    def test_both_vehicles_follow_the_same_path(self):
        a, b = (m.simulate(n, t_end=4)[1] for n in (4, 6))
        np.testing.assert_allclose(a, b, atol=1e-9)

    def test_position_loop_arrives_and_stops(self):
        x = m.simulate(4, command=(1, 0, 0, 0.2), goto=(3, 2), t_end=14)[1]
        np.testing.assert_allclose(x[-1, :3], [3, 2, -1], atol=0.02)


if __name__ == "__main__":
    unittest.main()
