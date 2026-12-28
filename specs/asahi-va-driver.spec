%global commit      60e1558f1585ebc9519843cb753e957a7cbb1373
%global shortcommit %(echo %{commit} | cut -c1-7)
%global snapdate    20261115

Name:           asahi-va-driver
Version:        2.0
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        VA-API driver for V4L2 stateless video decoders (Apple Silicon)
License:        GPL-3.0-or-later
URL:            https://github.com/AsahiLinux/asahi-va-driver
Source0:        %{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz

# The video decoder this driver talks to only exists on Apple Silicon.
ExclusiveArch:  aarch64

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  kernel-headers
BuildRequires:  pkgconfig(libva) >= 1.10.0
BuildRequires:  pkgconfig(libdrm)

Requires:       libva

%description
A libva (VA-API) backend that drives V4L2 stateless video decoders. This
version targets the Apple Silicon video decoder (/dev/video* node named
"avd"). It installs asahi_drv_video.so into libva's driver directory, which
libva loads by itself on Apple Silicon because the GPU's kernel driver is
also called "asahi".

%prep
%autosetup -n %{name}-%{commit}

%build
%meson -Ddriverdir=%{_libdir}/dri
%meson_build

%install
%meson_install

%files
%license COPYING
%doc README
%{_libdir}/dri/asahi_drv_video.so

%changelog
* Mon Dec 14 2026 Packager <packager@example.com> - 2.0-0.1.20261115git60e1558
- Initial COPR snapshot of AsahiLinux/asahi-va-driver
