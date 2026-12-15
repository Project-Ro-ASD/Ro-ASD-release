#!/usr/bin/env python3
"""Fail-closed checks for ro-asd-branding (Branding Contract v2).

Without arguments the source tree is checked: VERSION/spec agreement, the
contract principles, package relations, logo source hashes and that every
payload path is allowed by the contract. With ``--rpm FILE`` the built binary
RPM's file list must match PAYLOADS.json exactly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "packages/ro-asd-branding"
VERSION = PKG / "VERSION.yaml"
CONTRACT = PKG / "branding-contract-v2.json"
PAYLOADS = PKG / "PAYLOADS.json"
SPEC = PKG / "ro-asd-branding.spec"
LOGOS = PKG / "logos"

HICOLOR = re.compile(
    r"^/usr/share/icons/hicolor/(?P<size>\d+x\d+|scalable)/(?P<context>apps|places)/"
    r"(?P<name>[a-z0-9-]+)\.(?P<ext>png|svg)$"
)
# Paket dosyası sayılmayan yollar: belge ve lisans dizinleri.
DOC_PREFIXES = ("/usr/share/doc/", "/usr/share/licenses/")


def load_version(path: Path) -> dict[str, str]:
    result = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        result[key] = value
    return result


def spec_value(text: str, field: str) -> str:
    match = re.search(rf"^{field}:\s+(\S+)\s*$", text, flags=re.MULTILINE)
    if not match:
        raise ValueError(f"spec missing {field}")
    return match.group(1)


def spec_tags(text: str, tag: str) -> set[str]:
    return {
        match.group(1).split()[0]
        for match in re.finditer(rf"^{tag}:\s+(.+?)\s*$", text, flags=re.MULTILINE)
    }


def path_allowed(path: str, contract: dict) -> bool:
    if path in contract["reserved_exact_paths"]:
        return False
    if path.startswith(tuple(contract["reserved_path_prefixes"])):
        return False
    if path in contract["allowed_exact_paths"]:
        return True
    if path.startswith(tuple(contract["allowed_path_prefixes"])):
        return True
    match = HICOLOR.match(path)
    return bool(match and match.group("name") in contract["allowed_icon_names"])


def check_logo_sources() -> None:
    listed = {}
    for line in (LOGOS / "SOURCE").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, name = line.split(maxsplit=1)
        listed[name] = digest
    present = {path.name for path in LOGOS.glob("*.svg")}
    if present != set(listed):
        raise ValueError("logos/SOURCE ile SVG dosyaları uyuşmuyor")
    for name, digest in listed.items():
        data = (LOGOS / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"logo kaynağı SOURCE'taki özetle uyuşmuyor: {name}")
        text = data.decode("utf-8")
        if "<image" in text or "data:image" in text:
            raise ValueError(f"SVG gömülü raster içeriyor: {name}")
        if "<text" in text:
            raise ValueError(f"SVG yola çevrilmemiş yazı içeriyor: {name}")


def check_tree() -> None:
    version = load_version(VERSION)
    if version.get("schema_version") != "1":
        raise ValueError("unsupported VERSION schema")
    if version.get("component") != "ro-asd-branding":
        raise ValueError("wrong component")
    if version.get("fedora_release") != "44":
        raise ValueError("Fedora release must be 44")
    if version.get("branding_schema") != "2":
        raise ValueError("branding_schema must be 2")

    spec = SPEC.read_text(encoding="utf-8")
    if spec_value(spec, "Version") != version["component_version"]:
        raise ValueError("spec Version mismatch")
    if spec_value(spec, "Release") != version["component_release"] + "%{?dist}":
        raise ValueError("spec Release mismatch")

    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    payloads = json.loads(PAYLOADS.read_text(encoding="utf-8"))
    if contract["schema_version"] != 2 or contract["component"] != "ro-asd-branding":
        raise ValueError("branding contract identity mismatch")
    if contract["fedora_release"] != 44:
        raise ValueError("branding contract Fedora release mismatch")

    principles = contract["principles"]
    for field in ("replace_fedora_release_files", "provide_system_release", "duplicate_theme_assets"):
        if principles[field] is not False:
            raise ValueError(f"{field} must remain false")
    for field in ("provide_system_logos", "overwrite_fedora_logo_paths"):
        if principles[field] is not True:
            raise ValueError(f"{field} must be true in contract v2")

    relations = contract["package_relations"]
    for tag, key in (("Provides", "provides"), ("Obsoletes", "obsoletes"), ("Conflicts", "conflicts")):
        if spec_tags(spec, tag) != set(relations[key]):
            raise ValueError(f"spec {tag} contract ile uyuşmuyor")
    for token in ("system-release", "os-release", "EFI/fedora", "RPM-GPG-KEY", ".repo"):
        if token in spec:
            raise ValueError(f"spec ro-asd-branding kapsamı dışında: {token}")

    check_logo_sources()

    if payloads["schema_version"] != 2 or payloads["component"] != "ro-asd-branding":
        raise ValueError("payload manifest identity mismatch")
    seen = set()
    for item in payloads["payloads"]:
        path = item["path"]
        if not path.startswith("/"):
            raise ValueError(f"payload must be absolute: {path}")
        if path in seen:
            raise ValueError(f"duplicate payload path: {path}")
        seen.add(path)
        if not path_allowed(path, contract):
            raise ValueError(f"payload path not allowed by contract v2: {path}")
        source = item.get("source")
        if source and not (PKG / source).is_file():
            raise ValueError(f"payload source missing: {source}")
    for required in contract["allowed_exact_paths"]:
        if required not in seen:
            raise ValueError(f"contract path missing from payloads: {required}")
    for name in contract["allowed_icon_names"]:
        if f"/usr/share/icons/hicolor/scalable/apps/{name}.svg" not in seen:
            raise ValueError(f"scalable icon missing from payloads: {name}")


def check_rpm(rpm_path: Path) -> None:
    output = subprocess.check_output(
        ["rpm", "-qp", "--qf", "[%{FILEMODES:perms} %{FILENAMES}\n]", str(rpm_path)],
        text=True,
        stderr=subprocess.DEVNULL,
    )
    files = set()
    for line in output.splitlines():
        perms, path = line.split(" ", 1)
        if perms.startswith("d") or path.startswith(DOC_PREFIXES):
            continue
        files.add(path)
    expected = {
        item["path"] for item in json.loads(PAYLOADS.read_text(encoding="utf-8"))["payloads"]
    }
    if files != expected:
        extra = sorted(files - expected)
        missing = sorted(expected - files)
        raise ValueError(f"RPM dosyaları PAYLOADS.json ile uyuşmuyor; fazla={extra} eksik={missing}")
    provides = subprocess.check_output(
        ["rpm", "-qp", "--provides", str(rpm_path)], text=True, stderr=subprocess.DEVNULL
    )
    if not re.search(r"^system-logos = ", provides, flags=re.MULTILINE):
        raise ValueError("RPM system-logos sağlamıyor")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rpm", type=Path, help="built ro-asd-branding noarch RPM")
    args = parser.parse_args()
    try:
        check_tree()
        if args.rpm:
            check_rpm(args.rpm)
    except (OSError, KeyError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError) as error:
        print(f"HATA: {error}", file=sys.stderr)
        return 1
    if args.rpm:
        print(f"OK: {args.rpm.name} dosya listesi PAYLOADS.json ile aynı")
    else:
        print("OK: ro-asd-branding contract v2 is fail-closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
