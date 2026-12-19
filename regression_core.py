"""
Project 14 - Image Regression Using Linear Regression
=====================================================
Core logic (no GUI).

IDEA: for every pixel, predict its value from the pixels around it (a k x k
patch) using Linear Regression:

        pixel = w1*p1 + w2*p2 + ... + wn*pn + b

PIPELINE (the number in [ ] is the team part):
    [1] reference image (optionally Histogram-Equalized)
    [2] -> add noise -> optional noise reduction
    [3] -> k x k patches -> Linear Regression -> predicted image
    [4] -> error analysis (MSE, RMSE, error map)
    [5] -> comparison of several settings
"""
import numpy as np
import cv2
from numpy.lib.stride_tricks import sliding_window_view
from sklearn.linear_model import LinearRegression

MAX_SIZE = 256  # longer side is resized to this value to keep everything fast


# ============================================================================
# [PART 1] Image I/O + Histogram Equalization
# (np.fromfile / tofile so Arabic or spaced paths work)
# ============================================================================
def load_gray(path, max_size=MAX_SIZE):
    data = np.fromfile(path, dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    h, w = img.shape
    scale = max_size / max(h, w)
    if scale < 1:
        img = cv2.resize(img, (int(w * scale), int(h * scale)),
                         interpolation=cv2.INTER_AREA)
    return img


def save_gray(path, img):
    ok, buf = cv2.imencode(".png", img)
    if not ok:
        raise ValueError("Could not encode image")
    buf.tofile(path)


def make_demo_image(size=256):
    """Synthetic low-contrast test image (shapes + gradient + text)."""
    gradient = np.linspace(60, 150, size, dtype=np.float32)
    img = np.tile(gradient, (size, 1)).astype(np.uint8)
    cv2.circle(img, (80, 80), 50, 190, -1)
    cv2.rectangle(img, (140, 130), (230, 220), 40, -1)
    cv2.line(img, (20, 230), (120, 170), 210, 3)
    cv2.putText(img, "IMG", (25, 160), cv2.FONT_HERSHEY_SIMPLEX, 1.2, 100, 3)
    return cv2.GaussianBlur(img, (3, 3), 0)


def equalize(img):
    """Histogram Equalization: spreads the intensities to improve contrast."""
    return cv2.equalizeHist(img)


# ============================================================================
# [PART 2] Noise + Noise Reduction
# ============================================================================
def add_noise(img, kind="gaussian", level=25, seed=0):
    """gaussian: level = sigma | salt_pepper: level = % of corrupted pixels."""
    if kind == "none" or level == 0:
        return img.copy()
    rng = np.random.default_rng(seed)
    out = img.astype(np.float32)
    if kind == "gaussian":
        out += rng.normal(0, level, img.shape)      # small random change per pixel
    elif kind == "salt_pepper":
        r = rng.random(img.shape)
        out[r < level / 200] = 0                    # pepper (black dots)
        out[r > 1 - level / 200] = 255              # salt (white dots)
    else:
        raise ValueError(f"Unknown noise type: {kind}")
    return np.clip(out, 0, 255).astype(np.uint8)


def reduce_noise(img, method="none"):
    """3x3 smoothing filter applied before the regression."""
    if method == "median":
        return cv2.medianBlur(img, 3)
    if method == "gaussian":
        return cv2.GaussianBlur(img, (3, 3), 0)
    if method == "mean":
        return cv2.blur(img, (3, 3))
    if method == "bilateral":
        return cv2.bilateralFilter(img, 5, 75, 75)
    return img


# ============================================================================
# [PART 3] Regression Engine (patches + Linear Regression)
# ============================================================================
def extract_patches(img, k):
    """Return an (H*W, k*k) matrix: one row = the k x k neighbourhood of a pixel."""
    pad = k // 2
    padded = np.pad(img.astype(np.float32), pad, mode="reflect")
    return sliding_window_view(padded, (k, k)).reshape(-1, k * k)


def fit_predict(X, y, train_idx):
    """Fit Linear Regression on the training pixels, predict ALL pixels."""
    model = LinearRegression().fit(X[train_idx], y[train_idx])
    return model, np.clip(model.predict(X), 0, 255)


# ============================================================================
# [PART 4] Evaluation + Error Analysis
# ============================================================================
def split_pixels(n, train_ratio=0.7, seed=0):
    """Random train / test split of pixel indices (test = held-out pixels)."""
    idx = np.random.default_rng(seed).permutation(n)
    cut = int(train_ratio * n)
    return idx[:cut], idx[cut:]


def mse(a, b):
    return float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))


def rmse(a, b):
    return float(np.sqrt(mse(a, b)))

def psnr(a, b):
    """Peak Signal-to-Noise Ratio in dB (higher is better)."""
    val = mse(a, b)
    if val == 0:
        return float("inf")
    return float(20 * np.log10(255.0 / np.sqrt(val)))



def make_error_map(reference, predicted):
    """Absolute error per pixel, scaled to 0-255 (white = big error)."""
    diff = np.abs(reference.astype(np.float32) - predicted.astype(np.float32))
    return (diff * 255 / max(diff.max(), 1)).astype(np.uint8)


# ============================================================================
# Full pipeline (glue: calls PART 1-4; used by the GUI and by the comparison)
# ============================================================================
def run_pipeline(gray, noise_kind="gaussian", noise_level=25, denoise="none",
                 use_he=False, patch=3, train_ratio=0.7, seed=0):
    # [PART 1] reference = the image we want to reconstruct
    reference = equalize(gray) if use_he else gray
    # [PART 2] degrade it, then optionally clean it
    noisy = add_noise(reference, noise_kind, noise_level, seed)
    model_input = reduce_noise(noisy, denoise)
    # [PART 3] features = patches, target = reference pixel
    X = extract_patches(model_input, patch)
    y = reference.reshape(-1).astype(np.float32)
    # [PART 4] split pixels, [PART 3] train + predict
    train, test = split_pixels(len(y), train_ratio, seed)
    model, pred_flat = fit_predict(X, y, train)
    predicted = pred_flat.reshape(reference.shape).round().astype(np.uint8)
    # [PART 4] errors
    test_mse = float(np.mean((pred_flat[test] - y[test]) ** 2))
    return {
        "reference": reference, "noisy": noisy, "model_input": model_input,
        "predicted": predicted, "error_map": make_error_map(reference, predicted),
        "kernel": model.coef_.reshape(patch, patch),     # learned weights
        "intercept": float(model.intercept_),
        "mse": mse(reference, predicted), "rmse": rmse(reference, predicted),
        "test_mse": test_mse, "test_rmse": float(np.sqrt(test_mse)),
        "psnr": psnr(reference, predicted),
    }


# ============================================================================
# [PART 5] Comparison (8 methods; used by the GUI and the report)
# ============================================================================
def run_comparison(gray, noise_kind="gaussian", noise_level=25, use_he=False, seed=0):
    base = run_pipeline(gray, noise_kind, noise_level, "none", use_he, 3, seed=seed)
    ref, noisy = base["reference"], base["noisy"]
    median = reduce_noise(noisy, "median")

    rows = [{"method": "Noisy image (no processing)", "mse": mse(ref, noisy), "rmse": rmse(ref, noisy)},
            {"method": "Median filter 3x3 only", "mse": mse(ref, median), "rmse": rmse(ref, median)}]
    for denoise in ("none", "median"):
        for k in (3, 5, 7):
            r = run_pipeline(gray, noise_kind, noise_level, denoise, use_he, k, seed=seed)
            label = f"Linear Regression {k}x{k}"
            label += " (no pre-filter)" if denoise == "none" else " + median pre-filter"
            rows.append({"method": label, "mse": r["mse"], "rmse": r["rmse"]})
    return rows
