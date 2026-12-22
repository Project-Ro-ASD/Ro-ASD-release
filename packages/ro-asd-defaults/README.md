# ro-asd-defaults

Masaüstü ve sistem varsayılanlarını paketlenmiş, yükseltilebilir politika olarak
taşır. Her varsayılanın tek sahibi vardır (bkz. `docs/DEFAULTS-OWNERSHIP-V1.md`);
sahibi bu paket olmayan bir göreve dosya veya scriptlet eklenmez.

Varsayılanlar `/etc/xdg` altında sistem geneli KConfig dosyalarıdır,
`%config(noreplace)` olarak paketlenir; kullanıcının `~/.config` değeri her zaman önceliklidir.

| Dosya | Anahtar | Değer | Karar |
| --- | --- | --- | --- |
| `/etc/xdg/ksmserverrc` | `[General] confirmLogout` | `true` | 2026-12-19: Kapat / Yeniden başlat onay ekranı varsayılan açık (12 Aralık'taki `false` geri alındı); Sistem Ayarları > Oturum'dan kapatılabilir |
| `/usr/lib64/firefox/browser/defaults/preferences/00-ro-asd-defaults.js` | ana sayfa, yeni sekme, dil, yer imi dosyası | `about:home`, sabit kutu yok, sistem dili | 2026-12-22: Fedora sayfası ve kutusu kalktı |
| `/usr/share/ro-asd/firefox/bookmarks.html` | yeni profilin yer imleri | tek Ro-ASD bağlantısı | 2026-12-22: Fedora yer imleri kalktı; var olan profiller değişmez |
| `/usr/lib64/firefox/distribution/extensions/locale-*` | dil paketi | sistem dili | 2026-12-22: Firefox yeni profilde İngilizce açılıp dil sormaz |

Yeni varsayılan eklerken: `xdg/` altına dosya, `PAYLOADS.json` (`class: xdg-default`),
`defaults-policy-v1.json` `owned_defaults` ve spec `%config(noreplace)`.
`scripts/check-defaults-policy.py` eksikleri reddeder.
