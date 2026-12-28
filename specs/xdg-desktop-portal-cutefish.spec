%global commit ae7c5f93b1acc627926f0a5bf4dcbf4e8badfbc7
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202

Name:           xdg-desktop-portal-cutefish
Version:        1.0
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        xdg-desktop-portal backend for Cutefish
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/xdg-desktop-portal-cutefish
Source0:        %{url}/archive/%{commit}/xdg-desktop-portal-cutefish-%{commit}.tar.gz

BuildRequires:  perl-interpreter
BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  pkgconfig
BuildRequires:  git
BuildRequires:  python3
BuildRequires:  gettext
BuildRequires:  clang
BuildRequires:  curl
BuildRequires:  gtk-update-icon-cache
BuildRequires:  systemd-rpm-macros
BuildRequires:  /usr/bin/dbus-run-session
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-protocols) >= 1.39
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(icu-uc)
BuildRequires:  pkgconfig(icu-i18n)
BuildRequires:  pkgconfig(expat)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(libtiff-4)
BuildRequires:  pkgconfig(libheif)
BuildRequires:  pkgconfig(libjxl)
BuildRequires:  pkgconfig(libjxl_threads)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libspa-0.2)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  cutefish-toolkit-devel
BuildRequires:  cutefish-framework-devel
Requires:       cutefish-toolkit
Requires:       cutefish-framework
Requires:       xdg-desktop-portal

%description
xdg-desktop-portal backend for Cutefish.
Built from the cutefishos/xdg-desktop-portal-cutefish repository (snapshot of commit %{shortcommit}).

%prep
%autosetup -n xdg-desktop-portal-cutefish-%{commit}

%build
%cmake -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
%cmake_build

%install
%cmake_install
find %{buildroot} \( -type f -o -type l \) -printf '/%%P\n' | sort > files.list
cp files.list main.list

%files -f main.list
%license LICENSE

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0-0.1.%{snapdate}git%{shortcommit}
- Initial COPR snapshot of %{commit}
