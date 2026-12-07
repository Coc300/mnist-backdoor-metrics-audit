"""Measure the clean-accuracy cost of a median-filter preprocessing defense."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import scipy
from scipy.ndimage import median_filter
import sklearn
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_limits


def read_split(path):
    with np.load(path, allow_pickle=False) as split:
        images, labels = split["images"], split["labels"]
    if images.ndim != 4 or images.shape[1:] != (1, 28, 28) or not len(images):
        raise ValueError(f"{path}: expected nonempty images in (N, 1, 28, 28) format")
    if images.dtype.kind != "f" or not np.isfinite(images).all() or images.min() < 0 or images.max() > 1:
        raise ValueError(f"{path}: expected finite, normalized floating-point images")
    if labels.shape != (len(images),) or labels.dtype.kind not in "iu" or not np.isin(labels, range(10)).all():
        raise ValueError(f"{path}: expected one integer digit label per image")
    return images, labels


def evaluate(images, labels, test_images, test_labels, seed):
    model = MLPClassifier(
        hidden_layer_sizes=(256, 128),
        activation="relu",
        solver="adam",
        alpha=0.0001,
        batch_size=128,
        learning_rate_init=0.001,
        max_iter=40,
        early_stopping=True,
        random_state=seed,
    )
    model.fit(images.reshape(len(images), -1), labels)
    predictions = model.predict(test_images.reshape(len(test_images), -1))
    correct = int(np.count_nonzero(predictions == test_labels))
    return {
        "correct": correct,
        "total": len(test_labels),
        "clean_accuracy": correct / len(test_labels),
        "fit_iterations": int(model.n_iter_),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("train", type=Path, help="local clean training split (.npz)")
    parser.add_argument("test", type=Path, help="local clean evaluation split (.npz)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    train_images, train_labels = read_split(args.train)
    test_images, test_labels = read_split(args.test)
    filtered_images = median_filter(train_images, size=(1, 1, 3, 3), mode="constant", cval=0)
    with threadpool_limits(limits=1):
        baseline = evaluate(train_images, train_labels, test_images, test_labels, args.seed)
        filtered = evaluate(filtered_images, train_labels, test_images, test_labels, args.seed)

    output = {
        "evaluation": "clean MNIST accuracy",
        "seed": args.seed,
        "training_samples": len(train_labels),
        "training_sha256": hashlib.sha256(args.train.read_bytes()).hexdigest(),
        "test_samples": len(test_labels),
        "test_sha256": hashlib.sha256(args.test.read_bytes()).hexdigest(),
        "unchanged_training": baseline,
        "median_filtered_training": filtered,
        "accuracy_delta_percentage_points": 100 * (filtered["correct"] - baseline["correct"]) / len(test_labels),
        "versions": {"numpy": np.__version__, "scipy": scipy.__version__, "scikit_learn": sklearn.__version__},
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
