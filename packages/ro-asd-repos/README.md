# ro-asd-repos — beklemede

İstemci makinelerde sürüme özel Ro-ASD repo tanımlarını ve yalnızca kamuya açık
GPG anahtarını kuracak ayrı `noarch` paket olacaktır. Kanal adları, repo kimliği,
base URL yapısı, anahtar dosya adları ve snapshot biçimi Ro-Repo V2 yayın
sözleşmesinde kesinleşmeden spec eklenmeyecektir.

## Kanallar (0.1.7)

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
