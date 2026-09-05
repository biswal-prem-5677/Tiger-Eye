"""Image quality measurements.

Every metric here is a plain, well-known formula computed with OpenCV/numpy.
Nothing is learned, nothing is guessed. Each function takes a grayscale uint8
array and returns a number, so the results are reproducible and easy to check
by hand.
"""

import numpy as np
from PIL import Image

# Thresholds used to raise flags. Deliberately conservative: a flag means
# "a human should look", not "this image is bad".
DARK_MEAN = 40.0
BRIGHT_MEAN = 215.0
LOW_CONTRAST_STD = 25.0
BLURRY_LAPLACIAN = 60.0
TINY_SHORT_SIDE = 128
LOW_RES_SHORT_SIDE = 200
HIGH_COMPRESSION_BPP = 0.35  # bits per pixel; below this the file is heavily squashed


def load_gray(path) -> np.ndarray | None:
    """Read any image as a grayscale uint8 array. None if unreadable."""
    try:
        with Image.open(path) as img:
            return np.asarray(img.convert("L"), dtype=np.uint8)
    except Exception:
        return None


def brightness(gray: np.ndarray) -> float:
    """Mean pixel value, 0-255."""
    return float(gray.mean())


def contrast(gray: np.ndarray) -> float:
    """Standard deviation of pixel values — the usual global contrast proxy."""
    return float(gray.std())


def sharpness(gray: np.ndarray) -> float:
    """Variance of the Laplacian. Low means blurry. The standard blur metric."""
    import cv2

    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def blur_score(gray: np.ndarray) -> float:
    """0 (sharp) to 1 (very blurry) — sharpness rescaled for readability."""
    return round(float(1.0 / (1.0 + sharpness(gray) / BLURRY_LAPLACIAN)), 3)


def entropy(gray: np.ndarray) -> float:
    """Shannon entropy of the intensity histogram, in bits (0-8).

    Blank or near-blank panels sit near 0; a busy figure sits above 6.
    """
    hist = np.bincount(gray.ravel(), minlength=256).astype(np.float64)
    hist /= hist.sum()
    hist = hist[hist > 0]
    return float(-(hist * np.log2(hist)).sum())


def noise_estimate(gray: np.ndarray) -> float:
    """Robust sigma of high-frequency content (Immerkaer's fast estimator)."""
    import cv2

    kernel = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], dtype=np.float64)
    response = cv2.filter2D(gray.astype(np.float64), -1, kernel)
    h, w = gray.shape
    return float(np.abs(response).sum() * np.sqrt(0.5 * np.pi) / (6.0 * (w - 2) * (h - 2)))


def white_fraction(gray: np.ndarray) -> float:
    """Share of near-white pixels. Charts and tables sit high, MRI panels low."""
    return float((gray > 245).mean())


def black_fraction(gray: np.ndarray) -> float:
    """Share of near-black pixels. MRI panels have a large black background."""
    return float((gray < 12).mean())


def jpeg_quality(path) -> float | str:
    """Estimate the JPEG quality factor from the stored quantization tables.

    Uses the standard IJG relationship between the table scale and the quality
    setting. Returns UNKNOWN for non-JPEG files.
    """
    try:
        with Image.open(path) as img:
            if (img.format or "").upper() != "JPEG":
                return "UNKNOWN"
            tables = getattr(img, "quantization", None)
            if not tables:
                return "UNKNOWN"
            table = np.asarray(tables[0], dtype=np.float64)
    except Exception:
        return "UNKNOWN"

    # IJG standard luminance table
    std = np.array(
        [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55,
         14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62,
         18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92,
         49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99],
        dtype=np.float64,
    )
    scale = float(np.median(table[:64] / std))
    quality = (100 - scale * 50) if scale < 1 else (50 / scale)
    return round(float(np.clip(quality, 1, 100)), 1)


def bits_per_pixel(file_bytes: int, width: int, height: int) -> float:
    """File size relative to pixel count. Low means aggressive compression."""
    if width <= 0 or height <= 0:
        return 0.0
    return round(file_bytes * 8 / (width * height), 3)


def measure(path, width: int, height: int, file_bytes: int) -> dict:
    """All metrics for one image, plus the quality flags."""
    gray = load_gray(path)
    if gray is None:
        return {"quality_ok": False, "quality_flags": "UNREADABLE"}

    bpp = bits_per_pixel(file_bytes, width, height)
    result = {
        "brightness": round(brightness(gray), 1),
        "contrast": round(contrast(gray), 1),
        "sharpness": round(sharpness(gray), 1),
        "blur_score": blur_score(gray),
        "entropy": round(entropy(gray), 2),
        "noise": round(noise_estimate(gray), 2),
        "white_fraction": round(white_fraction(gray), 3),
        "black_fraction": round(black_fraction(gray), 3),
        "jpeg_quality": jpeg_quality(path),
        "bits_per_pixel": bpp,
    }

    flags = []
    short_side = min(width, height) if width and height else 0
    if result["brightness"] < DARK_MEAN:
        flags.append("VERY_DARK")
    if result["brightness"] > BRIGHT_MEAN:
        flags.append("VERY_BRIGHT")
    if result["contrast"] < LOW_CONTRAST_STD:
        flags.append("LOW_CONTRAST")
    if result["sharpness"] < BLURRY_LAPLACIAN:
        flags.append("BLURRY")
    if short_side and short_side < TINY_SHORT_SIDE:
        flags.append("TINY")
    elif short_side and short_side < LOW_RES_SHORT_SIDE:
        flags.append("LOW_RES")
    if 0 < bpp < HIGH_COMPRESSION_BPP:
        flags.append("HIGHLY_COMPRESSED")
    if result["entropy"] < 3.0:
        flags.append("NEARLY_BLANK")

    result["quality_flags"] = "|".join(flags) if flags else "OK"
    result["quality_ok"] = not flags
    return result
