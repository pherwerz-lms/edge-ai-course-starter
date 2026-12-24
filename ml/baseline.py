"""The nearest centre of module 2, on the 18 features: the number that every model has to beat.

    python ml/baseline.py
"""
import argparse

import numpy as np

import gestures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data")
    parser.add_argument("--part", default="test", choices=["validation", "test"])
    options = parser.parse_args()

    windows, labels, _ = gestures.load_part(options.data, "train")
    examples = gestures.model_input(windows, "features")
    centres = np.array([examples[labels == number].mean(axis=0) for number in range(len(gestures.CLASSES))])

    windows, labels, _ = gestures.load_part(options.data, options.part)
    examples = gestures.model_input(windows, "features")
    distances = ((examples[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
    gestures.show(gestures.confusion(labels, distances.argmin(axis=1)))


if __name__ == "__main__":
    main()
