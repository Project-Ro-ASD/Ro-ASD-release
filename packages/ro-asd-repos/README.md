# ro-asd-repos — beklemede

İstemci makinelerde sürüme özel Ro-ASD repo tanımlarını ve yalnızca kamuya açık
GPG anahtarını kuracak ayrı `noarch` paket olacaktır. Kanal adları, repo kimliği,
base URL yapısı, anahtar dosya adları ve snapshot biçimi Ro-Repo V2 yayın
sözleşmesinde kesinleşmeden spec eklenmeyecektir.

## Kanallar (0.1.9)

| Repo | Varsayılan | Kimler için |
|---|---|---|
| `ro-asd-dev` | kapalı | Release Engineering ekibi: yeni release'ler önce buraya gelir |
| `ro-asd-beta` | açık | Gönüllü test kullanıcıları |
| `ro-asd-stable` | kapalı | Herkes, ekibin onayladığı sürümler |

Ekip üyesi dev kanalını şöyle açar:

```bash
sudo dnf config-manager setopt ro-asd-dev.enabled=1
sudo dnf upgrade --refresh
```

Kapatmak için `ro-asd-dev.enabled=0`. Aynı paketin dev ve beta'da farklı sürümü varsa DNF yeni olanı seçer.

0.1.6 ile eski `repo.ro-asd.org` girdileri (`ro-asd-beta-legacy`,
`ro-asd-beta-source`, `ro-asd-stable-source`) kaldırıldı; yalnız yukarıdaki üç
R2 kanalı tanımlıdır. Kaynak (SRPM) deposu R2'de indekslenmez.

0.1.7 ile kanal yolu sabit `fedora/44/` yerine `fedora/$releasever/` oldu. DNF
`$releasever`'ı kurulu Fedora sürümünden alır; Fedora 44'te adresler aynen
`channels/fedora/44/...` olarak çözülür. `dnf system-upgrade --releasever=45`
sırasında Ro-ASD depoları da `channels/fedora/45/...` ağacına geçer. O ağaç R2'de
yayınlanmadıkça `skip_if_unavailable=0` yüzünden yükseltme hatayla durur; bu
bilinçli bir emniyettir.

## Anahtar içe aktarma (0.1.8)

Depolar `repo_gpgcheck=1` ile imzalı meta veri ister. dnf5 bir kullanıcı ya da önbellek için
depoyu ilk kez yüklerken imza anahtarını içe aktarmak için `Is this ok [y/N]` diye sorar.
Arka planda çalışan bir sorgu (Ro-Store'un güncelleme denetimi gibi) bu soruya cevap veremez,
sonsuza dek bekler ve sistem kilidini tutar; `dnf upgrade` ve depo ayarları da takılır.

0.1.8 her bölüme `auto_import_local_keys=1` ekler. dnf5 yalnız yolu `/etc/pki/rpm-gpg` ya da
`/usr/share/pki/rpm-gpg` içinde çözümlenen `file:///` anahtarlarını sormadan alır; bunlar imzalı
`ro-asd-release` paketleriyle gelir. Uzak bir anahtar yine onay ister; imza denetimleri
değişmez. `scripts/check-repos-version.py` ayarı zorunlu tutar.

## Flathub (0.1.9)

Paket, sistem Flatpak kurulumu için tam (filtresiz) Flathub deposunu hazır getirir:
`/usr/share/flatpak/remotes.d/flathub.flatpakrepo`. Flatpak bu dosyayı sistem kurulumu ilk
kullanıldığında kendiliğinden `flathub` adıyla ekler; kullanıcı bir şey yapmaz. `flatpak` zayıf
bağımlılıktır (`Recommends`): kurulumda gelir, ama kullanıcı `dnf remove flatpak` ile kaldırabilir ve
bu Ro-ASD depo tanımlarını kaldırmaz. Flatpak yokken dosya yalnızca durur, hiçbir şey yapmaz. Dosya Flathub'ın yayımladığı `flathub.flatpakrepo`'nun aynısıdır;
`scripts/check-repos-version.py` adresi, filtre olmadığını ve imza anahtarının SHA-256'sını sabitler.

Yazılım kaynaklarının sırası: önce Fedora ve Ro-ASD RPM depoları, sonra Flathub. Flathub,
Ro-Store'daki ayrı Flathub bölümünün kaynağıdır; RPM depolarının yerini almaz.

Fedora'nın `fedora-flathub-remote` paketi Flathub'ı izin listesiyle filtreler ve üçüncü taraf
depolar açılmadıkça eklemez. Ro-ASD onu kullanmaz. Paket sonradan kurulsa bile
`keep_unfiltered=yes` olduğu için var olan `flathub` deposu filtresiz kalır.
