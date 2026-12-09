"""The simulator's true velocity must be the integral of its true acceleration (what an IMU
measures), including after landing: the rebound used to be zeroed without an acceleration."""
import numpy as np
import pytest

from helmet_sim.simulator import simulate


@pytest.mark.parametrize("scenario", ["fall_from_height_worn", "helmet_drop"])
def test_velocity_is_integral_of_acceleration_after_landing(scenario):
    T = simulate(scenario, seed=0).truth
    v_int = T.v[0] + np.concatenate([[np.zeros(3)], np.cumsum(T.a_w[:-1], axis=0) / T.fs])
    assert np.abs(T.v - v_int).max() < 0.02          # m/s; was ~1.2 m/s for a fall
    assert np.linalg.norm(T.v[-1]) < 1e-3            # and it ends at rest
