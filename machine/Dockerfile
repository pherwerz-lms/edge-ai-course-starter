# The practice machine of this course. Every version is fixed in this file.
# It begins as the machine of Embedded 1, so Docker can use those parts again.
FROM ubuntu:26.04

# The ARM libraries come ready for thirty kinds of processor. Only those of the
# Pico (v6-m) and the Pico 2 (v8-m.main+fp) are kept: that saves over 2 GB.
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential gdb gcc-arm-none-eabi libnewlib-arm-none-eabi \
      libstdc++-arm-none-eabi-newlib cmake git ca-certificates python3 nano less \
    && rm -rf /var/lib/apt/lists/* /usr/lib/arm-none-eabi/newlib/arm /usr/lib/gcc/arm-none-eabi/*/arm \
    && find /usr/lib/arm-none-eabi/newlib/thumb /usr/lib/gcc/arm-none-eabi/*/thumb -mindepth 1 -maxdepth 1 \
         ! -name v6-m ! -name v8-m.main+fp ! -name nofp -exec rm -rf {} +

# The Raspberry Pi Pico SDK, and the tool that makes .uf2 files
RUN git clone --quiet --depth 1 --branch 2.3.1 https://github.com/raspberrypi/pico-sdk.git /opt/pico-sdk \
    && git -C /opt/pico-sdk submodule --quiet update --init --depth 1 lib/tinyusb
ENV PICO_SDK_PATH=/opt/pico-sdk
RUN git clone --quiet --depth 1 --branch 2.3.1 https://github.com/raspberrypi/picotool.git /tmp/picotool \
    && cmake -S /tmp/picotool -B /tmp/picotool/build -DPICOTOOL_NO_LIBUSB=1 -DPICOTOOL_FLAT_INSTALL=1 -DCMAKE_INSTALL_PREFIX=/opt > /dev/null \
    && cmake --build /tmp/picotool/build --target install -j 2 > /dev/null \
    && rm -rf /tmp/picotool
ENV picotool_DIR=/opt/picotool

# Python 3.13 with TensorFlow for the processor, the LiteRT interpreter and Matplotlib
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
COPY requirements.txt /opt/requirements.txt
ENV UV_PYTHON_INSTALL_DIR=/opt/python
RUN uv venv --quiet --python 3.13 /opt/ml \
    && VIRTUAL_ENV=/opt/ml uv pip install --quiet --no-cache -r /opt/requirements.txt
ENV PATH=/opt/ml/bin:$PATH TF_CPP_MIN_LOG_LEVEL=3 PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/matplotlib

# LiteRT for Microcontrollers at one fixed commit, built three times:
# for this computer, for the Pico, and for the Pico with Arm's faster kernels
RUN apt-get update && apt-get install -y --no-install-recommends xxd wget unzip && rm -rf /var/lib/apt/lists/*
COPY build_tflm.sh /opt/build_tflm.sh
RUN bash /opt/build_tflm.sh 0afb6241d6e1e08e2f09efc4db2ba9eda538794c
ENV TFLM_PATH=/opt/tflm

# A short prompt, a home folder for any user, and no questions from GDB
RUN echo "PS1='edge:\w\$ '" >> /etc/bash.bashrc \
    && mkdir -p /etc/gdb && echo "set debuginfod enabled off" >> /etc/gdb/gdbinit
ENV HOME=/tmp
WORKDIR /work
CMD ["bash"]
