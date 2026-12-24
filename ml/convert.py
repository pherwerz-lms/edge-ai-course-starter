"""Turns a trained model into two model files: one with floats, and one with 8-bit integers from end to end.

    python ml/convert.py out/small/model.keras
    python ml/convert.py reference/small.keras --out out/reference

Writes float.tflite and model.tflite, beside the model or in the folder after --out.
"""
import argparse
from pathlib import Path

import tensorflow as tf

import gestures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", help="a .keras file")
    parser.add_argument("--data", default="data")
    parser.add_argument("--out", help="the folder for the results")
    options = parser.parse_args()
    folder = Path(options.out) if options.out else Path(options.model).parent
    folder.mkdir(parents=True, exist_ok=True)

    model = tf.keras.models.load_model(options.model)
    kind = "features" if model.input_shape[1] == 18 else "window"
    windows, _, _ = gestures.load_part(options.data, "train")
    examples = gestures.model_input(windows, kind)

    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    write(folder / "float.tflite", converter.convert())

    # Every 10th training window, one at a time: the converter notes the smallest and largest value of each tensor
    def representative_data():
        for example in examples[::10]:
            yield [example.reshape(1, -1)]

    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative_data
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.int8
    converter.inference_output_type = tf.int8
    # One scale for all weights of a layer, and not one for each neuron. It keeps the arithmetic of module 5
    converter._experimental_disable_per_channel_quantization_for_dense_layers = True
    write(folder / "model.tflite", converter.convert())


def write(path, content):
    path.write_bytes(content)
    print(f"{path}: {len(content)} bytes")


if __name__ == "__main__":
    main()
