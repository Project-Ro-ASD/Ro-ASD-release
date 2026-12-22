#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "packages/ro-asd-defaults"
VERSION = PKG / "VERSION.yaml"
POLICY = PKG / "defaults-policy-v1.json"
PAYLOADS = PKG / "PAYLOADS.json"
SPEC = PKG / "ro-asd-defaults.spec"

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

def parse_mimeapps(text: str) -> dict[str, dict[str, list[str]]]:
    """[Bölüm] -> {mime: [desktop id, ...]}; yinelenen anahtar hatadır."""
    sections: dict[str, dict[str, list[str]]] = {}
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = sections.setdefault(line[1:-1], {})
            continue
        if current is None or "=" not in line:
            raise ValueError(f"mimeapps satırı bölüm dışında ya da bozuk: {line}")
        key, value = (part.strip() for part in line.split("=", 1))
        if key in current:
            raise ValueError(f"mimeapps yinelenen tür: {key}")
        current[key] = [item for item in value.split(";") if item]
    return sections


def check_default_applications(policy: dict) -> None:
    """mimeapps.list, politikadaki default_applications ile birebir aynı olmalı."""
    spec = policy["default_applications"]
    expected: dict[str, list[str]] = {}
    for handler, mimes in spec["handlers"].items():
        for mime in mimes:
            if mime in expected:
                raise ValueError(f"policy: {mime} iki uygulamaya verilmiş")
            expected[mime] = [handler]
    source = PKG / "xdg" / Path(spec["file"]).name
    sections = parse_mimeapps(source.read_text(encoding="utf-8"))
    if source.name != "mimeapps.list":
        # XDG: masaüstüne özel (kde-mimeapps.list) dosyada yalnız [Default Applications]
        # geçerlidir; GLib [Added Associations] bölümünü reddeder.
        raise ValueError(f"varsayılan uygulama dosyası genel mimeapps.list olmalı: {source.name}")
    for section in ("Added Associations", "Default Applications"):
        if sections.get(section) != expected:
            got = sections.get(section, {})
            diff = sorted(
                (set(got) ^ set(expected))
                | {mime for mime in got.keys() & expected.keys() if got[mime] != expected[mime]}
            )
            raise ValueError(f"{source.name} [{section}] politikayla uyuşmuyor: {diff}")
    forbidden = set(spec["forbidden_handlers"])
    for section in sections.values():
        for mime, handlers in section.items():
            if forbidden & set(handlers):
                raise ValueError(f"{source.name}: {mime} kaldırılan uygulamaya bağlı")


FIREFOX_PREFS = "/usr/lib64/firefox/browser/defaults/preferences/00-ro-asd-defaults.js"


def check_firefox_defaults(policy: dict, payloads: dict) -> None:
    """Firefox tercihleri politikayla aynı, kilitsiz ve Fedora bağlantısız olmalı."""
    sources = {
        item["path"]: (PKG / item["source"]).read_text(encoding="utf-8")
        for item in payloads["payloads"] if item["class"] == "firefox-default"
    }
    text = sources[FIREFOX_PREFS]
    code = [line for line in text.splitlines() if line.strip() and not line.startswith("//")]
    prefs = {}
    for line in code:
        # Yalnız pref(): lockPref/user_pref kullanıcının seçimini ezer.
        match = re.fullmatch(r'pref\("([^"]+)", ("[^"]*")\);', line)
        if not match or match.group(1) in prefs:
            raise ValueError(f"firefox tercihi bozuk, kilitli ya da yinelenen: {line}")
        prefs[match.group(1)] = json.loads(match.group(2))
    expected = {e["key"]: e["value"] for e in policy["owned_defaults"] if e["path"] == FIREFOX_PREFS}
    if prefs != expected:
        raise ValueError(f"firefox tercihleri politikayla uyuşmuyor: {sorted(set(prefs.items()) ^ set(expected.items()))}")
    if Path(FIREFOX_PREFS).name >= "firefox-redhat-default-prefs.js":
        raise ValueError("firefox tercih dosyası Fedora'nınkinden önce sıralanmalı (son okunan kazanır)")
    langs = (PKG / "firefox/langpacks.txt").read_text(encoding="utf-8").split()
    if "tr" not in langs or "en-US" in langs or langs != sorted(set(langs)):
        raise ValueError("firefox/langpacks.txt sıralı ve tekil olmalı, tr içermeli, en-US içermemeli")
    bookmarks = prefs["browser.bookmarks.file"]
    if bookmarks not in sources:
        raise ValueError(f"firefox yer imi dosyası pakette yok: {bookmarks}")
    links = re.findall(r'HREF="([^"]*)"', sources[bookmarks])
    owned = [e["value"] for e in policy["owned_defaults"] if e["path"] == bookmarks]
    if links != owned:
        raise ValueError(f"firefox yer imleri politikayla uyuşmuyor: {links}")


def main() -> int:
    try:
        version = load_version(VERSION)
        if version.get("schema_version") != "1":
            raise ValueError("unsupported VERSION schema")
        if version.get("component") != "ro-asd-defaults":
            raise ValueError("wrong component")
        if version.get("fedora_release") != "44":
            raise ValueError("Fedora release must be 44")

        spec = SPEC.read_text(encoding="utf-8")
        if spec_value(spec, "Version") != version["component_version"]:
            raise ValueError("spec Version mismatch")
        if spec_value(spec, "Release") != version["component_release"] + "%{?dist}":
            raise ValueError("spec Release mismatch")

        policy = json.loads(POLICY.read_text(encoding="utf-8"))
        payloads = json.loads(PAYLOADS.read_text(encoding="utf-8"))
        if policy["schema_version"] != 1 or policy["component"] != "ro-asd-defaults":
            raise ValueError("policy identity mismatch")
        if policy["fedora_release"] != 44:
            raise ValueError("policy Fedora release mismatch")
        if policy["configuration_model"] != "xdg-cascade":
            raise ValueError("defaults must use xdg-cascade")
        principles = policy["principles"]
        for field in ("write_user_home", "use_etc_skel", "immutable_kconfig"):
            if principles[field] is not False:
                raise ValueError(f"{field} must remain false")
        if principles["config_files_noreplace"] is not True:
            raise ValueError("config_files_noreplace must remain true")
        if principles["preserve_user_overrides"] is not True:
            raise ValueError("preserve_user_overrides must remain true")

        forbidden_exact = set(policy["forbidden_exact_paths"])
        forbidden_prefixes = tuple(policy["forbidden_path_prefixes"])
        delegated = set(policy["temporarily_delegated_paths"])
        if payloads["schema_version"] != 1 or payloads["component"] != "ro-asd-defaults":
            raise ValueError("payload manifest identity mismatch")

        seen = set()
        for item in payloads["payloads"]:
            path = item["path"]
            if not path.startswith("/"):
                raise ValueError(f"payload must be absolute: {path}")
            if path in seen:
                raise ValueError(f"duplicate payload path: {path}")
            seen.add(path)
            if path in forbidden_exact or path in delegated or path.startswith(forbidden_prefixes):
                raise ValueError(f"forbidden or delegated payload path: {path}")
            if item.get("class") == "xdg-default":
                # Sistem geneli KConfig varsayılanı: /etc/xdg altında, kaynağı pakette,
                # [$i] (değiştirilemez) işareti yok, spec'te %config(noreplace).
                if not path.startswith("/etc/xdg/"):
                    raise ValueError(f"xdg default must live under /etc/xdg: {path}")
                source = PKG / item["source"]
                if "[$i]" in source.read_text(encoding="utf-8"):
                    raise ValueError(f"immutable KConfig marker in {item['source']}")
                spec_path = "%{_sysconfdir}" + path[len("/etc"):]
                if f"%config(noreplace) {spec_path}" not in spec:
                    raise ValueError(f"spec must package {path} as %config(noreplace)")
                owned = {entry["path"] for entry in policy.get("owned_defaults", [])}
                if path not in owned:
                    raise ValueError(f"xdg default missing from owned_defaults: {path}")
        for entry in policy.get("owned_defaults", []):
            # Eski yol (ör. kde-mimeapps.list) politikada kalırsa paket onu artık taşımaz.
            if entry["path"] not in seen:
                raise ValueError(f"owned_defaults path is not a payload: {entry['path']}")
        check_default_applications(policy)
        check_firefox_defaults(policy, payloads)
    except (OSError, KeyError, ValueError, json.JSONDecodeError) as error:
        print(f"HATA: {error}", file=sys.stderr)
        return 1

    print("OK: ro-asd-defaults ownership contract is fail-closed")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
