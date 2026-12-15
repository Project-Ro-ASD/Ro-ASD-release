# ro-asd-release

Ro-ASD sistem kimliği ve sürüm bilgisi (Branding Contract v2,
`docs/BRANDING-CONTRACT-V2.md`). `fedora-release*` paketlerinin yerini alır;
model Nobara'nın `nobara-release` 44 paketidir.

- `identity/os-release`: `/usr/lib/os-release` (`NAME="Ro-ASD"`, `ID=ro-asd`,
  `ID_LIKE=fedora`, `VERSION_ID=44`, `PRETTY_NAME="Ro-ASD 44 Beta"`).
- `identity/system-release`: `/etc/system-release`, `/etc/redhat-release` ve
  `/etc/fedora-release` bu satırı gösterir.
- `fedora/`: Fedora 44'ün işlevsel release dosyaları (`macros.dist`, systemd
  preset, dnf5 varsayılanları, CPE, swidtag, `/etc/issue`), değiştirilmeden.
  `fedora/SOURCE` kaynak paketi ve SHA-256 özetlerini tutar;
  `scripts/check-version.py` dosyaların değişmediğini denetler.
- `kernel-install/95-ro-asd-title.install`: Fedora'nın `20-grub.install` ve
  `51-dracut-rescue.install` kancalarından sonra BLS girdisi başlığını
  `Start Ro-ASD (x.y.z)`, kurtarma girdisini `Ro-ASD (kurtarma)` yapar.
- `release.json` ve `release`: `VERSION.yaml`'dan üretilen makinece okunabilir
  sürüm bilgisi (`/usr/lib/ro-asd/`, `/etc/ro-asd-release`).
