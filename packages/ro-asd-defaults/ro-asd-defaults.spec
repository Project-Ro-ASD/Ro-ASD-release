Name:           ro-asd-defaults
Version:        0.2.0
Release:        1%{?dist}
Summary:        Ro-ASD distribution defaults policy contract

License:        GPL-3.0-only
URL:            https://github.com/Project-Ro-ASD/Ro-ASD-release
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

%description
Machine-readable ownership and safety policy for Ro-ASD distribution defaults,
and the non-visual desktop defaults it owns. Defaults are system-wide KConfig
files under /etc/xdg; a user's own ~/.config value always takes precedence.

Owned defaults:
- ksmserverrc: no logout/shutdown confirmation screen (confirmLogout=false).

%prep
%autosetup

%build

%install
install -Dpm 0644 defaults-policy-v1.json \
  %{buildroot}%{_datadir}/ro-asd/defaults/defaults-policy-v1.json
install -Dpm 0644 xdg/ksmserverrc %{buildroot}%{_sysconfdir}/xdg/ksmserverrc

%files
%license LICENSE
%doc README.md DEFAULTS-OWNERSHIP-V1.md
%dir %{_datadir}/ro-asd
%dir %{_datadir}/ro-asd/defaults
%{_datadir}/ro-asd/defaults/defaults-policy-v1.json
%config(noreplace) %{_sysconfdir}/xdg/ksmserverrc

%changelog
* Sat Dec 12 2026 Project Ro-ASD <contact@roasd.org> - 0.2.0-1
- Own /etc/xdg/ksmserverrc: skip the logout/shutdown confirmation screen

* Wed Sep 23 2026 Project Ro-ASD <contact@roasd.org> - 0.1.0-1
- Establish the Ro-ASD defaults ownership and safety contract
