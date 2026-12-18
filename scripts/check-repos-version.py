#!/usr/bin/env python3
from __future__ import annotations

import base64
import configparser
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = ROOT / "packages/ro-asd-repos/VERSION.yaml"
SPEC = ROOT / "packages/ro-asd-repos/ro-asd-repos.spec"
REPO = ROOT / "packages/ro-asd-repos/ro-asd.repo"
FLATHUB = ROOT / "packages/ro-asd-repos/flathub.flatpakrepo"

# Flathub is the second software source after Fedora and Ro-ASD RPMs. The remote
# is the full (unfiltered) Flathub, verified by Flathub's own signing key.
FLATHUB_URL = "https://dl.flathub.org/repo/"
FLATHUB_KEY_SHA256 = "8bdc20abc4e19c0796460beb5bfe0e7aa4138716999e19c6f2dbdd78cc41aeaa"

BETA_MIRRORLIST = "https://packages.ro-asd.org/channels/fedora/$releasever/beta/$basearch.txt"
STABLE_MIRRORLIST = "https://packages.ro-asd.org/channels/fedora/$releasever/stable/$basearch.txt"
DEV_MIRRORLIST = "https://packages.ro-asd.org/channels/fedora/$releasever/dev/$basearch.txt"

# section -> (URL key, URL, enabled). The active beta uses the signed R2 channel;
# no other sections (legacy or source repositories) are allowed.
EXPECTED = {
    "ro-asd-dev": ("mirrorlist", DEV_MIRRORLIST, "0"),
    "ro-asd-beta": ("mirrorlist", BETA_MIRRORLIST, "1"),
    "ro-asd-stable": ("mirrorlist", STABLE_MIRRORLIST, "0"),
}

def load_version(path: Path) -> dict[str, str]:
    data = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        data[key] = value
    return data

def spec_value(text: str, field: str) -> str:
    match = re.search(rf"^{field}:\s+(\S+)\s*$", text, flags=re.MULTILINE)
    if not match:
        raise ValueError(f"spec missing {field}")
    return match.group(1)

def main() -> int:
    try:
        values = load_version(VERSION)
        if values.get("schema_version") != "1":
            raise ValueError("unsupported repos VERSION schema")
        if values.get("component") != "ro-asd-repos":
            raise ValueError("wrong component")
        component_version = values.get("component_version", "")
        if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", component_version):
            raise ValueError("component_version must be a semantic version")
        component_release = values.get("component_release", "")
        if not re.fullmatch(r"[1-9][0-9]*", component_release):
            raise ValueError("component_release must be a positive integer")
        if values.get("fedora_release") != "44":
            raise ValueError("Fedora release must be 44")
        if "public_baseurl" in values:
            raise ValueError("public_baseurl was retired with repo.ro-asd.org")
        if values.get("default_channel") != "beta":
            raise ValueError("initial default channel must be beta")
        if values.get("architecture") != "noarch":
            raise ValueError("ro-asd-repos must stay noarch; the channel is chosen by $basearch")
        if values.get("beta_mirrorlist") != BETA_MIRRORLIST:
            raise ValueError("beta mirrorlist mismatch")

        spec = SPEC.read_text(encoding="utf-8")
        if spec_value(spec, "Version") != values["component_version"]:
            raise ValueError("spec Version mismatch")
        if spec_value(spec, "Release") != values["component_release"] + "%{?dist}":
            raise ValueError("spec Release mismatch")
        if "Requires:       ro-asd-keyring >= 0.1.0" not in spec:
            raise ValueError("keyring dependency missing")
        if spec_value(spec, "BuildArch") != "noarch" or "ExclusiveArch" in spec:
            raise ValueError("spec must be noarch for every architecture")

        if "Recommends:     flatpak\n" not in spec:
            raise ValueError("flatpak weak dependency missing")
        if re.search(r"^Requires:\s*flatpak", spec, re.M):
            raise ValueError("flatpak must stay a weak dependency (Recommends)")
        if "%{_datadir}/flatpak/remotes.d/flathub.flatpakrepo" not in spec:
            raise ValueError("Flathub remote is not installed by the spec")
        flathub = configparser.RawConfigParser(interpolation=None)
        flathub.optionxform = str
        flathub.read(FLATHUB, encoding="utf-8")
        if flathub.sections() != ["Flatpak Repo"]:
            raise ValueError("flathub.flatpakrepo must have one [Flatpak Repo] section")
        remote = flathub["Flatpak Repo"]
        if remote.get("Url") != FLATHUB_URL:
            raise ValueError("Flathub URL mismatch")
        if "Filter" in remote:
            raise ValueError("Flathub remote must not be filtered")
        if hashlib.sha256(base64.b64decode(remote.get("GPGKey", ""), validate=True)).hexdigest() != FLATHUB_KEY_SHA256:
            raise ValueError("Flathub signing key mismatch")

        parser = configparser.RawConfigParser(interpolation=None)
        parser.read(REPO, encoding="utf-8")
        if set(parser.sections()) != set(EXPECTED):
            raise ValueError(f"unexpected repo sections: {parser.sections()}")

        expected_keys = {
            "file:///etc/pki/rpm-gpg/REPODATA-GPG-KEY-ro-asd",
            "file:///etc/pki/rpm-gpg/RPM-GPG-KEY-ro-asd",
        }
        for section, (url_key, url, enabled) in EXPECTED.items():
            cfg = parser[section]
            other_key = "baseurl" if url_key == "mirrorlist" else "mirrorlist"
            # The channel tree must follow the installed Fedora release so that a
            # release upgrade (dnf system-upgrade --releasever=N) switches channels.
            if "$releasever" not in cfg.get("name", "") or re.search(r"/fedora/[0-9]+/", cfg.get(url_key, "")):
                raise ValueError(f"{section}: Fedora release must come from $releasever")
            if cfg.get(url_key) != url or other_key in cfg:
                raise ValueError(f"{section}: {url_key} mismatch")
            if cfg.get("enabled") != enabled:
                raise ValueError(f"{section}: enabled mismatch")
            if cfg.get("gpgcheck") != "1" or cfg.get("repo_gpgcheck") != "1":
                raise ValueError(f"{section}: signature verification must be enabled")
            keys = set(cfg.get("gpgkey", "").split())
            if keys != expected_keys:
                raise ValueError(f"{section}: trust key set mismatch")
            if section in {"ro-asd-dev", "ro-asd-beta", "ro-asd-stable"} and cfg.get("sslverify") != "1":
                raise ValueError(f"{section}: TLS verification must be enabled")
            # Without this, dnf5 asks to import the packaged repodata key and a background
            # query (Ro-Store) waits for an answer forever while holding the system lock.
            # dnf5 only auto-imports keys resolved inside /etc/pki/rpm-gpg or /usr/share/pki/rpm-gpg.
            if cfg.get("auto_import_local_keys") != "1":
                raise ValueError(f"{section}: packaged keys must import without a prompt")
            if cfg.get("skip_if_unavailable") != "0":
                raise ValueError(f"{section}: repository must fail closed")
            # Every channel carries the same reviewed priority.
            if cfg.get("priority", fallback=None) != "10":
                raise ValueError(f"{section}: unexpected repo priority")
    except (OSError, ValueError, configparser.Error) as error:
        print(f"HATA: {error}", file=sys.stderr)
        return 1

    print("OK: ro-asd-repos URLs, defaults, trust policy and Flathub remote are pinned")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
