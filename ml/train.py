"""Trains one of the models in models.json.

    python ml/train.py small
    python ml/train.py small --data my-data --seed 2

Writes out/<name>/model.keras and out/<name>/log.csv.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import tensorflow as tf

import gestures

HERE = Path(__file__).resolve().parent


def build(inputs, layers):
    # YOU CHANGE THIS PART, or the line in models.json that it is made from
    model = tf.keras.Sequential([tf.keras.Input(shape=(inputs,))])
    for neurons in layers:
        model.add(tf.keras.layers.Dense(neurons, activation="relu"))
    model.add(tf.keras.layers.Dense(len(gestures.CLASSES), activation="softmax"))
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name", help="a name in models.json")
    parser.add_argument("--data", default="data")
    parser.add_argument("--out", default="out")
    parser.add_argument("--seed", type=int, default=1)
    options = parser.parse_args()
    settings = json.loads((HERE / "models.json").read_text(encoding="utf-8"))[options.name]

    tf.keras.utils.set_random_seed(options.seed)
    tf.config.experimental.enable_op_determinism()

    parts = {}
    for part in ("train", "validation", "test"):
        windows, labels, _ = gestures.load_part(options.data, part)
        parts[part] = gestures.model_input(windows, settings["input"]), labels
        print(f"{part}: {len(windows)} windows, {np.bincount(labels, minlength=len(gestures.CLASSES)).tolist()}")
    print("input shape:", parts["train"][0].shape[1:])

    model = build(parts["train"][0].shape[1], settings["layers"])
    for number, layer in enumerate(model.layers, 1):
        print(f"layer {number}: {layer.units} neurons, {layer.count_params()} parameters")
    print("parameters:", model.count_params())

    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.003),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    history = model.fit(*parts["train"], validation_data=parts["validation"],
                        epochs=settings["epochs"], batch_size=32, verbose=0).history

    folder = Path(options.out) / options.name
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "log.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["epoch", "loss", "accuracy", "val_loss", "val_accuracy"])
        for epoch, row in enumerate(zip(history["loss"], history["accuracy"], history["val_loss"], history["val_accuracy"]), 1):
            writer.writerow([epoch, *(f"{value:.4f}" for value in row)])
    model.save(folder / "model.keras")

    for part in ("train", "validation"):
        print(f"{part} accuracy: {model.evaluate(*parts[part], verbose=0)[1]:.1%}")
    print("saved in", folder)


if __name__ == "__main__":
    main()
