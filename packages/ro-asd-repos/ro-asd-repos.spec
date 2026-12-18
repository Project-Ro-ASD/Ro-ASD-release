%global debug_package %{nil}

Name:           ro-asd-repos
Version:        0.1.9
Release:        1%{?dist}
Summary:        Ro-ASD DNF repository definitions and the Flathub remote

License:        GPL-3.0-only
URL:            https://github.com/Project-Ro-ASD/Ro-ASD-release
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       ro-asd-keyring >= 0.1.0
Recommends:     flatpak

%description
DNF repository definitions for Ro-ASD. The channel path follows $releasever,
so a Fedora release upgrade switches to the matching Ro-ASD channel tree. The
active beta repository uses a per-architecture R2 channel and keeps signed RPM and metadata
verification enabled. The dev, beta and stable channels are all served from
R2; the retired repo.ro-asd.org legacy and source repositories are no longer
defined.

The full (unfiltered) Flathub remote is preconfigured for the system Flatpak
installation, so Ro-Store's Flathub section works out of the box. RPM packages
from Fedora and Ro-ASD stay the primary source; Flathub is the second one.

%prep
%autosetup

%build

%install
install -Dpm 0644 ro-asd.repo \
  %{buildroot}%{_sysconfdir}/yum.repos.d/ro-asd.repo
install -Dpm 0644 flathub.flatpakrepo \
  %{buildroot}%{_datadir}/flatpak/remotes.d/flathub.flatpakrepo

%files
%license LICENSE
%doc README.md
%config(noreplace) %{_sysconfdir}/yum.repos.d/ro-asd.repo
%dir %{_datadir}/flatpak
%dir %{_datadir}/flatpak/remotes.d
%{_datadir}/flatpak/remotes.d/flathub.flatpakrepo

%changelog
* Fri Dec 18 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.9-1
- Preconfigure the full Flathub remote for the system Flatpak installation
  (/usr/share/flatpak/remotes.d); flatpak is a weak dependency (Recommends),
  so removing flatpak never removes the Ro-ASD repository definitions
* Wed Dec 16 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.8-1
- Import the packaged Ro-ASD signing keys without an interactive prompt (auto_import_local_keys)
* Mon Dec 14 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.7-1
- Select the R2 channel tree by $releasever instead of a fixed Fedora 44 path
* Thu Dec 10 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.6-1
- Remove the retired repo.ro-asd.org legacy beta and source repositories
* Sat Nov 21 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.5-1
- Add the opt-in dev channel the release team tests before beta
* Fri Nov 20 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.4-1
- Point the opt-in stable repository at the signed R2 stable channel
* Fri Nov 20 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.3-1
- Return to noarch and select the R2 beta channel by $basearch
* Thu Nov 19 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.2-1
- Migrate Fedora 44 x86_64 beta clients to the signed R2 channel
* Fri Oct 09 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.1-1
- Prefer Ro-ASD binary repositories for reviewed Fedora package overrides
* Wed Sep 23 2026 Project Ro-ASD <dev@ro-asd.invalid> - 0.1.0-1
- Add signed Ro-ASD beta and stable DNF repository definitions
