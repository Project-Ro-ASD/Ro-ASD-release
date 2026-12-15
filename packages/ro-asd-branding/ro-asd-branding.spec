%global icon_sizes 16 22 24 32 36 48 64 96 128 256

Name:           ro-asd-branding
Version:        0.2.0
Release:        1%{?dist}
Summary:        Ro-ASD logos and branding contract

License:        GPL-3.0-only
URL:            https://github.com/Project-Ro-ASD/Ro-ASD-release
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  librsvg2-tools

# Fedora'nın logo paketinin yerini alır (Branding Contract v2).
Provides:       system-logos = %{version}-%{release}
Obsoletes:      fedora-logos
Obsoletes:      breeze-icon-theme-fedora
Conflicts:      fedora-logos
Conflicts:      generic-logos
Conflicts:      breeze-icon-theme-fedora

%description
Ro-ASD distribution logos. Provides system-logos and installs the Ro-ASD mark
at the paths Fedora's logo packages use (hicolor fedora-logo-icon and
start-here, system-logo-white.png, the Plymouth spinner watermark), plus the
hicolor ro-asd-logo icon named by the LOGO= identity key. The SVG sources come from
Ro-Theme assets/brand (see logos/SOURCE).

%prep
%autosetup

%build
mkdir -p png
for size in %{icon_sizes}; do
  rsvg-convert -w "$size" -h "$size" -o "png/mark-${size}.png" logos/ro-asd-mark.svg
done
rsvg-convert -w 256 -h 256 -o png/system-logo-white.png logos/ro-asd-logo-dark.svg
rsvg-convert -w 128 -h 128 -o png/watermark.png logos/ro-asd-logo-dark.svg

%install
install -Dpm 0644 branding-contract-v2.json \
  %{buildroot}%{_datadir}/ro-asd/branding/branding-contract-v2.json
for svg in ro-asd-mark ro-asd-mark-white ro-asd-logo-light ro-asd-logo-dark; do
  install -Dpm 0644 "logos/${svg}.svg" \
    "%{buildroot}%{_datadir}/ro-asd/branding/logos/${svg}.svg"
done

hicolor=%{buildroot}%{_datadir}/icons/hicolor
for size in %{icon_sizes}; do
  dir="${hicolor}/${size}x${size}"
  install -Dpm 0644 "png/mark-${size}.png" "${dir}/apps/ro-asd-logo.png"
  install -Dpm 0644 "png/mark-${size}.png" "${dir}/apps/fedora-logo-icon.png"
  install -Dpm 0644 "png/mark-${size}.png" "${dir}/places/start-here.png"
done
for name in ro-asd-logo fedora-logo-icon start-here; do
  install -Dpm 0644 logos/ro-asd-mark.svg "${hicolor}/scalable/apps/${name}.svg"
done
mkdir -p "${hicolor}/scalable/places"
ln -s ../apps/start-here.svg "${hicolor}/scalable/places/start-here.svg"

install -Dpm 0644 png/system-logo-white.png \
  %{buildroot}%{_datadir}/pixmaps/system-logo-white.png
install -Dpm 0644 png/watermark.png \
  %{buildroot}%{_datadir}/plymouth/themes/spinner/watermark.png

%files
%license LICENSE
%doc README.md BRANDING-CONTRACT-V2.md logos/SOURCE
%dir %{_datadir}/ro-asd
%dir %{_datadir}/ro-asd/branding
%{_datadir}/ro-asd/branding/branding-contract-v2.json
%{_datadir}/ro-asd/branding/logos/
%{_datadir}/icons/hicolor/*/apps/ro-asd-logo.*
%{_datadir}/icons/hicolor/*/apps/fedora-logo-icon.*
%{_datadir}/icons/hicolor/*/apps/start-here.svg
%{_datadir}/icons/hicolor/*/places/start-here.*
%{_datadir}/pixmaps/system-logo-white.png
%dir %{_datadir}/plymouth
%dir %{_datadir}/plymouth/themes
%dir %{_datadir}/plymouth/themes/spinner
%{_datadir}/plymouth/themes/spinner/watermark.png

%changelog
* Wed Dec 16 2026 Project Ro-ASD <contact@roasd.org> - 0.2.0-1
- Branding Contract v2: provide system-logos, replace fedora-logos and
  breeze-icon-theme-fedora
- Install the Ro-ASD mark as hicolor ro-asd-logo, fedora-logo-icon and
  start-here (16-256 px and scalable), system-logo-white.png and the
  Plymouth spinner watermark; SVG sources from Ro-Theme 6de785e

* Wed Sep 23 2026 Project Ro-ASD <contact@roasd.org> - 0.1.0-1
- Establish the Ro-ASD branding ownership and safety contract
