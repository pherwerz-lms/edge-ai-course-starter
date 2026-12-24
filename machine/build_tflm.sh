#!/usr/bin/env bash
# Builds LiteRT for Microcontrollers with its own Makefile, and keeps only what a program needs:
#   /opt/tflm/include             the headers
#   /opt/tflm/lib/pc              the library for this computer
#   /opt/tflm/lib/pico            the library for the Cortex-M0+
#   /opt/tflm/lib/pico-cmsis-nn   the same, with Arm's faster kernels
#   /opt/tflm/speech              the models and clips of the example micro_speech
set -euo pipefail
commit=$1
src=/tmp/tflite-micro
out=/opt/tflm

git init --quiet "$src"
git -C "$src" fetch --quiet --depth 1 https://github.com/tensorflow/tflite-micro.git "$commit"
git -C "$src" checkout --quiet FETCH_HEAD
cd "$src"

build() {
    local name=$1
    shift
    make -j 4 -f tensorflow/lite/micro/tools/make/Makefile BUILD_TYPE=release_with_logs "$@" microlite > "/tmp/$name.log" 2>&1 \
        || { tail -n 30 "/tmp/$name.log"; exit 1; }
    mkdir -p "$out/lib/$name"
    find gen -name libtensorflow-microlite.a -exec mv {} "$out/lib/$name/libtflm.a" \;
}

make -f tensorflow/lite/micro/tools/make/Makefile third_party_downloads > /tmp/downloads.log 2>&1 || { tail -n 30 /tmp/downloads.log; exit 1; }
build pc
build pico TARGET=cortex_m_generic TARGET_ARCH=cortex-m0plus
build pico-cmsis-nn TARGET=cortex_m_generic TARGET_ARCH=cortex-m0plus OPTIMIZED_KERNEL_DIR=cmsis_nn

mkdir -p "$out/include" "$out/speech"
find tensorflow signal -name '*.h' ! -path '*/tools/*' ! -path '*/examples/*' -exec cp --parents -t "$out/include" {} +
cp -r tensorflow/lite/micro/tools/make/downloads/flatbuffers/include/flatbuffers "$out/include/"
cp tensorflow/lite/micro/examples/micro_speech/models/*_int8.tflite tensorflow/lite/micro/examples/micro_speech/models/*_quantized.tflite "$out/speech/"
cp tensorflow/lite/micro/examples/micro_speech/testdata/*.wav "$out/speech/"
cp LICENSE "$out/"
echo "$commit" > "$out/commit"
rm -rf "$src" /tmp/*.log
ls -l "$out"/lib/*/libtflm.a
