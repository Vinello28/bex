#!/usr/bin/env python3
"""Bundle runtime ICU shared libraries into src-tauri/target/linux-libs
and set DT_RUNPATH before Tauri packages .deb/.rpm artifacts.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections import deque
from pathlib import Path

BINARY_NAME = "bex-latex-studio"
ICU_SONAME_RE = re.compile(r"^libicu[^/]*\.so\.")
NEEDED_RE = re.compile(r"\(NEEDED\)\s+.*\[([^\]]+)\]")
RUNPATH_RE = re.compile(r"\(RUNPATH\)\s+.*\[([^\]]+)\]")
RPATH_RE = re.compile(r"\(RPATH\)\s+.*\[([^\]]+)\]")
LDD_LINE_RE = re.compile(r"^\s*(\S+)\s+=>\s+(.+?)\s+\(0x[0-9a-fA-F]+\)\s*$")
LDD_NOT_FOUND_RE = re.compile(r"^\s*(\S+)\s+=>\s+not found\s*$")

BIN_RUNPATH = "$ORIGIN/../lib/bex-latex-studio"
LIB_RUNPATH = "$ORIGIN"


def run_cmd(cmd: list[str]) -> str:
    """Run a subprocess command under LC_ALL=C and return stdout."""
    env = {**os.environ, "LC_ALL": "C"}
    try:
        res = subprocess.run(cmd, check=True, text=True, capture_output=True, env=env)
        return res.stdout
    except subprocess.CalledProcessError as exc:
        msg = [
            f"Command failed ({exc.returncode}): {' '.join(cmd)}",
            f"stdout:\n{exc.stdout.strip()}" if exc.stdout else "",
            f"stderr:\n{exc.stderr.strip()}" if exc.stderr else "",
        ]
        raise RuntimeError("\n".join(part for part in msg if part)) from exc


def is_icu_soname(soname: str) -> bool:
    """Return True if soname is an ICU shared library that must be bundled."""
    return bool(ICU_SONAME_RE.match(soname))


def find_target_binary(src_tauri: Path) -> Path:
    """Locate the newest compiled target binary matching the active Tauri profile."""
    profile = "debug" if os.environ.get("TAURI_ENV_DEBUG", "").lower() == "true" else "release"
    triple = os.environ.get("TAURI_ENV_TARGET_TRIPLE", "").strip()
    target_root = src_tauri / "target"

    candidates: list[Path] = []
    if triple:
        candidates.append(target_root / triple / profile / BINARY_NAME)
    candidates.append(target_root / profile / BINARY_NAME)
    if not triple and target_root.is_dir():
        candidates.extend(target_root.glob(f"*/{profile}/{BINARY_NAME}"))

    existing: dict[Path, float] = {}
    for candidate in candidates:
        if candidate.is_file():
            resolved = candidate.resolve()
            existing[candidate] = resolved.stat().st_mtime

    if not existing:
        searched = ", ".join(str(c) for c in candidates)
        raise FileNotFoundError(
            f"Could not find compiled binary '{BINARY_NAME}' for profile '{profile}'. Checked: {searched}"
        )

    return max(existing.items(), key=lambda item: item[1])[0]


def get_needed_sonames(elf_path: Path) -> list[str]:
    """Extract direct DT_NEEDED SONAME entries from an ELF binary or shared object."""
    out = run_cmd(["readelf", "-d", str(elf_path)])
    needed: list[str] = []
    for line in out.splitlines():
        match = NEEDED_RE.search(line)
        if match:
            needed.append(match.group(1))
    return needed


def get_ldd_map(elf_path: Path) -> dict[str, Path | None]:
    """Run ldd on elf_path and map SONAME -> resolved Path (or None if not found)."""
    out = run_cmd(["ldd", str(elf_path)])
    mapping: dict[str, Path | None] = {}
    for line in out.splitlines():
        not_found = LDD_NOT_FOUND_RE.match(line)
        if not_found:
            mapping[not_found.group(1)] = None
            continue
        match = LDD_LINE_RE.match(line)
        if match:
            soname, raw_path = match.group(1), match.group(2).strip()
            candidate = Path(raw_path)
            mapping[soname] = candidate if candidate.is_file() else None
    return mapping


def resolve_icu_soname(
    soname: str,
    owner_ldd: dict[str, Path | None],
    linux_libs_dir: Path,
) -> Path:
    """Resolve an ICU SONAME via ldd, falling back to already-staged linux-libs for idempotency."""
    resolved = owner_ldd.get(soname)
    if resolved is not None and resolved.is_file():
        return resolved.resolve()

    staged = linux_libs_dir / soname
    if staged.is_file():
        return staged.resolve()

    raise FileNotFoundError(
        f"Failed to resolve required ICU shared library '{soname}' via ldd or '{staged}'"
    )


def collect_icu_dependencies(binary_path: Path, linux_libs_dir: Path) -> dict[str, Path]:
    """Recursively collect only libicu*.so.* DT_NEEDED dependencies starting from binary_path."""
    resolved_by_name: dict[str, Path] = {}
    queue: deque[Path] = deque([binary_path])
    visited_owners: set[Path] = set()

    while queue:
        owner = queue.popleft()
        owner_real = owner.resolve()
        if owner_real in visited_owners:
            continue
        visited_owners.add(owner_real)

        icu_needed = [s for s in get_needed_sonames(owner) if is_icu_soname(s)]
        if not icu_needed:
            continue

        owner_ldd = get_ldd_map(owner)
        for soname in icu_needed:
            resolved = resolve_icu_soname(soname, owner_ldd, linux_libs_dir)
            if soname in resolved_by_name:
                if resolved_by_name[soname] != resolved:
                    raise RuntimeError(
                        f"Conflicting sources for '{soname}': {resolved_by_name[soname]} vs {resolved}"
                    )
            else:
                resolved_by_name[soname] = resolved
                queue.append(resolved)

    return resolved_by_name


def stage_and_patch_libs(
    resolved_by_name: dict[str, Path], staging_dir: Path, linux_libs_dir: Path
) -> None:
    """Copy dereferenced ICU .so files into staging_dir, set DT_RUNPATH='$ORIGIN', and swap."""
    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    staging_dir.mkdir(parents=True, exist_ok=True)

    for soname in sorted(resolved_by_name):
        src = resolved_by_name[soname].resolve()
        dst = staging_dir / soname
        shutil.copy2(src, dst)
        os.chmod(dst, 0o755)
        run_cmd(["patchelf", "--set-rpath", LIB_RUNPATH, str(dst)])

    if linux_libs_dir.exists():
        shutil.rmtree(linux_libs_dir)
    staging_dir.rename(linux_libs_dir)


def patch_main_binary(binary_path: Path) -> None:
    """Set DT_RUNPATH on binary_path without --force-rpath."""
    os.chmod(binary_path, binary_path.stat().st_mode | 0o200)
    run_cmd(["patchelf", "--set-rpath", BIN_RUNPATH, str(binary_path)])


def check_runpath_only(elf_path: Path, expected_runpath: str) -> None:
    """Assert elf_path has DT_RUNPATH == expected_runpath and zero DT_RPATH entries."""
    out = run_cmd(["readelf", "-d", str(elf_path)])
    rpaths = [m.group(1) for line in out.splitlines() if (m := RPATH_RE.search(line))]
    if rpaths:
        raise RuntimeError(f"{elf_path} unexpectedly contains legacy DT_RPATH: {rpaths}")

    runpaths = [m.group(1) for line in out.splitlines() if (m := RUNPATH_RE.search(line))]
    if expected_runpath not in runpaths:
        raise RuntimeError(
            f"{elf_path} missing expected DT_RUNPATH '{expected_runpath}'. Found: {runpaths}"
        )


def check_exported_symbols(binary_path: Path) -> None:
    """Assert binary_path exports zero hb_* and zero error symbols in .dynsym."""
    out = run_cmd(["nm", "-D", "--defined-only", str(binary_path)])
    bad_symbols: list[str] = []
    for line in out.splitlines():
        parts = line.split()
        if not parts:
            continue
        sym = parts[-1].split("@", 1)[0]
        if sym == "error" or sym.startswith("hb_"):
            bad_symbols.append(sym)
    if bad_symbols:
        sample = ", ".join(sorted(set(bad_symbols))[:15])
        raise RuntimeError(
            f"{binary_path} exports forbidden dynamic symbols ({len(bad_symbols)}): {sample}"
        )


def verify_bundle(binary_path: Path, linux_libs_dir: Path) -> list[str]:
    """Run all post-staging checks on binary_path and bundled ICU libraries."""
    bundled = sorted(p for p in linux_libs_dir.iterdir() if p.is_file() and is_icu_soname(p.name))
    names = [p.name for p in bundled]

    if not any(name.startswith("libicuuc.so.") for name in names):
        raise RuntimeError(f"Expected libicuuc.so.* in {linux_libs_dir}, found: {names}")
    if not any(name.startswith("libicudata.so.") for name in names):
        raise RuntimeError(f"Expected libicudata.so.* in {linux_libs_dir}, found: {names}")

    check_runpath_only(binary_path, BIN_RUNPATH)
    for so_path in bundled:
        check_runpath_only(so_path, LIB_RUNPATH)

    check_exported_symbols(binary_path)
    return names


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    src_tauri = repo_root / "src-tauri"
    linux_libs_dir = src_tauri / "target" / "linux-libs"
    staging_dir = src_tauri / "target" / "linux-libs.tmp"

    binary_path = find_target_binary(src_tauri)
    resolved_by_name = collect_icu_dependencies(binary_path, linux_libs_dir)
    if not resolved_by_name:
        raise RuntimeError(f"No libicu*.so.* DT_NEEDED dependencies found on {binary_path}")

    stage_and_patch_libs(resolved_by_name, staging_dir, linux_libs_dir)
    patch_main_binary(binary_path)
    bundled_names = verify_bundle(binary_path, linux_libs_dir)

    print(
        f"[bundle-linux-libs] Patched {binary_path} and bundled {len(bundled_names)} ICU library(s) into {linux_libs_dir}: "
        + ", ".join(bundled_names)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
