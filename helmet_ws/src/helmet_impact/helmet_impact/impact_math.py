# impact_math.py - the math for the helmet impact node (no ROS code in here).
#
# Directions used everywhere (the "helmet frame"):
#   origin = centre of the head
#   x = forward, y = left, z = up
# Every point or vector is a numpy array [x, y, z].
# Pressures are in kPa, lengths in m, forces in N, accelerations in m/s^2 unless noted.

from functools import lru_cache
import math

import numpy as np
from scipy.signal import butter, filtfilt

G = 9.80665  # gravity, m/s^2


# ---------------------------------------------------------------------------
# Sensor layout
# ---------------------------------------------------------------------------

def fibonacci_layout(n_lattice, shell_semi_axes_m, min_elevation_deg):
    # Spread n_lattice points evenly over a ball, then stretch the ball into the
    # helmet shape and throw away the points below the helmet's bottom edge.
    #
    # Even spread: Fibonacci lattice, Gonzalez (2010) Eqs. 2-4. n_lattice must be
    # odd (n_lattice = 2n + 1). Point i (i = n down to -n) is at
    #   latitude  = asin(2i / n_lattice)          (how high up the ball)
    #   longitude = 2*pi*i / golden_ratio         (how far around)
    # Gonzalez shows every point gets almost the same share of the ball's surface.
    #
    # Returns: positions (one [x, y, z] per sensor, measured from the shell centre),
    #          lattice_i (which i each sensor came from),
    #          areas (how much shell surface each sensor stands for, m^2).
    if n_lattice % 2 == 0:
        raise ValueError('Fibonacci lattice needs an odd number of points (2n + 1)')

    a, b, c = shell_semi_axes_m      # helmet half-lengths: front-back, side, up
    n = (n_lattice - 1) // 2
    golden_ratio = (1 + math.sqrt(5)) / 2

    positions = []
    lattice_i = []
    areas = []

    for i in range(n, -n - 1, -1):   # top of the ball first
        lat = math.asin(2 * i / n_lattice)
        lon = 2 * math.pi * i / golden_ratio

        # point on a ball of radius 1
        ux = math.cos(lat) * math.cos(lon)
        uy = math.cos(lat) * math.sin(lon)
        uz = math.sin(lat)

        # stretch the ball into the helmet shape
        x = a * ux
        y = b * uy
        z = c * uz

        # skip points below the helmet's bottom edge
        elevation = math.degrees(math.atan2(z, math.hypot(x, y)))
        if elevation < min_elevation_deg:
            continue

        # On the radius-1 ball every point covers 4*pi / n_lattice of surface.
        # Stretching makes some patches bigger than others; Nanson's formula
        # (Holzapfel 2000, Ch. 2) gives the stretch factor for this patch:
        #   a*b*c * sqrt((ux/a)^2 + (uy/b)^2 + (uz/c)^2)
        stretch = a * b * c * math.sqrt((ux / a) ** 2 + (uy / b) ** 2 + (uz / c) ** 2)
        area = (4 * math.pi / n_lattice) * stretch

        positions.append([x, y, z])
        lattice_i.append(i)
        areas.append(area)

    return np.array(positions), np.array(lattice_i), np.array(areas)


def nearest_neighbour_spacing(positions):
    # For each sensor, find the distance to its closest neighbour.
    # Return the biggest of those (the widest gap between neighbours).
    biggest_gap = 0.0
    for i in range(len(positions)):
        closest = math.inf
        for j in range(len(positions)):
            if i == j:
                continue
            d = np.linalg.norm(positions[i] - positions[j])
            closest = min(closest, d)
        if closest != math.inf:
            biggest_gap = max(biggest_gap, closest)
    return biggest_gap


# ---------------------------------------------------------------------------
# Finding impacts in the pressure readings
# ---------------------------------------------------------------------------

def active_sensors(pressures, threshold_kpa):
    # IDs of the sensors that are being pressed (reading at or above the threshold)
    active = []
    for sensor_id in range(len(pressures)):
        if pressures[sensor_id] >= threshold_kpa:
            active.append(sensor_id)
    return active


def cluster_sensors(active, positions, cluster_radius_m):
    # Group the pressed sensors into separate impacts, like connect-the-dots:
    # two pressed sensors closer than cluster_radius_m are part of the same hit,
    # and so is anything connected to them through other pressed sensors.
    # Returns a list of groups; each group is a sorted list of sensor IDs.
    not_grouped = list(active)
    groups = []

    while len(not_grouped) > 0:
        # start a new group with any sensor that is left
        start = not_grouped.pop(0)
        group = [start]
        to_check = [start]

        # keep adding neighbours of sensors already in the group
        while len(to_check) > 0:
            current = to_check.pop()
            for other in list(not_grouped):
                d = np.linalg.norm(positions[current] - positions[other])
                if d <= cluster_radius_m:
                    not_grouped.remove(other)
                    group.append(other)
                    to_check.append(other)

        groups.append(sorted(group))

    groups.sort(key=lambda g: g[0])   # order groups by their lowest sensor ID
    return groups


def project_to_shell(point, shell_semi_axes_m, shell_center_m=(0.0, 0.0, 0.0)):
    # Slide a point straight out (or in) from the shell centre until it sits
    # exactly on the helmet surface.
    a, b, c = shell_semi_axes_m
    center = np.array(shell_center_m, dtype=float)
    x, y, z = np.array(point, dtype=float) - center

    # A point is on the surface when (x/a)^2 + (y/b)^2 + (z/c)^2 = 1.
    # Dividing by the square root of that sum scales it onto the surface.
    size = math.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2)
    if size == 0:
        return np.array(point, dtype=float)
    return center + np.array([x, y, z]) / size


def pressure_centroid(group, positions, pressures, shell_semi_axes_m=None,
                      shell_center_m=(0.0, 0.0, 0.0)):
    # Where the hit is centred (the centre of pressure): the average position of
    # the sensors in the group, where sensors pressed harder count more.
    # (Cutkosky, Howe & Provancher 2008, "Force and Tactile Sensors", Springer
    # Handbook of Robotics, Ch. 19.)
    total_pressure = 0.0
    weighted_sum = np.zeros(3)
    for sensor_id in group:
        weighted_sum = weighted_sum + pressures[sensor_id] * positions[sensor_id]
        total_pressure = total_pressure + pressures[sensor_id]
    centroid = weighted_sum / total_pressure

    # The average of points on a curved surface ends up slightly inside it,
    # so push it back out onto the helmet surface.
    if shell_semi_axes_m is not None:
        centroid = project_to_shell(centroid, shell_semi_axes_m, shell_center_m)
    return centroid


def impact_force(group, pressures, sensor_area_m2):
    # Force = pressure x area, added up over the sensors in the group
    # (Cutkosky, Howe & Provancher 2008, Ch. 19).
    # sensor_area_m2 is either one number for every sensor, or a list with one
    # area per sensor.
    force = 0.0
    for sensor_id in group:
        if np.ndim(sensor_area_m2) == 0:
            area = sensor_area_m2
        else:
            area = sensor_area_m2[sensor_id]
        pressure_pa = pressures[sensor_id] * 1000   # kPa -> Pa
        force = force + pressure_pa * area
    return force


def unit_vector(vec):
    # Same direction, length 1 (zeros stay zeros)
    v = np.array(vec, dtype=float)
    length = np.linalg.norm(v)
    if length == 0:
        return v
    return v / length


def split_sensors_by_impact(centroids, positions, shell_center_m=(0.0, 0.0, 0.0)):
    # Give every sensor to the impact whose centre is closest to it (by angle seen
    # from the shell centre). The quiet sensors around a hit still say something
    # about where it is, so the location fit and the force use them too.
    # Returns one list of sensor IDs per impact.
    regions = [[] for _ in centroids]
    if len(centroids) == 0:
        return regions
    center = np.array(shell_center_m, dtype=float)
    hit_dirs = np.array([unit_vector(np.array(c) - center) for c in centroids])
    for sensor_id in range(len(positions)):
        d = unit_vector(positions[sensor_id] - center)
        closest = int(np.argmax(hit_dirs @ d))     # biggest cosine = smallest angle
        regions[closest].append(sensor_id)
    return regions


_GRID = None


def _sphere_grid(n=401):
    # n directions spread evenly over the whole sphere (same Fibonacci lattice as
    # the sensors), made once and reused
    global _GRID
    if _GRID is None:
        _GRID, _, _ = fibonacci_layout(n, [1.0, 1.0, 1.0], -90.0)
    return _GRID


def fit_location(sensor_ids, positions, pressures, start_location,
                 shell_center_m=(0.0, 0.0, 0.0), sigma_bounds_deg=(5.0, 90.0)):
    # A more precise hit location than the centroid.
    #
    # Why: with only 10 sensors about 60 degrees apart, the pressure-weighted
    # average gets pulled toward whichever sensors happen to be nearest, so a hit
    # between sensors is reported on top of one of them.
    #
    # How: a hit pushes hardest at the contact point and less and less further
    # away. Model that as a smooth bump that depends on the angle from the contact
    # point:
    #   p_i = A * exp(-angle_i^2 / (2 sigma^2))
    # and find the contact direction, height A and width sigma that best match
    # every sensor's reading (least squares). Quiet sensors count too: a sensor
    # reading zero says "the hit is not near me". sigma is fitted, not assumed.
    #
    # Needs at least 4 sensors (4 unknowns). Returns (unit direction from the
    # shell centre, sigma in degrees, misfit), or None if there is not enough data
    # or the fit fails; then use the centroid. misfit = size of what the bump does
    # not explain / size of the readings (0 = perfect; used to tell one hit from two).
    from scipy.optimize import least_squares

    if len(sensor_ids) < 4:
        return None
    center = np.array(shell_center_m, dtype=float)
    dirs = np.array([unit_vector(positions[s] - center) for s in sensor_ids])
    p = np.array([pressures[s] for s in sensor_ids], dtype=float)
    if np.max(p) <= 0:
        return None

    def direction(az, el):
        return np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az),
                         math.sin(el)])

    def misfit(x):
        az, el, height, sigma = x
        u = direction(az, el)
        # angle via atan2 (stays accurate near 0, where arccos does not)
        angle = np.arctan2(np.linalg.norm(np.cross(dirs, u), axis=1), dirs @ u)
        return height * np.exp(-angle ** 2 / (2 * sigma ** 2)) - p

    lo, hi = (math.radians(b) for b in sigma_bounds_deg)

    # Starting point: try ~400 directions spread over the whole head (plus
    # start_location) and a few bump widths, and start from the one that matches
    # best. (For a fixed direction and width the best height has a formula: it is
    # a straight-line fit.) Starting from the nearest sensor instead can leave the
    # fit stuck next to that sensor.
    best_start, best_err = None, np.inf
    start_dir = unit_vector(np.array(start_location, dtype=float) - center)
    grid = np.vstack([_sphere_grid(), start_dir])
    cos_grid = np.clip(grid @ dirs.T, -1.0, 1.0)              # directions x sensors
    angle_grid = np.arccos(cos_grid)
    for sigma_try in (math.radians(15.0), math.radians(25.0), math.radians(40.0)):
        if not lo <= sigma_try <= hi:
            continue
        shape = np.exp(-angle_grid ** 2 / (2 * sigma_try ** 2))
        height = np.maximum((shape @ p) / np.maximum((shape ** 2).sum(axis=1), 1e-12), 0.0)
        err = ((height[:, None] * shape - p) ** 2).sum(axis=1)
        k = int(np.argmin(err))
        if err[k] < best_err:
            best_err = err[k]
            best_start = (grid[k], height[k], sigma_try)
    u0, height0, sigma0 = best_start
    az0 = math.atan2(u0[1], u0[0])
    el0 = math.asin(max(-1.0, min(1.0, u0[2])))
    try:
        best = least_squares(misfit, [az0, el0, height0, sigma0], x_scale='jac',
                             bounds=([-np.inf, -math.pi / 2, 0.0, lo],
                                     [np.inf, math.pi / 2, np.inf, hi]))
    except ValueError:
        return None
    if not best.success:
        return None
    az, el, _, sigma = best.x
    misfit_ratio = float(np.linalg.norm(best.fun) / np.linalg.norm(p))
    return direction(az, el), math.degrees(sigma), misfit_ratio


def inward_direction(location, shell_semi_axes_m=None, shell_center_m=(0.0, 0.0, 0.0)):
    # Direction a hit at `location` pushes: straight into the surface.
    # For a ball this points at the centre. For a stretched (egg-shaped) shell,
    # dividing each coordinate by its half-length squared tilts it the right way:
    #   direction = -(x/a^2, y/b^2, z/c^2), made into length 1
    x, y, z = np.array(location, dtype=float) - np.array(shell_center_m, dtype=float)
    if shell_semi_axes_m is not None:
        a, b, c = shell_semi_axes_m
        x = x / a ** 2
        y = y / b ** 2
        z = z / c ** 2
    length = math.sqrt(x ** 2 + y ** 2 + z ** 2)
    if length == 0:
        return np.zeros(3)
    return -np.array([x, y, z]) / length


# ---------------------------------------------------------------------------
# Rotations and the IMU
# ---------------------------------------------------------------------------

def quat_to_matrix(q):
    # Turn the IMU's orientation (a quaternion x, y, z, w) into a 3x3 rotation
    # matrix. Multiplying a helmet-frame vector by it gives the world-frame vector.
    x, y, z, w = np.array(q, dtype=float) / np.linalg.norm(q)
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def helmet_to_world(vec, q_world_helmet):
    # Rotate a helmet-frame vector into the world frame
    return quat_to_matrix(q_world_helmet) @ np.array(vec, dtype=float)


def linear_accel_helmet(accel_mps2, q_world_helmet, includes_gravity=True):
    # An accelerometer sitting still reads 1 g upward (it feels gravity).
    # To keep only the acceleration from the hit, take gravity out:
    # gravity points down in the world, so rotate it into the helmet frame
    # (transpose = rotate backwards) and subtract it.
    a = np.array(accel_mps2, dtype=float)
    if includes_gravity:
        gravity_world = np.array([0.0, 0.0, G])
        gravity_helmet = quat_to_matrix(q_world_helmet).T @ gravity_world
        a = a - gravity_helmet
    return a


def accel_at_point(accel_imu, omega, alpha, r_imu_to_point):
    # The IMU is not at the centre of the head, and a spinning object's points
    # don't all accelerate the same. Move the reading to the head centre:
    #   a_centre = a_imu + alpha x r + omega x (omega x r)
    #   alpha x r             = extra from the spin speeding up (tangential)
    #   omega x (omega x r)   = extra from going around in a circle (centripetal)
    # r goes from the IMU to the head centre; "x" is the cross product.
    # (Meriam & Kraige, Engineering Mechanics: Dynamics, 3D rigid-body
    # kinematics, relative motion using rotating axes.)
    r = np.array(r_imu_to_point, dtype=float)
    w = np.array(omega, dtype=float)
    tangential = np.cross(alpha, r)
    centripetal = np.cross(w, np.cross(w, r))
    return np.array(accel_imu, dtype=float) + tangential + centripetal


def cfc_filter(x, fs_hz, cfc):
    # Smooth out sensor noise with the SAE J211 CFC filter: a 2-pole Butterworth
    # low-pass run forward and then backward (so the signal is not shifted in
    # time). SAE J211 sets the filter's design frequency to 2.0775 x CFC.
    # x can be one signal, or several signals as columns (e.g. x, y, z).
    # Returns x unchanged if cfc is 0, there are too few samples, or the sample
    # rate is too low for this CFC.
    x = np.array(x, dtype=float)
    design_freq = 2.0775 * cfc
    if cfc <= 0 or len(x) < 10 or design_freq >= fs_hz / 2:
        return x
    b, a = _butter2(design_freq, fs_hz)
    return filtfilt(b, a, x, axis=0)


@lru_cache(maxsize=64)
def _butter2(design_freq, fs_hz):
    # The filter design is the same for every reading at a steady sample rate; designing it
    # once instead of twice per pressure reading was a third of the node's time at 1 kHz.
    return butter(2, design_freq, fs=fs_hz)


# ---------------------------------------------------------------------------
# Torque and sideways (tangential) force - Fuss et al. 2024
# ---------------------------------------------------------------------------

def body_torque(omega_prev, omega, dt, inertia):
    # Twisting effect (torque) on the head from two gyro readings.
    # Rotational version of F = m*a:   torque = I * alpha
    #   alpha (angular acceleration) = change in spin speed / time
    #   I = moment of inertia about x, y, z (how hard the head is to spin)
    # Fuss et al. 2024 Eq. 8 also has a small extra term for an object that is
    # already spinning, omega x (I*omega); it is left out here to keep it simple
    # (it is only a few percent of I*alpha during a hit).
    if dt <= 0:
        return np.zeros(3)
    alpha = (np.array(omega, dtype=float) - np.array(omega_prev, dtype=float)) / dt
    return np.array(inertia, dtype=float) * alpha


def tangential_force(torque, location):
    # Pressure sensors only feel the push straight into the shell. That push
    # goes through the centre, so it can't twist the head. Any twist must come
    # from a sideways (friction) force at the hit point (Fuss et al. 2024, Eq. 1):
    #   torque = r x F_sideways      (r = hit point, from the head centre)
    # Working backwards for F_sideways:
    #   F_sideways = (torque x r) / |r|^2
    # Getting contact force from torque on a known shape is "intrinsic tactile
    # sensing" (Cutkosky, Howe & Provancher 2008, Ch. 19, Fig. 19.7).
    r = np.array(location, dtype=float)
    r_squared = np.dot(r, r)
    if r_squared == 0:
        return np.zeros(3)
    return np.cross(np.array(torque, dtype=float), r) / r_squared


# ---------------------------------------------------------------------------
# Keeping the same ID for the same impact over time
# ---------------------------------------------------------------------------

class ImpactTracker:
    # Each impact keeps its ID from one pressure reading to the next: a new
    # impact centre takes the ID of the closest old one within match_radius_m,
    # otherwise it gets a new ID. IDs go 0..255 and then wrap (uint8 in the msg).

    def __init__(self, match_radius_m):
        self.match_radius_m = match_radius_m
        self.previous = {}   # ID -> impact centre from the last reading
        self.next_id = 0

    def update(self, centroids):
        ids = []
        used = []
        for c in centroids:
            best_id = None
            best_dist = self.match_radius_m
            for old_id, old_c in self.previous.items():
                if old_id in used:
                    continue
                d = np.linalg.norm(np.array(c) - old_c)
                if d <= best_dist:
                    best_dist = d
                    best_id = old_id

            if best_id is None:   # nothing close: it's a new impact
                best_id = self.next_id
                self.next_id = (self.next_id + 1) % 256

            used.append(best_id)
            ids.append(best_id)

        self.previous = {}
        for impact_id, c in zip(ids, centroids):
            self.previous[impact_id] = np.array(c, dtype=float)
        return ids


class ImpactSummaries:
    # Turns the per-reading impacts into ONE summary per real hit (for /impact/location
    # and /impact/force): its strongest moment.
    #
    # Why not just one summary per tracker ID: at the start and end of a hit only
    # the two or three sensors nearest the contact are over the threshold, and they
    # may be just too far apart to be grouped, so for a millisecond one hit looks
    # like two (new IDs), then they merge again. So:
    #   - a new impact joins a hit that is still going on if it is within
    #     merge_angle_deg of it (about one sensor spacing), and
    #   - a hit is only finished once nothing has been seen there for end_gap_s.
    # Impacts that are part of the same hit in the same reading are added together.

    def __init__(self, merge_angle_deg=60.0, end_gap_s=0.01, shell_center_m=(0.0, 0.0, 0.0)):
        self.min_cos = math.cos(math.radians(merge_angle_deg))
        self.end_gap_s = end_gap_s
        self.center = np.array(shell_center_m, dtype=float)
        self.open = []    # hits still going on

    def update(self, t, stamp, impacts, excess):
        # impacts: list of dicts with id, centroid, force, region (this reading).
        # Returns the hits that just finished (dicts: stamp, force, centroid, region,
        # excess, all from the hit's strongest reading).
        touched = {}
        for imp in impacts:
            d = unit_vector(np.array(imp['centroid']) - self.center)
            imp_ids = set(imp.get('ids', [imp['id']]))
            hit = None
            for h in self.open:                       # same tracker ID: same hit
                if imp_ids & h['ids']:
                    hit = h
                    break
            if hit is None:                           # otherwise the closest nearby hit
                best_cos = self.min_cos
                for h in self.open:
                    c = float(np.dot(d, h['direction']))
                    if c >= best_cos:
                        best_cos, hit = c, h
            if hit is None:                           # otherwise a new hit
                hit = {'ids': set(), 'direction': d, 'best': None}
                self.open.append(hit)
            hit['ids'] |= imp_ids
            touched.setdefault(id(hit), (hit, []))[1].append((imp, d))

        for hit, parts in touched.values():
            force = sum(imp['force'] for imp, _ in parts)
            weighted = sum(imp['force'] * d for imp, d in parts)
            direction = unit_vector(weighted) if np.linalg.norm(weighted) > 0 else parts[0][1]
            hit['direction'] = direction
            hit['last_seen'] = t
            if hit['best'] is None or force > hit['best']['force']:
                region = sorted({s for imp, _ in parts for s in imp['region']})
                # centroid of the whole hit: force-weighted, on the shell centre's ray
                radius = np.mean([np.linalg.norm(np.array(imp['centroid']) - self.center)
                                  for imp, _ in parts])
                hit['best'] = {'stamp': stamp, 'force': float(force),
                               'centroid': self.center + radius * direction,
                               'region': region, 'excess': np.array(excess, dtype=float)}

        finished = [h for h in self.open if t - h['last_seen'] > self.end_gap_s]
        self.open = [h for h in self.open if t - h['last_seen'] <= self.end_gap_s]
        return [h['best'] for h in finished]

    def flush(self):
        # finish every hit still going on (e.g. at the end of a recording)
        done = [h['best'] for h in self.open]
        self.open = []
        return done


# ---------------------------------------------------------------------------
# Injury measures
# ---------------------------------------------------------------------------

def hic(times_s, accel_g, max_window_s=0.015):
    # Head Injury Criterion (Greenwald et al. 2008 use HIC15, a 15 ms window).
    # For every time window [t1, t2] up to 15 ms long:
    #   average accel = (area under the accel curve from t1 to t2) / (t2 - t1)
    #   HIC value     = (t2 - t1) * (average accel)^2.5
    # HIC is the biggest value over all windows. Accel in g, time in s.
    t = np.array(times_s, dtype=float)
    a = np.array(accel_g, dtype=float)
    if len(t) < 2:
        return 0.0

    # running area under the curve from the start up to each sample
    # (trapezoids: average height x width)
    running_area = np.concatenate(([0.0], np.cumsum((a[1:] + a[:-1]) / 2 * np.diff(t))))

    # Try every window. Instead of a loop over every start and end sample (too slow
    # at 1000 readings per second), build a table with one row per start sample and
    # one column per window length (in samples), and check the whole table at once
    # with numpy. Same answer, many times faster.
    longest = int(np.max(np.searchsorted(t, t + max_window_s + 1e-12, side='right')
                         - 1 - np.arange(len(t))))
    if longest < 1:
        return 0.0
    start = np.arange(len(t))[:, None]                   # rows: start sample
    end = start + np.arange(1, longest + 1)[None, :]     # columns: end sample
    inside = end < len(t)
    end = np.minimum(end, len(t) - 1)
    width = t[end] - t[start]
    ok = inside & (width > 0) & (width <= max_window_s + 1e-12)
    if not np.any(ok):
        return 0.0
    average = (running_area[end] - running_area[start])[ok] / width[ok]
    positive = average > 0
    if not np.any(positive):
        return 0.0
    return float(np.max(width[ok][positive] * average[positive] ** 2.5))


def severity_index(times_s, accel_g):
    # Gadd Severity Index (formula as given by Greenwald et al. 2008):
    #   SI = area under the curve of accel^2.5   (accel in g, time in s)
    # Unlike HIC there is no window: the whole hit counts.
    t = np.array(times_s, dtype=float)
    if len(t) < 2:
        return 0.0
    a25 = np.maximum(np.array(accel_g, dtype=float), 0.0) ** 2.5
    return float(np.sum((a25[1:] + a25[:-1]) / 2 * np.diff(t)))   # trapezoids


def icp_coup_kpa(accel_helmet_mps2, head_semi_axes_m, brain_density=1034.0,
                 impact_location=None):
    # Estimated brain pressure (kPa) on the side of the head that was hit.
    #
    # Why: Dymek et al. (2021) found brain pressure goes over the injury
    # threshold even when HIC is fine, and that the two don't match.
    #
    # How: when the skull speeds up, the brain (mostly fluid) lags behind and
    # piles up against the side that was hit. Like water in a sloshing bucket,
    # the pressure rises steadily from the middle of the head to that side:
    #   pressure = density x acceleration x distance from the head centre
    # Cadaver tests show the hit side gets high pressure and the opposite side
    # low pressure (Nahum et al. 1977); with head acceleration alone, the middle
    # of the brain barely changes (Mao et al. 2015). So:
    #   p_hit_side = density x (accel along the hit line) x (half the head's width
    #                along that line)
    #
    # The hit line runs from the measured impact point through the head centre.
    # The head is an egg shape (ellipsoid) with half-lengths sx, sy, sz, so its
    # full width L along a direction d = (dx, dy, dz) is
    #   L = 2 / sqrt((dx/sx)^2 + (dy/sy)^2 + (dz/sz)^2)
    sx, sy, sz = head_semi_axes_m
    a = np.array(accel_helmet_mps2, dtype=float)

    # direction of the hit line (pointing into the head)
    if impact_location is not None and np.linalg.norm(impact_location) > 0:
        d = -np.array(impact_location, dtype=float) / np.linalg.norm(impact_location)
    else:
        # no impact measured: use the direction the head is accelerating
        if np.linalg.norm(a) == 0:
            return 0.0
        d = a / np.linalg.norm(a)

    # only the part of the acceleration along the hit line counts
    # (dot product); if the head moves away from the hit side, there's no pressure
    accel_along_line = max(np.dot(a, d), 0.0)

    width = 2 / math.sqrt((d[0] / sx) ** 2 + (d[1] / sy) ** 2 + (d[2] / sz) ** 2)
    pressure_pa = brain_density * accel_along_line * width / 2
    return pressure_pa / 1000   # Pa -> kPa


def bric(peak_omega_rad_s, critical_omega_rad_s=(66.25, 56.45, 42.87)):
    # Brain Injury Criterion (Takhounts et al. 2013, "Development of Brain Injury
    # Criteria (BrIC)", SAE 2013-22-0010): how fast the head spins about each
    # axis compared with a critical speed, combined like a distance:
    #   BrIC = sqrt((wx/wx_crit)^2 + (wy/wy_crit)^2 + (wz/wz_crit)^2)
    # Critical speeds (Takhounts 2013): 66.25, 56.45, 42.87 rad/s about x, y, z.
    # BrIC = 1 means the spin reached the critical level.
    # HIC only uses straight-line acceleration, so it misses spin, which
    # Dymek et al. (2021) note matters most in angled hits.
    total = 0.0
    for k in range(3):
        total = total + (peak_omega_rad_s[k] / critical_omega_rad_s[k]) ** 2
    return math.sqrt(total)


def peak_rot_accel(times_s, omegas_rad_s):
    # Biggest angular acceleration (rad/s^2): change in spin speed / time between
    # gyro readings. Greenwald et al. (2008) use it in their concussion score.
    t = np.array(times_s, dtype=float)
    w = np.array(omegas_rad_s, dtype=float)
    if len(t) < 2:
        return 0.0
    dt = np.diff(t)
    change = np.linalg.norm(np.diff(w, axis=0), axis=1)   # size of each change in spin
    ok = dt > 0
    if not np.any(ok):
        return 0.0
    return float(np.max(change[ok] / dt[ok]))


def severity_class(metrics, thresholds):
    # 0 none, 1 minor, 2 moderate, 3 severe.
    # The answer is the highest level ANY measure reaches, so one measure
    # (like HIC, per Dymek et al. 2021) can't hide a dangerous hit.
    # metrics:    {'g': 70.0, 'hic': 120.0, ...}
    # thresholds: {'minor_g': 65.5, 'severe_hic': 1000.0, ...}
    # A measure with no threshold at a level is not checked at that level.
    for level, number in [('severe', 3), ('moderate', 2), ('minor', 1)]:
        for name, value in metrics.items():
            key = level + '_' + name
            if key in thresholds and value >= thresholds[key]:
                return number
    return 0
