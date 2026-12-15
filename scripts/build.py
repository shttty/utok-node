"""Fetch only immutable tokenizer build inputs, never the OMP distribution."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import json
import shutil
import os
import re
import subprocess
import sys
import urllib.request

REPO = "can1357/oh-my-pi"
API = f"https://api.github.com/repos/{REPO}"
TARGET = Path(os.environ.get("CARGO_TARGET_DIR", "target")).resolve()
PIN = Path("upstream.json")


def log(message):
    print(datetime.now(timezone.utc).isoformat(), message, flush=True)


def get(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def release():
    pkg = json.loads(get("https://registry.npmjs.org/@oh-my-pi%2fpi-natives/latest"))
    version = pkg["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(version)
    commit = json.loads(get(f"{API}/commits/v{version}"))["sha"]
    return {"version": version, "commit": commit}


def prepare(pin):
    commit = pin["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or not re.fullmatch(r"\d+\.\d+\.\d+", pin["version"]):
        raise ValueError("Expected a pinned upstream commit and release version")
    root = TARGET / "omp" / commit
    if (root / ".ready").exists():
        return root
    log(f"Getting utok {commit}")
    tree = json.loads(get(f"{API}/git/trees/{commit}?recursive=1"))
    if tree["truncated"]:
        raise RuntimeError("Incomplete upstream tree")

    def fetch(item):
        name = item["path"]
        if item["type"] != "blob":
            return
        rel = name.removeprefix("crates/natives/")
        if not (name == "LICENSE" or name == "crates/natives/src/utils.rs" or
                name.startswith("crates/natives/data/") or
                (name.startswith("crates/natives/src/utok/") and name.endswith(".rs") and "/tests/" not in name)):
            return
        data = get(f"https://raw.githubusercontent.com/{REPO}/{commit}/{name}")
        if len(data) != item["size"]:
            raise ValueError(f"Incomplete download: {name}")
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(fetch, tree["tree"]))
    (root / ".ready").touch()
    return root


def model_resolver(pin, root, out):
    # Fetch tarballs without installing their dependencies (pi-utils depends on pi-natives).
    for name in ("pi-catalog", "pi-utils"):
        dest = root / "node_modules" / "@oh-my-pi" / name
        if not (dest / ".ready").exists():
            dest.mkdir(parents=True, exist_ok=True)
            package = f"@oh-my-pi/{name}@{pin['version']}"
            archive = subprocess.check_output(
                ["npm", "pack", package, "--ignore-scripts", "--silent"], cwd=root, text=True
            ).strip()
            subprocess.run(["tar", "-xzf", archive, "-C", dest, "--strip-components=1"], cwd=root, check=True)
            (dest / ".ready").touch()
        shutil.copyfile(dest / "LICENSE", out / f"LICENSE.{name}")
    entry = root / "node_modules/@oh-my-pi/pi-catalog/src/model-tokenizer.ts"
    subprocess.run(["npm", "exec", "--yes", "--package=rolldown@1.5.0", "--", "rolldown",
                    "--config", "scripts/catalog.mjs"], env={**os.environ, "UTOK_CATALOG": str(entry)}, check=True)


def build(pin):
    root = prepare(pin)
    out = Path("dist").resolve()
    out.mkdir(exist_ok=True)
    model_resolver(pin, root, out)
    notices = root / "THIRD-PARTY-NOTICES.txt"
    if not notices.exists():
        notices.write_bytes(get(f"https://raw.githubusercontent.com/{REPO}/{pin['commit']}/packages/natives/THIRD-PARTY-NOTICES.txt"))
    for item in (root / "LICENSE", notices, root / "data/LICENSE.ctok", *root.glob("data/*.txt")):
        shutil.copyfile(item, out / item.name)
    shutil.copyfile(root / "data/README.md", out / "vocabularies.md")
    log(f"Building utok {pin['version']}")
    triple = "x86_64-unknown-linux-gnu"
    env = {**os.environ, "UTOK_SOURCE": str(root)}
    if sysroot := os.environ.get("UTOK_SYSROOT"):
        base = Path(sysroot).resolve(strict=True)
        gcc = base / "usr/lib/gcc/x86_64-linux-gnu/8"
        # Debian dev packages use absolute links into /lib; resolve inside the sysroot.
        links = TARGET / "sysroot-links"
        links.mkdir(parents=True, exist_ok=True)
        for so in (base / "usr/lib/x86_64-linux-gnu").glob("*.so"):
            if so.is_symlink() and so.readlink().is_absolute():
                local = links / so.name
                local.unlink(missing_ok=True)
                local.symlink_to(base / so.readlink().relative_to("/"))
        env["UTOK_GCC_DIR"] = str(gcc)
        env["CFLAGS_x86_64_unknown_linux_gnu"] = f"--sysroot={base} -isystem {base}/usr/include/x86_64-linux-gnu"
        env["CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUSTFLAGS"] = (
            f"-Clink-arg=--sysroot={base} -Clink-arg=-B{gcc}/ "
            f"-Lnative={links} -Lnative={base}/usr/lib/x86_64-linux-gnu -Lnative={base}/lib/x86_64-linux-gnu"
        )
    subprocess.run(["cargo", "build", "--locked", "--release", "--target", triple], check=True, env=env)
    binary = TARGET / triple / "release/libutok_node.so"
    versions = subprocess.check_output(["readelf", "-WV", binary], text=True)
    required = max(tuple(map(int, v.split("."))) for v in re.findall(r"GLIBC_([0-9.]+)", versions))
    if required > (2, 28) or "GLIBC_ABI_DT_RELR" in versions:
        raise RuntimeError("Native module exceeds glibc 2.28; use the Debian 10 UTOK_SYSROOT")
    log(f"GLIBC_{'.'.join(map(str, required))} <= GLIBC_2.28; no GLIBC_ABI_DT_RELR")
    shutil.copyfile(binary, out / "utok.node")
    log("Built dist/utok.node")


if __name__ == "__main__":
    updating = "--update" in sys.argv
    selected = release() if updating else json.loads(PIN.read_bytes())
    build(selected)
    if updating:
        subprocess.run(["npm", "test"], check=True)
        PIN.write_text(json.dumps(selected, indent=2) + "\n", encoding="utf8")
