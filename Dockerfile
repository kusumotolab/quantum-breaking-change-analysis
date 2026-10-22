FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    # repos/ is shared with the host as a volume, so let git work even when the owner differs
    && git config --system --add safe.directory '*'

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bc_detector/ bc_detector/
COPY library_model/ library_model/
COPY scripts/ scripts/
COPY data/rq1/ data/rq1/

CMD ["python", "scripts/rq1/detect_bc.py"]
