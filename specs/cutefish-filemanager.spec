%global commit 7714a85e30ce45e061a00693c308513a0e87c674
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202

Name:           cutefish-filemanager
Version:        1.2
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Cutefish file manager (also draws the desktop and its icons)
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/filemanager
Source0:        https://github.com/cutefishos/filemanager/archive/%{commit}/filemanager-%{commit}.tar.gz
Patch0:         https://codeberg.org/msl2021/cutefish-de-copr/raw/branch/main/filemanager-0001.patch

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
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(fuse3)
BuildRequires:  pkgconfig(libmtp)
BuildRequires:  pkgconfig(smbclient)
BuildRequires:  pkgconfig(libssh)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(liblzma)
BuildRequires:  pkgconfig(libcurl) >= 7.85
BuildRequires:  libzip-devel
BuildRequires:  bzip2-devel
BuildRequires:  lzfse-devel
BuildRequires:  cutefish-toolkit-devel
BuildRequires:  cutefish-framework-devel
Requires:       cutefish-toolkit
Requires:       cutefish-framework
Requires:       fuse3
Requires:       udisks2

%description
Cutefish file manager (also draws the desktop and its icons).
Built from the cutefishos/filemanager repository (snapshot of commit %{shortcommit}).

%prep
%autosetup -p1 -n filemanager-%{commit}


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
