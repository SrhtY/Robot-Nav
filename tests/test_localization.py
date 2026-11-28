"""Check marker localization on synthetic profiles and on the four supplied scans."""
from pathlib import Path
import numpy as np
from localization import label_markers, localize, model_profiles, refine
from localization_demo import poses, predictions, targeting_check

ROOT = Path(__file__).resolve().parents[1]
POSITION = np.arange(-124.5, 125, 1.0)


def synthetic(points, amplitudes=(2.0, 0.7, 0.45), noise=0.02, seed=330):
    """Noisy profiles with the same sampling, marker size and background as the scans."""
    clean = model_profiles(POSITION, np.asarray(points), np.asarray(amplitudes),
                           np.full(3, 0.04))
    return clean + np.random.default_rng(seed).normal(0, noise, clean.shape)


def test_separates_close_markers():
    # After a 30 degree x tilt, M1 and M3 are 3.3 mm apart in y and share one peak.
    truth = predictions()[1]
    fit = refine(POSITION, synthetic(truth), label_markers(POSITION, synthetic(truth))[0])
    assert (1, (0, 2)) in fit.split
    assert np.linalg.norm(fit.points - truth, axis=1).max() < 0.5


def test_keeps_coincident_markers_together():
    # At home all markers share x = 0 and M1, M2 share z = -100. Noise must not split them.
    truth = predictions()[0]
    profiles = synthetic(truth, amplitudes=(0.8, 2.0, 0.45))
    fit = refine(POSITION, profiles, label_markers(POSITION, profiles)[0])
    assert fit.split == ()
    assert np.linalg.norm(fit.points - truth, axis=1).max() < 0.5


def test_supplied_scans():
    files = sorted((ROOT / "reference").glob("Case-*.csv"))
    assert len(files) == 4
    for i, (file, truth, pose) in enumerate(zip(files, predictions(), poses())):
        data = np.genfromtxt(file, delimiter=",", names=True)
        signals = np.column_stack([data[name] for name in "XYZ"])
        measured, _, _ = localize(data["position_mm"], signals)
        errors = np.linalg.norm(measured - truth, axis=1)
        rms = [np.sqrt(np.mean(np.sum((measured - other)**2, axis=1)))
               for other in predictions()]
        rotation, _, worst = targeting_check(measured, pose)
        print(f"{file.name}: marker errors {np.round(errors, 2)} mm, "
              f"pose error {rotation:.2f} deg, worst prostate error {worst:.2f} mm")
        assert np.argmin(rms) == i
        # The scans include about 1-2 mm of localization uncertainty on isolated peaks.
        assert errors.max() < 2.5
        assert rotation < 2.0


if __name__ == "__main__":
    test_separates_close_markers()
    test_keeps_coincident_markers_together()
    test_supplied_scans()

# Authors: Serhat Yaylacam, Elisa Goncalves
