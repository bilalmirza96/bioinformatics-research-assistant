"""Build an unpublished research preview from committed files only (Python 3.12)."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import zipfile

PLUGIN = "bioinformatics-research-assistant"
ROOT = Path(__file__).resolve().parents[1]
# Explicit inclusion by content. This is a packaging boundary, not legal approval.
ALLOWED = {
    "soupx": "3c44a5f29ff01c3e0e446831f6124953a465618686999e5a747b4dccaa12c7dd",
    "maxstat_cutpoint": "c2d03b6870ec4a207c3180c04b840e83d0e8d56f90e119484c06d9c473bdd38a",
    "slingshot": "fb74b033b136ed68f76ca69af2ab18f2b98ba8ba580c94cb06822e8b675c20d6",
    "tradeseq": "0fa304862b3040f33091f15f0cb3202901e512867256f6fc797a2837e7d09d30",
    "cellhint": "aa8001cc6f1cb6a439b68171cb723db090eb38f20f8707efa17e36540521910e",
    "fissure": "86b576c57f4a7a1ae10506e2694d086512cc030752cb5adf63456889991c2c18",
    "fulcrum": "763ff236cfbbbfbf9f053f79f9fdbdea75c811c2e60a14e7d981e7bb94145b08",
    "meniscus": "9cd7e7e1f29ebb6be372ec377ed0ac3c199121e60a6b7aef159636effc830a3e",
    "meridian": "df2c38a8f33f81ab4f7f868d0593d4418134bbe635a965f7270ccfc5d4221d37",
    "nomos": "77ae678eab56fc3c1fb17a5835291adef807aa43dfb1ab0632fb3ba53f1d59b5",
    "orrery": "c273cfb527b21a7796ce8a81bdc0bd0693a38295ef9ee90dc9b37eb7ec2aeebc",
    "rheon": "a323fc7b64603780a704c6a6bd33556c36c00476bb04d29cfba5bc9cdf333b3c",
    "solstice": "2f4eb72f7d625145b1c8582fbf677e213885db886fa95e346178f901596f844a",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(root):
    plugin = root / PLUGIN
    modules = plugin / "modules"
    inventory = {}
    for card in sorted(modules.glob("*/module.json")):
        data = json.loads(card.read_text())
        key = card.parent.name
        if data["id"] != key:
            raise ValueError("Invalid module path")
        examples = list(card.parent.glob("example.*"))
        if not examples:
            continue
        if len(examples) != 1:
            raise ValueError("Unexpected example layout")
        example = examples[0]
        fingerprint = sha(example.read_bytes())
        keep = ALLOWED.get(key) == fingerprint
        src = data["code_source"]
        inventory[key] = dict(sha256=fingerprint, bundled=keep, source=src)
        if keep:
            continue
        example.unlink()
        data.update(
            reference_only=True,
            notes="Upstream reference only. Review terms before use.",
        )
        card.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        url = src["url"]
        (card.parent / "MODULE.md").write_text(
            f"# {data['name']}\n\nBRA module (own; code from {url})\n\nReference only. This preview omits the example. Review the [upstream implementation]({url}) and its terms before use.\n"
        )
    subprocess.run(
        [sys.executable, "-I", "-B", "tools/build_catalog.py"], cwd=plugin, check=True
    )
    return inventory


def build(out):
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    raw = subprocess.check_output(["git", "archive", "--format=tar", commit], cwd=ROOT)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        modes = {}
        with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
            for item in tar:
                if item.isdir():
                    continue
                if not item.isfile():
                    raise ValueError("Unexpected link or special file")
                tar.extract(item, root, filter="data")
                modes[item.name] = item.mode & 0o777
        inventory = prepare(root)
        files = {
            p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(root.rglob("*"))
            if p.is_file()
        }
        if files.keys() - modes.keys():
            raise ValueError("Unexpected generated files")
        manifest = dict(
            commit=commit,
            release_authorized=False,
            examples=inventory,
            sha256={k: sha(v) for k, v in files.items()},
        )
        files["PREVIEW.json"] = (
            json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        ).encode()
        with zipfile.ZipFile(out, "x") as z:
            for key, content in sorted(files.items()):
                entry = zipfile.ZipInfo(key)
                entry.create_system = 3
                entry.external_attr = (0o100000 | modes.get(key, 0o644)) << 16
                z.writestr(entry, content, compress_type=zipfile.ZIP_DEFLATED)
    print(commit, sha(out.read_bytes()), out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    build(parser.parse_args().out)
