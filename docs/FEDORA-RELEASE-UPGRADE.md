# Fedora sürüm yükseltmesi (44 → 45)

Durum: 2026-12-14. Bu belge Ro-ASD'nin bir Fedora sürümünden sonrakine nasıl geçeceğini,
bugün neyin bunu engellediğini ve nasıl sınanacağını anlatır.

## Yol

Kullanıcı terminal açmaz. Ro-Store'un Güncellemeler sayfası, Ro-ASD bir sonraki sürümün
kanalını (`https://packages.ro-asd.org/channels/fedora/N+1/<kanal>/<mimari>.txt`)
yayınladığında bir "Sürüm yükseltme" kartı gösterir. Kart şu adımları dnf5daemon üzerinden
yapar; komut satırı karşılıkları parantez içinde:

1. Planı göster (`dnf5 system-upgrade download --releasever=N+1`'in çözümleme kısmı).
   DNF5 oturumu hedef sürümle ve `skip_if_unavailable=0` ile açılır.
2. İndir ve hazırla (aynı komutun indirme kısmı; çevrimdışı işlem kaydı).
3. Ayrı onayla yeniden başlat (`dnf5 offline reboot`).

dnf5daemon 5.4.8 kaynağında doğrulandı: oturumdaki `releasever` çevrimdışı işlem kaydına
`target_releasever` olarak yazılır, `system_upgrade` kurulu sürümle aynı hedefi reddeder.

`ro-asd-repos` 0.1.7'den itibaren depo adresi `fedora/$releasever/` olduğu için yükseltme
sırasında Ro-ASD depoları da yeni sürümün ağacına geçer. Ağaç yoksa depo 404 verir ve
yükseltme hatayla durur; bu bilinçli bir emniyettir.

## Ölçüm (Fedora 44 konteyneri, 2026-12-14)

Fedora 44 + R2 beta kanalındaki bütün Ro paketleri kuruldu, ardından
`dnf5 --releasever=45 --assumeno distro-sync` çalıştırıldı.

- **0.1.5/0.1.6 depo dosyasıyla** (sabit `fedora/44`): çözüm başarısız. Fedora 45
  güncellemeleri Qt 6.12.1'e geçmiş; Ro'nun 44 kanalındaki şu paketler Qt 6.11'in özel
  API'sini istiyor ve kurulamıyor:
  - `dolphin` / `dolphin-libs` 26.08.1-1.roasd3 — `libQt6Gui.so.6(Qt_6.11_PRIVATE_API)`
  - `ro-store` 1.2.2 / 1.2.3 — `libQt6Qml.so.6(Qt_6.11_PRIVATE_API)`
  - `plasma-setup` 6.8.4-1.ro5 (dev) — `libQt6Qml.so.6(Qt_6.11_PRIVATE_API)`

  Sistem değişmeden durur; `--allowerasing` verilirse bu paketler kaldırılabilir.
- **0.1.7 depo dosyasıyla** (`$releasever`): `channels/fedora/45/beta` 404 verir, yükseltme
  çözümleme aşamasında durur.

Sonuç: bugün 44 → 45 yükseltmesi hiçbir yolla sağlıklı çalışmaz ve sağlıklı çalışmadığı da
kullanıcıya bir şey bozulmadan gösterilir.

## Beta için ayrıca önemli: Qt güncellemesi Fedora 44'e gelirse

Aynı bağımlılık Fedora 44 içinde de sorun çıkarır. Fedora 44'e Qt 6.12 geldiğinde
(Fedora bir sürüm içinde Qt'nin küçük sürümlerini günceller; 44, 6.10'dan 6.11'e geçti),
Ro deposu `priority=10` ile önde olduğu için Qt 6.11'e bağlı Ro paketleri güncellemenin
önünü keser. DNF'in bu durumda Qt güncellemesini atlayıp atlamayacağı ya da hata verip
vermeyeceği sınanmadı.

Yapılması gereken: Fedora 44'te Qt güncellemesi `updates-testing`'e girdiğinde `dolphin`,
`plasma-setup` ve `ro-store` aynı Qt ile yeniden derlenip Qt ile aynı anda yayınlanmalı.
Bu üç paketin bağımlılığı `qt_add_qml_module`/özel başlık kullanımından gelir; Fedora kendi
paketlerini Qt ile aynı güncellemede yeniden derler.

## 45 kanalını açmadan önce

- Ro'nun 44 kanalında sunduğu **her** paketin `.fc45` derlemesi 45 kanalında olmalı ve
  sürümü 44'tekinden düşük olmamalı (DNF `distrosync` kipinde düşürür).
- Qt özel API'sine bağlı paketler 45'in güncel Qt'siyle derlenmiş olmalı.
- Dolphin ve plasma-setup 45'in kendi spec tabanına yeniden oturtulmalı.
- Ro-Infrastructure'da 45 ikinci yayın hedefi olarak çalışmalı
  (`docs/BETA-AUTOMATION.md`, "Fedora 45 hattı").
- Ro-Store'da desteklenen sürümler listesine 45 eklenmeli (`SourceManager::detectSystem`).

## Sanal makine testi

1. Güncel Ro-ASD 44 ISO'sunu kur, anlık görüntü al, `dnf5 --refresh upgrade` ile güncelle.
2. Test kovasında (`ro-asd-rpm-test`) bir `channels/fedora/45/beta` ağacı yayınla ve
   VM'yi test kanalına yönlendir.
3. Ro-Store → Güncellemeler → "Sürüm yükseltme" kartını izle: plan, kaldırılacak paketler,
   indirme, yeniden başlatma.
4. Açılışta denetle: giriş ekranı ve Plasma, `rpm -qa | grep fc44` (boş olmalı ya da
   yalnız Fedora'nın taşımadığı paketler), `dnf5 check`, `dnf5 repolist -v`
   (`channels/fedora/45`), Dolphin, Ro teması, Ro-Store'un "Yükseltme tamamlandı" kartı.
5. Olumsuz durumlar: 45 kanalı yokken kart görünmemeli; indirme sırasında ağ kesilmeli;
   `/var` dolu; hazırlanan yükseltmeyi iptal edip sistemin 44'te kaldığını doğrula;
   yeniden başlatmadan önce elektrik kesintisi benzetimi (VM'yi zorla kapat) ve sonrasında
   kartın "Yükseltme uygulanmadı" durumu.
