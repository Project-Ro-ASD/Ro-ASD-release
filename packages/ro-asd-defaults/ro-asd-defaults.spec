Name:           ro-asd-defaults
Version:        0.5.1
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
- ksmserverrc: logout/shutdown confirmation screen on by default (confirmLogout=true).
- mimeapps.list: images and videos open in Ro-Gallery, audio in Ro-Music;
  appstream://, flatpak+https://, .rpm, .flatpakref and .flatpakrepo open in
  Ro-Store.
- kglobalshortcutsrc: the Print key family runs ro-ScreenShot.

%prep
%autosetup

%build

%install
install -Dpm 0644 defaults-policy-v1.json \
  %{buildroot}%{_datadir}/ro-asd/defaults/defaults-policy-v1.json
install -Dpm 0644 xdg/ksmserverrc %{buildroot}%{_sysconfdir}/xdg/ksmserverrc
install -Dpm 0644 xdg/mimeapps.list %{buildroot}%{_sysconfdir}/xdg/mimeapps.list
install -Dpm 0644 xdg/kglobalshortcutsrc %{buildroot}%{_sysconfdir}/xdg/kglobalshortcutsrc

%files
%license LICENSE
%doc README.md DEFAULTS-OWNERSHIP-V1.md
%dir %{_datadir}/ro-asd
%dir %{_datadir}/ro-asd/defaults
%{_datadir}/ro-asd/defaults/defaults-policy-v1.json
%config(noreplace) %{_sysconfdir}/xdg/ksmserverrc
%config(noreplace) %{_sysconfdir}/xdg/mimeapps.list
%config(noreplace) %{_sysconfdir}/xdg/kglobalshortcutsrc

%changelog
* Sat Dec 19 2026 Project Ro-ASD <contact@roasd.org> - 0.5.1-1
- ksmserverrc: show the logout/shutdown confirmation screen by default again
  (confirmLogout=true); users can turn it off in System Settings > Session

* Fri Dec 18 2026 Project Ro-ASD <contact@roasd.org> - 0.5.0-1
- Move the defaults from /etc/xdg/kde-mimeapps.list to /etc/xdg/mimeapps.list:
  [Added Associations] is only valid in the generic file, GLib ignores it in
  kde-mimeapps.list
- appstream://, flatpak+https://, .rpm, .flatpakref and .flatpakrepo open in
  Ro-Store, which replaces Discover and PackageKit; Ark no longer opens .rpm
  files by default

* Fri Dec 18 2026 Project Ro-ASD <contact@roasd.org> - 0.4.0-1
- kde-mimeapps.list: audio files (MP3, FLAC, WAV, Ogg Vorbis, Opus, M4A, AAC)
  open in Ro-Music, which replaces Elisa

* Wed Dec 16 2026 Project Ro-ASD <contact@roasd.org> - 0.3.0-1
- Own /etc/xdg/kde-mimeapps.list: open images and videos in Ro-Gallery
- Own /etc/xdg/kglobalshortcutsrc: Print, Shift+Print and Alt+Print run
  ro-ScreenShot; clear its global Ctrl+Shift+R (CaptureLastRegion)

* Sat Dec 12 2026 Project Ro-ASD <contact@roasd.org> - 0.2.0-1
- Own /etc/xdg/ksmserverrc: skip the logout/shutdown confirmation screen

* Wed Sep 23 2026 Project Ro-ASD <contact@roasd.org> - 0.1.0-1
- Establish the Ro-ASD defaults ownership and safety contract
