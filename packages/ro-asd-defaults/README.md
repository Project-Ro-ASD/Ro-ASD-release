# ro-asd-defaults

Masaüstü ve sistem varsayılanlarını paketlenmiş, yükseltilebilir politika olarak
taşır. Her varsayılanın tek sahibi vardır (bkz. `docs/DEFAULTS-OWNERSHIP-V1.md`);
sahibi bu paket olmayan bir göreve dosya veya scriptlet eklenmez.

Varsayılanlar `/etc/xdg` altında sistem geneli KConfig dosyalarıdır,
`%config(noreplace)` olarak paketlenir; kullanıcının `~/.config` değeri her zaman önceliklidir.

| Dosya | Anahtar | Değer | Karar |
| --- | --- | --- | --- |
| `/etc/xdg/ksmserverrc` | `[General] confirmLogout` | `false` | 2026-12-12: Kapat / Yeniden başlat onay ekranı gösterilmez |

Yeni varsayılan eklerken: `xdg/` altına dosya, `PAYLOADS.json` (`class: xdg-default`),
`defaults-policy-v1.json` `owned_defaults` ve spec `%config(noreplace)`.
`scripts/check-defaults-policy.py` eksikleri reddeder.
