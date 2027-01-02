import numpy as np
from scipy.ndimage import gaussian_filter as blur
from PIL import Image
import sys
from pathlib import Path

a = np.load("lighting/" + sys.argv[1] + ".npy")
a = np.maximum(a, 0) ** 0.96
a = np.minimum(a, 0.55) + 0.45 * (1 - np.exp(-np.maximum(a - 0.55, 0) / 0.45))
a = np.where(a < 0.00313, 12.92 * a, 1.055 * a ** (1 / 2.4) - 0.055)


def smooth(x, r):
    return blur(x, (r, r, 0))


# Edge-aware radiance denoising with a local luminance guide
luma = a.mean(axis=2, keepdims=True)
mean = smooth(luma, 2.3)
k = (smooth(a * luma, 2.3) - mean * smooth(a, 2.3)) / (
    smooth(luma * luma, 2.3) - mean**2 + 0.00033
)
filtered = smooth(k, 1.1) * luma + smooth(smooth(a, 2.3) - mean * k, 1.1)
filtered = filtered * 0.9 + a * 0.1
filtered += 0.18 * (filtered - smooth(filtered, 8))
out = Image.fromarray(np.uint8(np.clip(filtered, 0, 1) * 255 + 0.5))
out.save("lighting/" + sys.argv[1] + ".png")
