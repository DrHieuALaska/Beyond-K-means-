from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

import numpy as np

from .model import Dataset

CLOUD_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/undocumented/taylor/cloud.data"
CLOUD_SHA256 = "8a66607e0f4f05905213ca237ab9e793793f471c3e293ed1455cbdc8ba9e2731"


def _cloud_bytes(data_dir):
    path = data_dir / "cloud.data"
    if path.exists():
        content = path.read_bytes()
    else:
        with urlopen(CLOUD_URL, timeout=30) as response:
            content = response.read()
    if sha256(content).hexdigest() != CLOUD_SHA256:
        raise ValueError(f"Cloud checksum mismatch. Expected the original UCI cloud.data at {path}")
    if not path.exists():
        data_dir.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=data_dir, delete=False) as cache:
            cache.write(content)
        temporary = Path(cache.name)
        try:
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return content


def load_cloud(data_dir):
    content = _cloud_bytes(data_dir)
    rows = []
    for line in content.splitlines():
        tokens = line.split()
        if len(tokens) == 10:
            try:
                rows.append([float(token) for token in tokens])
            except ValueError:
                continue
    if len(rows) != 2048:
        raise ValueError(f"Expected two 1,024-row Cloud blocks, found {len(rows)} numeric rows")
    return Dataset(np.asarray(rows[:1024]), metadata={
        "source_url": CLOUD_URL, "source_sha256": CLOUD_SHA256, "block": 1, "scaling": "raw",
    })
