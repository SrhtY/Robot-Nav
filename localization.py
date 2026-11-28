"""Localize three labeled rigid markers from separate 1D MRI projections."""
from itertools import product
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares, nnls
from scipy.signal import find_peaks
from scipy.spatial.distance import pdist
from registration import ROBOT_MARKERS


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


def refine_pair(position, signal, center, reference, fractions):
    """Test two shifted copies of an isolated peak against one shared centre."""
    baseline = np.median(signal)
    window = np.abs(position - center) <= 7
    x, y = position[window], signal[window] - baseline
    isolated = np.abs(position - reference) <= 5
    offsets = position[isolated] - reference
    template = np.maximum(signal[isolated] - baseline, 0)
    template /= template.max()

    def peak(mu):
        return np.interp(x - mu, offsets, template, left=0, right=0)

    def residual(params):
        a, b, scale = params
        return scale * (fractions[0] * peak(a) + fractions[1] * peak(b)) - y

    single = least_squares(lambda q: q[1] * peak(q[0]) - y, [center, y.max()],
                           bounds=([center-4, 0], [center+4, 3]))
    fits = [least_squares(residual, [center-shift, center+shift, y.max()],
                          bounds=([center-4, center-4, 0], [center+4, center+4, 3]))
            for shift in (-1.5, 1.5)]
    best = min(fits, key=lambda fit: fit.cost)
    # Only split a blended peak if shape and component ordering are informative.
    if (best.cost < 0.5 * single.cost and max(f.cost for f in fits) > 1.15 * best.cost
            and abs(best.x[0] - best.x[1]) >= 1.0):
        return best.x[:2]
    return np.array([center, center])


def localize(position, profiles):
    """Return labeled MRI coordinates, peak centres, and ranked distance-fit RMS."""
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

    def fit_areas(points):
        membership = np.array([points[:, axis] == peak
                               for axis, group in enumerate(centers) for peak in group])
        return nnls(membership.astype(float), areas)

    winner = min(tied, key=lambda points: fit_areas(points)[1]).copy()
    amplitudes, _ = fit_areas(winner)
    for axis, group in enumerate(centers):
        if len(group) != 2:
            continue
        for center in group:
            ids = np.flatnonzero(winner[:, axis] == center)
            if len(ids) == 2:
                weights = amplitudes[ids]
                if weights.min() > 0:
                    reference = group[group != center][0]
                    winner[ids, axis] = refine_pair(position, profiles[:, axis], center,
                                                    reference, weights / weights.sum())
    return winner, centers, [score for score, _ in ranked]

# Author: Serhat Yaylacam
