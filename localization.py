"""Localize three labeled rigid markers from separate 1D MRI projections."""
from itertools import permutations, product
from typing import NamedTuple
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares, nnls
from scipy.signal import find_peaks
from scipy.spatial.distance import pdist
from registration import ROBOT_MARKERS

MARKER_RADIUS = 2.5  # The Gd caplets are 5 mm in diameter.


class ProfileFit(NamedTuple):
    points: np.ndarray      # Labeled MRI coordinates, rows M1, M2, M3, in mm.
    amplitudes: np.ndarray  # Signal of each marker, shared by the X, Y and Z projections.
    baselines: np.ndarray   # Background level of each projection.
    split: tuple            # (axis, marker ids) for each shared peak the fit separated.
    bic: float              # Bayesian information criterion of the fit.


def peak_centers(position, signal):
    """Suppress isolated noise and estimate each resolved peak's centre in mm."""
    smooth = gaussian_filter1d(signal, 1.0)
    baseline = np.median(smooth)
    noise = 1.4826 * np.median(np.abs(smooth - baseline))
    peaks, _ = find_peaks(smooth, height=baseline + 4 * noise,
                          prominence=max(0.04, 4 * noise), distance=4)
    if not 1 <= len(peaks) <= 3:
        raise ValueError(f"Expected 1 to 3 resolved peaks, found {len(peaks)}.")
    centers = []
    for peak in peaks:
        window = np.abs(position - position[peak]) <= 3
        weights = np.maximum(signal[window] - np.median(signal), 0)
        centers.append(np.average(position[window], weights=weights))
    return np.array(centers)


def marker_kernel(position, center):
    """Projection of one 5 mm marker onto an axis, integrated over each 1 mm sample.

    A uniform sphere of radius R projects to a profile proportional to R² − u² for
    |u| < R. Integrating over the sample width lets sub-millimetre shifts change the
    sampled profile. The kernel has unit area, so a marker's amplitude is its signal.
    """
    def primitive(u):
        return MARKER_RADIUS**2 * u - u**3 / 3
    low = np.clip(position - 0.5 - center, -MARKER_RADIUS, MARKER_RADIUS)
    high = np.clip(position + 0.5 - center, -MARKER_RADIUS, MARKER_RADIUS)
    return (primitive(high) - primitive(low)) / (4 / 3 * MARKER_RADIUS**3)


def model_profiles(position, points, amplitudes, baselines):
    """Predicted X, Y and Z profiles for markers at points with the given signals."""
    return np.column_stack([
        baselines[axis] + sum(amplitude * marker_kernel(position, point[axis])
                              for amplitude, point in zip(amplitudes, points))
        for axis in range(3)])


def shared_peaks(points):
    """Return (axis, marker ids) for every coordinate shared by several markers."""
    groups = []
    for axis in range(3):
        for value in np.unique(points[:, axis]):
            ids = tuple(int(i) for i in np.flatnonzero(points[:, axis] == value))
            if len(ids) > 1:
                groups.append((axis, ids))
    return groups


def fit_profiles(position, profiles, labeled, split=()):
    """Fit all three projections at once, separating only the shared peaks in split.

    Each marker has one amplitude used on all three axes. The same marker seen by
    the same coil gives the same total signal in every projection, so a marker that
    is resolved on one axis fixes its share of a blended peak on another axis.
    """
    slots = []  # (axis, marker ids) set by one coordinate parameter
    for axis in range(3):
        for value in np.unique(labeled[:, axis]):
            ids = tuple(int(i) for i in np.flatnonzero(labeled[:, axis] == value))
            if (axis, ids) in split:
                slots.extend((axis, (marker,)) for marker in ids)
            else:
                slots.append((axis, ids))
    center = np.array([labeled[ids[0], axis] for axis, ids in slots])

    def unpack(q):
        points = np.empty((3, 3))
        for value, (axis, ids) in zip(q, slots):
            points[list(ids), axis] = value
        return points, q[len(slots):len(slots) + 3], q[len(slots) + 3:]

    def residual(q):
        return (model_profiles(position, *unpack(q)) - profiles).ravel()

    lower = np.r_[center - 6, np.zeros(3), np.full(3, -1.0)]
    upper = np.r_[center + 6, np.full(3, 10.0), np.ones(3)]
    # Start separated markers on either side of the blended peak, in every order.
    orderings = [sorted(set(permutations(np.linspace(-1.5, 1.5, len(ids)))))
                 for _, ids in split]
    best = None
    for orders in product(*orderings):
        shift = {(axis, marker): offset for (axis, ids), order in zip(split, orders)
                 for marker, offset in zip(ids, order)}
        start = [value + (shift.get((axis, ids[0]), 0) if len(ids) == 1 else 0)
                 for value, (axis, ids) in zip(center, slots)]
        fit = least_squares(residual, np.r_[start, np.ones(3), np.median(profiles, axis=0)],
                            bounds=(lower, upper))
        if best is None or fit.cost < best.cost:
            best = fit
    samples, parameters = profiles.size, len(best.x)
    bic = samples * np.log(2 * best.cost / samples) + parameters * np.log(samples)
    return ProfileFit(*unpack(best.x), tuple(split), bic)


def refine(position, profiles, labeled):
    """Decide which blended peaks to separate using the Bayesian information criterion.

    Separating a peak adds a coordinate per extra marker, so the fit must improve
    enough to pay for those parameters. Noise alone does not split a single peak.
    """
    groups = shared_peaks(labeled)
    fits = [fit_profiles(position, profiles, labeled,
                         tuple(group for group, keep in zip(groups, mask) if keep))
            for mask in product((False, True), repeat=len(groups))]
    return min(fits, key=lambda fit: fit.bic)


def label_markers(position, profiles):
    """Return labeled peak-centre coordinates, peak centres, and ranked distance-fit RMS."""
    position = np.asarray(position, dtype=float)
    profiles = np.asarray(profiles, dtype=float)
    if (position.ndim != 1 or len(position) < 7 or profiles.shape != (len(position), 3)
            or not np.all(np.isfinite(profiles)) or not np.allclose(np.diff(position), 1)):
        raise ValueError("Expected three finite profiles on an increasing 1 mm grid.")
    centers = [peak_centers(position, axis) for axis in profiles.T]
    choices = []
    for group in centers:
        # Use each detected centre at least once, allowing unresolved coincidences.
        choices.append([assignment for assignment in product(group, repeat=3)
                        if len(set(assignment)) == len(group)])
    template = pdist(ROBOT_MARKERS)
    ranked = []
    for axes in product(*choices):
        points = np.array(axes).T
        rms = np.sqrt(np.mean((pdist(points) - template)**2))
        ranked.append((rms, points))
    ranked.sort(key=lambda item: item[0])
    # Reflection along a two-peak axis preserves every intermarker distance.
    # Fit one relative signal contribution per marker using all three projections.
    areas = []
    for axis, group in enumerate(centers):
        signal = profiles[:, axis]
        baseline = np.median(signal)
        area = np.array([np.maximum(signal[np.abs(position - peak) <= 4] - baseline, 0).sum()
                         for peak in group])
        areas.extend(area / area.sum())
    tied = [points for score, points in ranked if score <= ranked[0][0] + 1.0]

    def area_misfit(points):
        membership = np.array([points[:, axis] == peak
                               for axis, group in enumerate(centers) for peak in group])
        return nnls(membership.astype(float), areas)[1]

    winner = min(tied, key=area_misfit).copy()
    return winner, centers, [score for score, _ in ranked]


def localize(position, profiles):
    """Return labeled MRI coordinates, peak centres, and ranked distance-fit RMS."""
    labeled, centers, scores = label_markers(position, profiles)
    fit = refine(np.asarray(position, dtype=float), np.asarray(profiles, dtype=float), labeled)
    return fit.points, centers, scores

# Authors: Serhat Yaylacam, Elisa Goncalves
