%global fedora_version 44

Name:           ro-asd-release
Version:        0.2.0
Release:        1%{?dist}
Summary:        Ro-ASD release files and system identity

# Ro-ASD dosyaları GPL-3.0-only; fedora/ altındaki Fedora dosyaları MIT.
License:        GPL-3.0-only AND MIT
URL:            https://github.com/Project-Ro-ASD/Ro-ASD-release
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

# Fedora'nın release paketlerinin yerini alır (model: nobara-release 44).
Obsoletes:      fedora-release
Obsoletes:      fedora-release-common
Obsoletes:      fedora-release-variant
Obsoletes:      fedora-release-identity
Obsoletes:      fedora-release-identity-basic
Obsoletes:      fedora-release-identity-kde
Obsoletes:      fedora-release-identity-kde-desktop
Obsoletes:      fedora-release-kde
Obsoletes:      fedora-release-kde-desktop
Conflicts:      generic-release

# Sürüm 44 (release'siz) verilir: Fedora paketlerinin "fedora-release-common
# >= 38-0.23" gibi sürümlü istekleri bununla karşılanır.
# fedora-release-identity ve fedora-release-variant sağlanmaz: Fedora'nın
# kimlik paketleri bu adlarla Conflicts tanımlar ve onları yalnız
# fedora-release-common ister (nobara-release de sağlamaz).
Provides:       fedora-release = %{fedora_version}
Provides:       fedora-release-common = %{fedora_version}
Provides:       system-release
Provides:       system-release(%{fedora_version})
# Paket sürümü 0.2.0 olduğu için dnf5 $releasever değerini buradan alır.
Provides:       system-release(releasever) = %{fedora_version}
Provides:       base-module(platform:f%{fedora_version})

Requires:       fedora-repos(%{fedora_version})
Recommends:     ro-asd-branding >= 0.2.0

%description
Ro-ASD system identity on the Fedora %{fedora_version} base: os-release
(NAME=Ro-ASD, ID=ro-asd, ID_LIKE=fedora), system-release, /etc/issue, a
kernel-install hook that titles GRUB entries "Start Ro-ASD (x.y.z)", and
machine-readable Ro-ASD release metadata.

Fedora's functional release files (macros.dist with %%{fedora} %{fedora_version}
and %%{dist} .fc%{fedora_version}, systemd presets, dnf5 defaults, CPE, swidtags)
are shipped unchanged from fedora-release %{fedora_version}.

%prep
%autosetup

%build

%install
# Ro-ASD makinece okunabilir sürüm bilgisi
install -Dpm 0644 release.json %{buildroot}%{_prefix}/lib/ro-asd/release.json
install -Dpm 0644 release %{buildroot}%{_prefix}/lib/ro-asd/release
mkdir -p %{buildroot}%{_sysconfdir}
ln -s ../usr/lib/ro-asd/release %{buildroot}%{_sysconfdir}/ro-asd-release

# Sistem kimliği
install -Dpm 0644 identity/os-release %{buildroot}%{_prefix}/lib/os-release
ln -s ../usr/lib/os-release %{buildroot}%{_sysconfdir}/os-release
install -Dpm 0644 identity/system-release %{buildroot}%{_prefix}/lib/system-release
ln -s ../usr/lib/system-release %{buildroot}%{_sysconfdir}/system-release
ln -s system-release %{buildroot}%{_sysconfdir}/redhat-release
ln -s system-release %{buildroot}%{_sysconfdir}/fedora-release

# Fedora'nın işlevsel dosyaları (fedora/SOURCE)
for f in \
    usr/lib/system-release-cpe \
    usr/lib/issue \
    usr/lib/issue.net \
    usr/lib/rpm/macros.d/macros.dist \
    usr/lib/swidtag/fedoraproject.org/org.fedoraproject.Fedora-%{fedora_version}.swidtag \
    usr/lib/swidtag/fedoraproject.org/org.fedoraproject.Fedora-edition.swidtag \
    usr/lib/systemd/system-preset/80-kde-desktop.preset \
    usr/lib/systemd/system-preset/81-desktop.preset \
    usr/lib/systemd/system-preset/85-display-manager.preset \
    usr/lib/systemd/system-preset/90-default.preset \
    usr/lib/systemd/system-preset/99-default-disable.preset \
    usr/lib/systemd/user-preset/90-default-user.preset \
    usr/lib/systemd/user-preset/99-default-disable.preset \
    usr/share/dnf5/libdnf.conf.d/20-fedora-defaults.conf \
    etc/dnf/protected.d/plasma-desktop.conf; do
  install -Dpm 0644 "fedora/$f" "%{buildroot}/$f"
done
ln -s ../usr/lib/system-release-cpe %{buildroot}%{_sysconfdir}/system-release-cpe
ln -s ../usr/lib/issue %{buildroot}%{_sysconfdir}/issue
ln -s ../usr/lib/issue.net %{buildroot}%{_sysconfdir}/issue.net
mkdir -p %{buildroot}%{_sysconfdir}/issue.d
mkdir -p %{buildroot}%{_sysconfdir}/swid/swidtags.d
ln -s ../../../usr/lib/swidtag/fedoraproject.org \
  %{buildroot}%{_sysconfdir}/swid/swidtags.d/fedoraproject.org
install -pm 0644 fedora/LICENSE LICENSE.fedora
install -pm 0644 fedora/Fedora-Legal-README.txt Fedora-Legal-README.txt

# GRUB/BLS başlıkları
install -Dpm 0755 kernel-install/95-ro-asd-title.install \
  %{buildroot}%{_prefix}/lib/kernel/install.d/95-ro-asd-title.install

%posttrans
# Bu makinede zaten var olan çekirdek ve kurtarma girdilerinin başlıkları.
if [ -d /boot/loader/entries ]; then
  %{_prefix}/lib/kernel/install.d/95-ro-asd-title.install --all >/dev/null 2>&1 || :
fi

%files
%license LICENSE LICENSE.fedora Fedora-Legal-README.txt
%doc README.md
%dir %{_prefix}/lib/ro-asd
%{_prefix}/lib/ro-asd/release.json
%{_prefix}/lib/ro-asd/release
%{_sysconfdir}/ro-asd-release
%{_prefix}/lib/os-release
%{_sysconfdir}/os-release
%{_prefix}/lib/system-release
%{_sysconfdir}/system-release
%{_sysconfdir}/redhat-release
%{_sysconfdir}/fedora-release
%{_prefix}/lib/system-release-cpe
%{_sysconfdir}/system-release-cpe
%attr(0644,root,root) %{_prefix}/lib/issue
%config(noreplace) %{_sysconfdir}/issue
%attr(0644,root,root) %{_prefix}/lib/issue.net
%config(noreplace) %{_sysconfdir}/issue.net
%dir %{_sysconfdir}/issue.d
%{_prefix}/lib/rpm/macros.d/macros.dist
%dir %{_prefix}/lib/swidtag
%dir %{_prefix}/lib/swidtag/fedoraproject.org
%{_prefix}/lib/swidtag/fedoraproject.org/org.fedoraproject.Fedora-%{fedora_version}.swidtag
%{_prefix}/lib/swidtag/fedoraproject.org/org.fedoraproject.Fedora-edition.swidtag
%dir %{_sysconfdir}/swid
%dir %{_sysconfdir}/swid/swidtags.d
%{_sysconfdir}/swid/swidtags.d/fedoraproject.org
%dir %{_prefix}/lib/systemd/system-preset
%{_prefix}/lib/systemd/system-preset/80-kde-desktop.preset
%{_prefix}/lib/systemd/system-preset/81-desktop.preset
%{_prefix}/lib/systemd/system-preset/85-display-manager.preset
%{_prefix}/lib/systemd/system-preset/90-default.preset
%{_prefix}/lib/systemd/system-preset/99-default-disable.preset
%dir %{_prefix}/lib/systemd/user-preset
%{_prefix}/lib/systemd/user-preset/90-default-user.preset
%{_prefix}/lib/systemd/user-preset/99-default-disable.preset
%{_datadir}/dnf5/libdnf.conf.d/20-fedora-defaults.conf
%{_sysconfdir}/dnf/protected.d/plasma-desktop.conf
%{_prefix}/lib/kernel/install.d/95-ro-asd-title.install

%changelog
* Wed Dec 16 2026 Project Ro-ASD <contact@roasd.org> - 0.2.0-1
- Take over the system identity from fedora-release (Branding Contract v2):
  os-release NAME=Ro-ASD, ID=ro-asd, ID_LIKE=fedora, VERSION_ID=44,
  PRETTY_NAME="Ro-ASD 44 Beta", LOGO=ro-asd-logo
- Obsolete fedora-release*, provide fedora-release(-common), system-release,
  system-release(44), system-release(releasever) = 44, base-module(platform:f44)
- Ship Fedora 44's macros.dist, presets, dnf5 defaults, CPE and swidtags unchanged
- Title GRUB entries "Start Ro-ASD (x.y.z)" and the rescue entry "Ro-ASD (kurtarma)"

* Tue Sep 22 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.2-1
- Restore host ownership of release artifacts after container builds

* Tue Sep 22 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.1-1
- Fix trusted release detection for the next canary

* Sat Jul 25 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.0-1
- Add initial safe Ro-ASD release metadata package
