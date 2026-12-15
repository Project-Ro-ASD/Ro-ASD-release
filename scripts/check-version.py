#!/usr/bin/env python3
"""Validate VERSION.yaml, the ro-asd-release spec and its identity contract.

Branding Contract v2 (docs/BRANDING-CONTRACT-V2.md): ro-asd-release owns the
system identity and replaces fedora-release, but Fedora's internal names
(VERSION_ID=44, ID_LIKE=fedora, %{fedora}, $releasever, EFI/fedora, repo ids,
RPM-GPG-KEY-fedora) stay untouched.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from version_lib import load_version, validate_version

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "packages/ro-asd-release"

REQUIRED_PROVIDES = [
    "fedora-release = %{fedora_version}",
    "fedora-release-common = %{fedora_version}",
    "system-release",
    "system-release(%{fedora_version})",
    "system-release(releasever) = %{fedora_version}",
    "base-module(platform:f%{fedora_version})",
]
REQUIRED_OBSOLETES = [
    "fedora-release",
    "fedora-release-common",
    "fedora-release-identity",
    "fedora-release-identity-kde",
    "fedora-release-identity-kde-desktop",
    "fedora-release-kde",
    "fedora-release-kde-desktop",
]
REQUIRED_OS_RELEASE = {
    "NAME": "Ro-ASD",
    "ID": "ro-asd",
    "ID_LIKE": "fedora",
    "VERSION_ID": "44",
    "PRETTY_NAME": "Ro-ASD 44 Beta",
    "LOGO": "ro-asd-logo",
    "VARIANT_ID": "kde",
    "CPE_NAME": "cpe:/o:fedoraproject:fedora:44",
}
# Dokunulmayacaklar: bu paket depo, anahtar, EFI ve çekirdek yollarına girmez.
FORBIDDEN_SPEC_TOKENS = [
    "RPM-GPG-KEY",
    ".repo",
    "yum.repos.d",
    "EFI/fedora",
    "/boot/efi",
    "grub2-editenv",
    "grubenv",
]
REQUIRED_MACROS = [
    re.compile(r"^%fedora\s+44$", re.MULTILINE),
    re.compile(r"^%fc44\s+1$", re.MULTILINE),
    re.compile(r"^%distcore\s+\.fc%\{fedora\}$", re.MULTILINE),
]


def spec_value(spec: str, field: str) -> str:
    match = re.search(rf"^{field}:\s+(\S+)\s*$", spec, flags=re.MULTILINE)
    if not match:
        raise ValueError(f"spec içinde {field} bulunamadı")
    return match.group(1)


def spec_tags(spec: str, tag: str) -> set[str]:
    return {
        match.group(1).strip()
        for match in re.finditer(rf"^{tag}:\s+(.+?)\s*$", spec, flags=re.MULTILINE)
    }


def parse_os_release(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition("=")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key] = value
    return values


def check_vendored_fedora_files() -> None:
    fedora_dir = PKG / "fedora"
    listed: set[str] = set()
    for line in (fedora_dir / "SOURCE").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, path = line.split(maxsplit=1)
        listed.add(path)
        actual = hashlib.sha256((fedora_dir / path).read_bytes()).hexdigest()
        if actual != digest:
            raise ValueError(f"Fedora dosyası değiştirilmiş: fedora/{path}")
    present = {
        str(path.relative_to(fedora_dir))
        for path in fedora_dir.rglob("*")
        if path.is_file() and path.name != "SOURCE"
    }
    if present != listed:
        raise ValueError(
            "fedora/SOURCE listesi ile dosyalar uyuşmuyor: "
            + ", ".join(sorted(present ^ listed))
        )
    macros = (fedora_dir / "usr/lib/rpm/macros.d/macros.dist").read_text(encoding="utf-8")
    for pattern in REQUIRED_MACROS:
        if not pattern.search(macros):
            raise ValueError(f"macros.dist içinde beklenen satır yok: {pattern.pattern}")


# ro-Installer install_preflight.dart /usr/lib/ro-asd/release.json'ı bu değerlerle
# karşılaştırır; farklıysa kurulum "release_metadata_mismatch" ile durur.
# base.distribution tabanı anlatır, ürün adını değil: kimlik Ro-ASD olsa da
# "Fedora Linux" kalır.
INSTALLER_RELEASE_CONTRACT = {
    ("schema_version",): "ro-asd-release-metadata-v1",
    ("product", "name"): "Ro-ASD",
    ("product", "release"): 44,
    ("base", "distribution"): "Fedora Linux",
    ("base", "release"): 44,
    ("primary_architecture",): "x86_64",
}


def check_installer_release_contract() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/render-release-metadata.py"),
                "--version-file",
                str(ROOT / "VERSION.yaml"),
                "--output-dir",
                tmp,
            ],
            check=True,
        )
        data = json.loads((Path(tmp) / "release.json").read_text(encoding="utf-8"))
    for keys, expected in INSTALLER_RELEASE_CONTRACT.items():
        value = data
        for key in keys:
            value = value.get(key) if isinstance(value, dict) else None
        if value != expected:
            raise ValueError(
                f"release.json {'.'.join(keys)}: ro-Installer {expected!r} bekliyor, "
                f"{value!r} üretildi"
            )


def main() -> int:
    try:
        check_installer_release_contract()
        values = load_version(ROOT / "VERSION.yaml")
        validate_version(values)
        spec = (PKG / "ro-asd-release.spec").read_text(encoding="utf-8")
        if spec_value(spec, "Version") != values["component_version"]:
            raise ValueError("spec Version ile VERSION.yaml component_version uyuşmuyor")
        if spec_value(spec, "Release") != f'{values["component_release"]}%{{?dist}}':
            raise ValueError("spec Release ile VERSION.yaml component_release uyuşmuyor")
        if f'%global fedora_version {values["fedora_release"]}' not in spec:
            raise ValueError("spec fedora_version ile VERSION.yaml fedora_release uyuşmuyor")

        provides = spec_tags(spec, "Provides")
        missing = [item for item in REQUIRED_PROVIDES if item not in provides]
        if missing:
            raise ValueError(f"spec Provides eksik: {', '.join(missing)}")
        obsoletes = spec_tags(spec, "Obsoletes")
        missing = [item for item in REQUIRED_OBSOLETES if item not in obsoletes]
        if missing:
            raise ValueError(f"spec Obsoletes eksik: {', '.join(missing)}")
        for token in FORBIDDEN_SPEC_TOKENS:
            if token in spec:
                raise ValueError(f"spec dokunulmayacak kapsam içeriyor: {token}")

        os_release = parse_os_release(
            (PKG / "identity/os-release").read_text(encoding="utf-8")
        )
        for key, expected in REQUIRED_OS_RELEASE.items():
            if os_release.get(key) != expected:
                raise ValueError(
                    f"os-release {key}: {expected!r} bekleniyor, "
                    f"{os_release.get(key)!r} bulundu"
                )
        if os_release["VERSION_ID"] != values["fedora_release"]:
            raise ValueError("os-release VERSION_ID Fedora sürümüyle uyuşmuyor")
        visible = ("NAME", "PRETTY_NAME", "VERSION", "VARIANT", "DEFAULT_HOSTNAME")
        for key in visible:
            if "fedora" in os_release.get(key, "").lower():
                raise ValueError(f"os-release {key} kullanıcıya Fedora adını gösteriyor")

        system_release = (PKG / "identity/system-release").read_text(encoding="utf-8")
        if not re.fullmatch(r"Ro-ASD release 44 \([^)]*\)\n", system_release):
            raise ValueError("identity/system-release 'Ro-ASD release 44 (...)' biçiminde değil")

        check_vendored_fedora_files()

        hook = PKG / "kernel-install/95-ro-asd-title.install"
        hook_text = hook.read_text(encoding="utf-8")
        for token in ("EFI/fedora", "grub2-editenv", "grub2-mkconfig"):
            if token in hook_text:
                raise ValueError(f"kernel-install kancası dokunulmayacak kapsam içeriyor: {token}")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"HATA: {error}", file=sys.stderr)
        return 1
    print("OK: VERSION.yaml, ro-asd-release.spec ve kimlik sözleşmesi (v2) uyumlu")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
