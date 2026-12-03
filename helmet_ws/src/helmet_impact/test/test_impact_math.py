"""Unit tests for impact_math (run with: colcon test --packages-select helmet_impact)."""

from helmet_impact import impact_math as im
import numpy as np
import pytest

R = 0.12  # shell radius, m

# Same sourced thresholds as config/sensor_layout.yaml
THRESHOLDS = {
    'minor_g': 65.5, 'minor_rot': 4368.3, 'minor_hic': 67.9,
    'moderate_g': 96.0, 'moderate_rot': 7235.0, 'moderate_hic': 160.0,
    'severe_hic': 1000.0, 'severe_si': 1200.0, 'severe_bric': 1.0, 'severe_icp': 237.0,
}

# Small test layout: crown, front, and back sensors, plus one beside the front sensor.
POSITIONS = np.array([
    [0.0, 0.0, R],                 # 0 crown
    [R, 0.0, 0.0],                 # 1 front
    [-R, 0.0, 0.0],                # 2 back
    [R * np.cos(0.5), R * np.sin(0.5), 0.0],  # 3 front, ~0.06 m left of sensor 1
])


def test_fibonacci_layout_cut():
    """
    The N=15 Fibonacci lattice cut at -20 deg keeps i = 7 .. -2 (10 sensors).

    Every kept sensor must lie on the shell and above the cut, and the top
    sensor must match lat = arcsin(2i/P), lon = 2 pi i / phi for i = 7.
    """
    positions, lattice_i, areas = im.fibonacci_layout(15, [R, R, R], -20.0)

    assert list(lattice_i) == list(range(7, -3, -1))
    assert np.allclose(np.linalg.norm(positions, axis=1), R)
    assert np.all(positions[:, 2] >= R * np.sin(np.radians(-20.0)) - 1e-12)

    lat = np.arcsin(14 / 15)
    lon = 2 * np.pi * 7 / ((1 + np.sqrt(5)) / 2)
    expected = R * np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    assert np.allclose(positions[0], expected)

    # Sphere: every point covers 4 pi R^2 / P (near-equal area)
    assert np.allclose(areas, 4 * np.pi * R ** 2 / 15)

    with pytest.raises(ValueError):
        im.fibonacci_layout(16, [R, R, R], -20.0)  # lattice needs an odd count


def test_ellipsoid_shell_geometry():
    """
    Helmet dimensions are variable: the layout follows an ellipsoid shell.

    On an ellipsoid the sensors sit on the surface, the per-sensor areas of
    the full (uncut) lattice add up to roughly the ellipsoid's surface area,
    and the inward normal at the end of the long axis points straight in.
    """
    axes = np.array([0.15, 0.12, 0.13])
    positions, _, areas = im.fibonacci_layout(201, axes, -90.0)  # no cut
    assert np.allclose(np.sum((positions / axes) ** 2, axis=1), 1.0)

    # Surface area of the ellipsoid by fine numerical integration
    th, ph = np.meshgrid(np.linspace(0, np.pi, 801), np.linspace(0, 2 * np.pi, 1601),
                         indexing='ij')
    a, b, c = axes
    integrand = np.sin(th) * np.sqrt(
        (b * c * np.sin(th) * np.cos(ph)) ** 2 + (a * c * np.sin(th) * np.sin(ph)) ** 2
        + (a * b * np.cos(th)) ** 2)
    true_area = np.trapz(np.trapz(integrand, ph[0], axis=1), th[:, 0])
    assert areas.sum() == pytest.approx(true_area, rel=0.02)

    front = np.array([0.15, 0.0, 0.0])
    assert np.allclose(im.inward_direction(front, axes), [-1.0, 0.0, 0.0])
    assert np.allclose(im.project_to_shell([0.05, 0.0, 0.0], axes), front)


def test_cfc_filter():
    """
    SAE J211 CFC filter: unit DC gain and strong attenuation far above the class.

    A constant passes unchanged; a 5 kHz sine sampled at 50 kHz is mostly
    removed by CFC 180; filtering is skipped when the rate is too low.
    """
    fs = 50000.0
    t = np.arange(0, 0.05, 1 / fs)
    assert np.allclose(im.cfc_filter(np.full_like(t, 3.0), fs, 180), 3.0)

    noise = np.sin(2 * np.pi * 5000 * t)
    out = im.cfc_filter(noise, fs, 180)
    assert np.max(np.abs(out[200:-200])) < 0.01

    slow = np.arange(10.0)
    assert np.array_equal(im.cfc_filter(slow, 1000.0, 1000), slow)  # 1 kHz too slow


def test_accel_moved_from_imu_to_head_cg():
    """
    Rigid-body transfer: spinning at 10 rad/s about z, a point 0.1 m in front.

    The head CG sits 0.1 m behind an IMU that reads zero, so the CG sees the
    centripetal acceleration w^2 r = 10 m/s^2 pointing toward the IMU (+x).
    """
    a_cg = im.accel_at_point([0, 0, 0], [0, 0, 10.0], [0, 0, 0], [-0.1, 0, 0])
    assert np.allclose(a_cg, [10.0, 0.0, 0.0])


def test_tangential_force_from_torque():
    """
    Gyro torque recovers the tangential force at a known COP (Fuss 2024).

    A 100 N tangential force in +z at the front of the head (r = +x R) makes
    torque r x F; tangential_force must return the same 100 N in +z. The
    torque from Euler's equations with no initial spin is I * alpha.
    """
    r = np.array([R, 0.0, 0.0])
    f_t = np.array([0.0, 0.0, 100.0])
    torque = np.cross(r, f_t)
    assert np.allclose(im.tangential_force(torque, r), f_t)

    inertia = [0.016, 0.024, 0.022]
    t = im.body_torque([0, 0, 0], [0, 10.0, 0], 0.001, inertia)  # alpha_y = 1e4 rad/s^2
    assert np.allclose(t, [0.0, 0.024 * 1e4, 0.0])


def test_single_impact_centroid_and_force():
    """
    Two neighbouring sensors form one impact.

    Equal pressure on sensors 1 and 3 should give one cluster whose centroid
    sits on the shell halfway between them, with an inward direction and
    force = total pressure * area.
    """
    pressures = [0.0, 100.0, 0.0, 100.0]
    active = im.active_sensors(pressures, threshold_kpa=20.0)
    clusters = im.cluster_sensors(active, POSITIONS, cluster_radius_m=0.095)

    assert len(clusters) == 1
    assert list(clusters[0]) == [1, 3]

    centroid = im.pressure_centroid(clusters[0], POSITIONS, pressures, shell_semi_axes_m=[R, R, R])
    expected = R * np.array([np.cos(0.25), np.sin(0.25), 0.0])
    assert np.allclose(centroid, expected, atol=1e-9)

    direction = im.inward_direction(centroid)
    assert np.allclose(direction, -expected / R)

    force = im.impact_force(clusters[0], pressures, sensor_area_m2=1e-4)
    assert force == pytest.approx(200e3 * 1e-4)  # 20 N


def test_two_separate_impacts_keep_ids():
    """
    Hits on opposite sides are separate impacts, and their IDs persist.

    Front and back are 0.24 m apart, far beyond the cluster radius. On the
    next sample the same two hits, listed in the other order, should keep
    their original IDs.
    """
    pressures = [0.0, 80.0, 90.0, 0.0]
    active = im.active_sensors(pressures, threshold_kpa=20.0)
    clusters = im.cluster_sensors(active, POSITIONS, cluster_radius_m=0.095)
    assert [list(c) for c in clusters] == [[1], [2]]

    tracker = im.ImpactTracker(match_radius_m=0.05)
    front, back = POSITIONS[1], POSITIONS[2]
    first_ids = tracker.update([front, back])
    assert len(set(first_ids)) == 2

    second_ids = tracker.update([back, front])
    assert second_ids == [first_ids[1], first_ids[0]]


def test_hic_square_pulse_and_severity():
    """
    HIC of a constant pulse has a closed form.

    A 100 g pulse lasting 30 ms: the best 15 ms window is fully inside the
    pulse, so HIC15 = 0.015 * 100^2.5 = 1500, above the severe_hic level (1000).
    """
    dt = 1e-4
    t = np.arange(0.0, 0.05, dt)
    a = np.where((t >= 0.01) & (t <= 0.04), 100.0, 0.0)

    hic15 = im.hic(t, a, max_window_s=0.015)
    assert hic15 == pytest.approx(0.015 * 100.0 ** 2.5, rel=1e-3)

    assert im.severity_class({'g': a.max(), 'hic': hic15}, THRESHOLDS) == 3
    assert im.severity_class({'g': 0.0, 'hic': 0.0}, THRESHOLDS) == 0

    # SI integrates the whole 30 ms pulse: 0.030 * 100^2.5 = 3000
    assert im.severity_index(t, a) == pytest.approx(0.030 * 100.0 ** 2.5, rel=1e-2)


def test_pressure_and_rotation_metrics():
    """
    Pressure estimate depends on direction; BrIC catches rotation-only events.

    At the same 100 g, a front-back hit (longest head axis) gives more coup
    pressure than a side hit. A pure rotation at the critical z rate gives
    BrIC = 1 and is graded severe even though HIC and peak g are low.
    """
    axes = [0.095, 0.075, 0.085]
    a = 100.0 * im.G
    p_front = im.icp_coup_kpa([a, 0.0, 0.0], axes)
    p_side = im.icp_coup_kpa([0.0, a, 0.0], axes)
    assert p_front == pytest.approx(1034.0 * a * 0.095 / 1000.0)
    assert p_front > p_side

    # Using the measured impact location: a hit on the front (+x) pushes the
    # head backward (-x); the coup pressure is the same as the aligned case.
    front_hit = [0.12, 0.0, 0.0]
    p_measured = im.icp_coup_kpa([-a, 0.0, 0.0], axes, impact_location=front_hit)
    assert p_measured == pytest.approx(p_front)
    # Only acceleration along the impact line counts: 45 deg off -> cos 45
    p_oblique = im.icp_coup_kpa([-a / np.sqrt(2), a / np.sqrt(2), 0.0], axes,
                                impact_location=front_hit)
    assert p_oblique == pytest.approx(p_front / np.sqrt(2))
    # Head moving away from the impact side: no coup pressure
    assert im.icp_coup_kpa([a, 0.0, 0.0], axes, impact_location=front_hit) == 0.0

    assert im.bric([0.0, 0.0, 42.87]) == pytest.approx(1.0)
    assert im.severity_class({'g': 25.0, 'hic': 10.0, 'bric': 1.0}, THRESHOLDS) == 3

    # Greenwald 2008 levels: 70 g is above the top-5% cutoff (minor),
    # 100 g is above the 75%-correct-prediction threshold (moderate).
    assert im.severity_class({'g': 70.0}, THRESHOLDS) == 1
    assert im.severity_class({'g': 100.0}, THRESHOLDS) == 2

    # Rotational acceleration: 0 -> 50 rad/s in 5 ms = 10000 rad/s^2
    assert im.peak_rot_accel([0.0, 0.005], [[0, 0, 0], [0, 50.0, 0]]) == pytest.approx(1e4)


def test_fit_location_finds_hit_between_sensors():
    """
    The location fit lands on a hit that sits between sensors.

    Pressures are made from a smooth bump centred between sensors on the real
    10-sensor layout. The centroid is pulled toward the nearest sensors; the
    fit should recover the true direction almost exactly.
    """
    layout, _, _ = im.fibonacci_layout(15, [R, R, R], -20.0)
    true_dir = im.unit_vector([0.6, 0.5, 0.4])
    angle = np.arccos(np.clip(layout @ true_dir / R, -1, 1))
    pressures = 300.0 * np.exp(-angle ** 2 / (2 * np.radians(30.0) ** 2))

    group = im.active_sensors(pressures, 20.0)
    centroid = im.pressure_centroid(group, layout, pressures, [R, R, R])
    direction, sigma_deg, misfit = im.fit_location(list(range(len(layout))), layout, pressures,
                                                   centroid)

    def error_deg(d):
        return np.degrees(np.arccos(np.clip(np.dot(im.unit_vector(d), true_dir), -1, 1)))

    assert error_deg(direction) < 0.5
    assert sigma_deg == pytest.approx(30.0, abs=0.5)
    assert misfit < 0.01
    assert error_deg(centroid) > error_deg(direction)


def test_fit_location_needs_four_sensors():
    """With fewer sensors than unknowns the fit gives up (caller uses the centroid)."""
    assert im.fit_location([0, 1, 3], POSITIONS, [0.0, 50.0, 0.0, 40.0], POSITIONS[1]) is None


def test_split_sensors_by_impact():
    """Every sensor goes to the closest hit (back sensor: 90 deg from crown, 180 from front)."""
    regions = im.split_sensors_by_impact([POSITIONS[0], POSITIONS[1]], POSITIONS)
    assert regions == [[0, 2], [1, 3]]


def test_fit_location_starting_on_a_sensor_below_the_rim():
    """
    The fit still works when it starts exactly on a sensor (one pressed sensor).

    A hit below the lowest sensor presses mostly one sensor, so the centroid is
    that sensor's position. Starting there used to make the fit fail.
    """
    layout, _, _ = im.fibonacci_layout(15, [R, R, R], -20.0)
    true_dir = im.unit_vector([0.04, 0.32, -0.95])          # 71 deg below level
    angle = np.arccos(np.clip(layout @ true_dir / R, -1, 1))
    pressures = 4000.0 * np.exp(-angle ** 2 / (2 * np.radians(25.0) ** 2))
    start = layout[int(np.argmax(pressures))]
    result = im.fit_location(list(range(len(layout))), layout, pressures, start)
    assert result is not None
    error = np.degrees(np.arccos(np.clip(np.dot(result[0], true_dir), -1, 1)))
    assert error < 1.0
