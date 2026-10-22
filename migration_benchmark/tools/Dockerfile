ARG PY
# bookworm (glibc 2.36), not trixie (2.41): glibc 2.41 refuses to dlopen a
# library that asks for an executable stack, and torch wheels before 2.x do
# (`libtorch_cpu.so: cannot enable executable stack`). No developer in the
# study's window ran on 2.41.
FROM python:${PY}-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends \
      libgl1 libglib2.0-0 libxcb1 libsm6 libxext6 libxrender1 git libgomp1 tk libtk8.6 \
      libgfortran5 libopenblas0 libmagic1 build-essential cmake pkg-config \
    && rm -rf /var/lib/apt/lists/*
# uv's wheel says Requires-Python >=3.8, but what it installs is a static
# binary that resolves for 3.7 too (checked); the flag only matters there
RUN pip install --no-cache-dir --ignore-requires-python uv==0.13.0 && uv --version > /uv-version
ENV UV_LINK_MODE=copy UV_CACHE_DIR=/cache/uv PIP_DISABLE_PIP_VERSION_CHECK=1
