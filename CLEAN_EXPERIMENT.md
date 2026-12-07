# Clean MNIST preprocessing check

This offline experiment measures the clean-accuracy cost of 3×3 median filtering on the training split. It fits two MLPs with the same settings and seed and scores both on the same unmodified clean test split.

Use Python with NumPy, SciPy, scikit-learn, and threadpoolctl installed. Supply local clean NPZ exports with `images` and `labels` arrays. Images must have shape `(N, 1, 28, 28)` with floating-point pixels in [0, 1], and labels must contain one integer from 0 through 9 per image.

```sh
python clean_mnist_check.py path/to/train.npz path/to/test.npz --seed 42
```

The JSON output includes the two accuracy values, correct counts, the change in percentage points, dependency versions, and file digests. The test measures preprocessing cost under clean conditions. Attack success requires different evaluation evidence.
