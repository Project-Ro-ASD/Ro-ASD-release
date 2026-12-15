# Ro-ASD Branding Contract v2

Durum: Faz 1 kararı (2026-12-15). `BRANDING-CONTRACT-V1.md` yerini alır.

## Amaç

Kullanıcının gördüğü her yerde ad ve logo Ro-ASD olur; Fedora adı ve logosu
görünmez. Sistemin işleyişine bağlı Fedora iç adları ise değişmez. Ro-ASD,
Fedora 44 paketlerini olduğu gibi kullanmaya devam eder.

Model Nobara'nın `nobara-release` 44 paketidir. Ultramarine, Bazzite, Aurora
ve Bluefin de kendi `ID` değerini kullanıp `ID_LIKE` ile Fedora'ya bağlanır.

## Sahiplik

| Alan | Sahibi |
| --- | --- |
| Sistem kimliği: `os-release`, `system-release`, `/etc/issue`, `system-release` sanal adları, Fedora'nın işlevsel release dosyaları | `ro-asd-release` |
| GRUB/BLS girdi başlıkları (`kernel-install` kancası) | `ro-asd-release` |
| Dağıtım logoları: `system-logos` sanal adı, Fedora/generic logo yolları, `ro-asd-logo` simgesi | `ro-asd-branding` |
| Plasma teması, duvar kâğıdı, Plymouth teması, simge/imleç temaları | `ro-theme` |
| Masaüstü ve sistem varsayılanları | `ro-asd-defaults` |

Logoların kaynağı Ro-Theme deposundaki `assets/brand/*.svg` dosyalarıdır
(Ro-Theme PR #82). `ro-asd-branding` bu SVG'lerin kopyasını taşır ve PNG
boyutlarını derlemede üretir. Kaynak SVG değişirse önce Ro-Theme'de değişir,
sonra buraya kopyalanır; `packages/ro-asd-branding/logos/SOURCE` kopyalanan
commit'i kaydeder.

## ro-asd-release kuralları

- Fedora'nın `fedora-release`, `fedora-release-common`,
  `fedora-release-identity*`, `fedora-release-kde*` paketlerini `Obsoletes`
  ile kaldırır ve şunları sağlar: `fedora-release`, `fedora-release-common`,
  `system-release`, `system-release(44)`, `system-release(releasever) = 44`,
  `base-module(platform:f44)`.
- Sağlanan Fedora adlarının sürümü `44` olur. Fedora paketlerindeki sürümlü
  istekler (`fedora-release-common >= 38-0.23` gibi) böylece karşılanır.
- `/usr/lib/os-release`: `NAME="Ro-ASD"`, `ID=ro-asd`, `ID_LIKE=fedora`,
  `VERSION_ID=44`, `PRETTY_NAME="Ro-ASD 44 Beta"`, `LOGO=ro-asd-logo`,
  `VARIANT_ID=kde`, ro-asd.org adresleri.
- `/etc/system-release`, `/etc/redhat-release` ve `/etc/fedora-release`
  aynı Ro-ASD satırını gösterir. Bu dosyaların yolu korunur, çünkü onları
  arayan betikler ve GRUB (`GRUB_DISTRIBUTOR`) vardır.
- Fedora'nın işlevsel dosyaları `fedora-release` 44'teki halleriyle, değişmeden
  taşınır: `macros.dist` (`%{fedora}` 44, `%{dist}` `.fc44`), systemd preset
  dosyaları, dnf5 varsayılanları, `system-release-cpe`, swidtag,
  `/etc/dnf/protected.d/plasma-desktop.conf`. Bu kopyalar
  `packages/ro-asd-release/fedora/` altındadır; kaynak sürüm orada yazılıdır.
- Fedora'nın `CPE_NAME` değeri `os-release` içinde aynen kalır; güvenlik
  tarayıcıları Fedora güvenlik duyurularını bununla eşleştirir.
- `REDHAT_BUGZILLA_*` ve `REDHAT_SUPPORT_*` alanları yazılmaz: Ro-ASD hataları
  Fedora'nın hata izleyicisine gitmez. `DEFAULT_HOSTNAME` `ro-asd` olur.
- `fedora-release-identity` ve `fedora-release-variant` sanal adları
  sağlanmaz. Fedora'nın kimlik paketleri bu adlarla `Conflicts` tanımlar ve
  onları yalnız `fedora-release-common` ister.

## ro-asd-branding kuralları

- `system-logos` sağlar; `fedora-logos`, `generic-logos` ve
  `breeze-icon-theme-fedora` ile `Obsoletes`/`Conflicts` tanımlar.
- Ro logolarını `generic-logos`/`fedora-logos` ile aynı yollara koyar:
  hicolor `fedora-logo-icon` ve `start-here`, `system-logo-white.png`,
  Plymouth `spinner/watermark.png`. Ayrıca hicolor `ro-asd-logo` simgesini
  (16–256 px ve scalable) kurar.
- Yalnız `PAYLOADS.json` içinde listelenen yollara dosya koyar;
  `check-branding-policy.py` listeyi sözleşmedeki izinli yollarla karşılaştırır.
- Ro-Theme'in Plymouth temasına, duvar kâğıtlarına ve simge temalarına
  dokunmaz.

## Dokunulmayacaklar

Bu adlar sistemin işleyişine bağlıdır ve hiçbir Ro-ASD paketi bunları
değiştirmez:

- Paket adları (`fedora-*`), `fc44` eki ve `uname -r` çıktısı.
- `EFI/fedora` klasörü. İmzalı shim ve GRUB bu yolu bekler.
- dnf depo kimlikleri (`fedora`, `updates` ...) ve `RPM-GPG-KEY-fedora*`.
- `VERSION_ID=44`, `ID_LIKE=fedora`, `%{fedora}` makrosu ve `$releasever`.
- `/usr/lib/ro-asd/release.json` içindeki `base.distribution` alanı
  `"Fedora Linux"` kalır. Bu alan ürün adını değil tabanı anlatır;
  ro-Installer kurulum öncesi denetimi bu değeri bekler, farklıysa
  `release_metadata_mismatch` ile durur.

`check-version.py` ve `check-branding-policy.py` bu yollara dosya koyan ya da
bu adları değiştiren bir spec'i reddeder.

## Geri dönüş

`ro-asd-release` kaldırılırsa sistem `system-release` sağlayıcısız kalır.
Fedora kimliğine dönmek için `dnf swap ro-asd-release fedora-release-kde-desktop`
ve `dnf swap ro-asd-branding fedora-logos` kullanılır. GRUB başlıkları bir
sonraki `kernel-install` çalışmasında Fedora biçimine döner.
