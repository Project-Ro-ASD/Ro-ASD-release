# ro-asd-branding

Ro-ASD dağıtım logoları (Branding Contract v2). `system-logos` sağlar;
`fedora-logos` ve `breeze-icon-theme-fedora` paketlerinin yerini alır.

- `logos/`: Ro-Theme `assets/brand/` SVG'lerinin kopyası; `logos/SOURCE`
  commit'i ve SHA-256 özetlerini tutar. Değişiklik önce Ro-Theme'de yapılır.
- Kurulan yollar `PAYLOADS.json` içindedir: hicolor `ro-asd-logo`,
  `fedora-logo-icon` ve `start-here` (16–256 px ve scalable),
  `/usr/share/pixmaps/system-logo-white.png`,
  `/usr/share/plymouth/themes/spinner/watermark.png`.
- PNG'ler derlemede `rsvg-convert` (librsvg2-tools) ile üretilir.
