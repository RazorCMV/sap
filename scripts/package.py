"""Assemble the tested executable into a macOS release archive. Never publish."""
import gzip
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
NOTICES = {
    "THIRD-PARTY-NOTICES.md": "0be1dcd249c70068ec305d9ce9412d53a1934e66acb0cf0da09eec11f6a68f50",
    "UNICODE-LICENSE.txt": "e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96",
}


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def field(key):
    match = re.search(rf'^ *{key}: "(\d+\.\d+\.\d+)"$', Path("package.blood").read_text(), re.M)
    if not match:
        raise SystemExit(f"Missing package {key}")
    return match[1]


def stage(prefix, version):
    subprocess.run(["sh", "scripts/install.sh", prefix], check=True)
    binary = prefix / "bin/git-sap"
    if output(binary, "--version") != f"git-sap {version}":
        raise SystemExit("Rebuild git-sap and check VERSION against package.blood")
    if output("lipo", "-archs", binary) != "arm64" or "minos 15.0\n" not in output("vtool", "-show-build", binary):
        raise SystemExit("Expected a macOS 15 arm64 binary")
    subprocess.run(["codesign", "--verify", "--strict", binary], check=True)
    for lib in output("otool", "-L", binary).splitlines()[1:]:
        if not lib.strip().startswith(("/usr/lib/", "/System/Library/")):
            raise SystemExit(f"Unexpected runtime dependency: {lib}")
    for name in ("LICENSE", "THIRD_PARTY_NOTICES.txt"):
        shutil.copyfile(name, prefix / name)
    for name, digest in NOTICES.items():
        url = f"https://raw.githubusercontent.com/anomalyco/blood/v{field('toolchain')}/{name}"
        with urlopen(url, timeout=30) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"Check the upstream license change in {name}")
        (prefix / name).write_bytes(data)


def archive(prefix, target):
    # Normalize ownership, timestamps and permissions without re-signing or
    # otherwise modifying the executable tested by the integration suite.
    with target.open("wb") as file, gzip.GzipFile(filename="", fileobj=file, mode="wb", mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for path in sorted(prefix.rglob("*")):
                if path.is_file():
                    rel = path.relative_to(prefix)
                    entry = tarfile.TarInfo(f"{target.name.removesuffix('.tar.gz')}/{rel}")
                    entry.mode = 0o755 if rel == Path("bin/git-sap") else 0o644
                    entry.size = path.stat().st_size
                    with path.open("rb") as source:
                        tar.addfile(entry, source)
    if target.stat().st_size > 1024 * 1024:
        raise SystemExit("Archive exceeds the 1 MiB download budget")


def main():
    os.chdir(ROOT)
    version = field("version")
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DIST) as temp:
        work = Path(temp)
        prefix = work / "stage"
        stage(prefix, version)
        candidate = work / f"git-sap-{version}-macos-arm64.tar.gz"
        archive(prefix, candidate)
        checksum = hashlib.sha256(candidate.read_bytes()).hexdigest()
        manifest = work / "SHA256SUMS"
        manifest.write_text(f"{checksum}  {candidate.name}\n")
        for path in (candidate, manifest):
            path.replace(DIST / path.name)
    print((DIST / "SHA256SUMS").read_text(), end="")


if __name__ == "__main__":
    main()
