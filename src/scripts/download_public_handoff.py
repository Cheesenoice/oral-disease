"""Download the public E11 handoff from Kaggle without an account."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[2]
RELEASE = json.loads((ROOT / "docs/handoff/kaggle.json").read_bytes())["public_handoff"]
OUT = ROOT / ".venv/work/e11-public"


def fetch(entry):
    name, digest = entry
    path = (OUT / name).resolve()
    if not path.is_relative_to(OUT.resolve()):
        raise ValueError(name)
    if path.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected local bytes: {name}")
        return
    for prefix in ("https://api.kaggle.com/v1", "https://www.kaggle.com/api/v1"):
        url = f"{prefix}/datasets/download/{RELEASE['ref']}/{quote(name, safe='')}"
        try:
            r = requests.get(url, params={"datasetVersionNumber": RELEASE["version"]}, timeout=90)
            r.raise_for_status()
        except requests.RequestException:
            continue
        if hashlib.sha256(r.content).hexdigest() == digest:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(r.content)
            return
    raise RuntimeError(f"Could not retrieve verified file: {name}")


def main():
    fetch(("SHA256.json", RELEASE["ledger_sha256"]))
    ledger = json.loads((OUT / "SHA256.json").read_bytes())
    if len(ledger) + 1 != RELEASE["files"]:
        raise ValueError("Incomplete release ledger")
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(fetch, ledger.items()))
    print(f"Verified {len(ledger) + 1} files in {OUT}")


if __name__ == "__main__":
    main()
