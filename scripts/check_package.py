"""Check package artifacts and exercise installed CLI/API from outside the checkout."""
import argparse
import email
import subprocess
import sys
import tarfile
import tempfile
import venv
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = {
    "openharvest.py", "openharvest_hapi.py", "openharvest_wfp.py",
    "openharvest_faostat.py", "openharvest_faostat_review.py",
}
VERSION = "0.1.0rc5"
NAME = "openharvest-prototype"


def run(*args, cwd=None):
    subprocess.run([str(arg) for arg in args], cwd=cwd, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    artifact_dir = args.artifact_dir.resolve()
    wheels = list(artifact_dir.glob("*.whl"))
    archives = list(artifact_dir.glob("*.tar.gz"))
    assert len(wheels) == len(archives) == 1, "Expected one wheel and one sdist"
    with zipfile.ZipFile(wheels[0]) as z:
        names = z.namelist()
        assert MODULES <= set(names)
        assert all(n in MODULES or ".dist-info/" in n for n in names)
        metadata = email.message_from_bytes(z.read(next(n for n in names if n.endswith(".dist-info/METADATA"))))
        assert metadata["Name"] == NAME and metadata["Version"] == VERSION
        assert metadata["License-Expression"] == "MIT"
        assert not metadata.get_all("Requires-Dist"), "Runtime dependencies added"
        assert any(n.endswith("/licenses/LICENSE") for n in names)
    with tarfile.open(archives[0]) as z:
        paths = [Path(n).parts[1:] for n in z.getnames()]
        assert not any(p and p[0] in {"reports", "locales", ".github", "scripts", "tests", "browser-output"} for p in paths)
        assert all(not p or not any(x.endswith((".zip", ".json", ".js", ".html", ".svg")) for x in p) for p in paths)
        assert all((m,) in paths for m in MODULES)
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder)
        venv.EnvBuilder(with_pip=True).create(target / "env")
        bin_dir = target / "env" / ("Scripts" if sys.platform == "win32" else "bin")
        python = bin_dir / ("python.exe" if sys.platform == "win32" else "python")
        run(python, "-m", "pip", "install", "--no-index", "--no-deps", wheels[0], cwd=target)
        for cli in ("openharvest", "openharvest-hapi", "openharvest-wfp", "openharvest-faostat", "openharvest-faostat-review"):
            run(bin_dir / (cli + (".exe" if sys.platform == "win32" else "")), "--help", cwd=target)
        run(python, "-I", "-c", """
from datetime import date
from pathlib import Path
from openharvest import audit, compare, compare_disk, CsvLimits, LimitError
from importlib.metadata import version
import hashlib
import sys
assert version("openharvest-prototype") == "0.1.0rc5"
base = Path(sys.argv[1])
r = audit(base / "prices.csv", date(2026, 12, 13))
assert r["records"] == 6 and r["counts"] == {"error": 2, "warning": 1}
assert r["report_schema"] == "openharvest.audit.v2"
assert r["normalized_count"] == 4 and r["excluded_count"] == 2
assert r["input"]["sha256"] == hashlib.sha256((base / "prices.csv").read_bytes()).hexdigest()
assert r["limits"]["max_rows"] == 50000
assert r["measurement_schema"] == "explicit-mass-v1"
assert r["code_validation"]["mode"] == "format-only"
try:
    audit(base / "prices.csv", date(2026, 12, 13), limits=CsvLimits(max_rows=1))
except LimitError:
    pass
else:
    raise AssertionError("Expected installed-wheel row limit")
assert not r["ok"] and not r["normalization_complete"]
d = compare(base / "before.csv", base / "after.csv", "row_id")
assert d["changed_cells"] and not d["ok"]
assert d["report_schema"] == "openharvest.compare.v2"
assert d["inputs"]["before"]["sha256"] == hashlib.sha256((base / "before.csv").read_bytes()).hexdigest()
s = compare_disk(base / "before.csv", base / "after.csv", "row_id", limits=CsvLimits())
assert s.pop("engine") == "sqlite-disk-v1"
assert s.pop("max_db_bytes") == 1024 * 1024 * 1024
assert s == d
""", ROOT / "examples", cwd=target)
    print("Package metadata, archive contents and isolated installed API/CLI checks passed.")


if __name__ == "__main__":
    main()
