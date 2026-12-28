%global commit 8c0cd5434f509170e7c503ea5065cba84ed6e63e
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202
%global debug_package %{nil}
%global _lto_cflags %{nil}

Name:           cutefish-toolkit
Version:        1.0
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Native C++/Skia UI toolkit for the Cutefish desktop
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/cutefish-toolkit
Source0:        %{url}/archive/%{commit}/cutefish-toolkit-%{commit}.tar.gz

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

%description
Native C++/Skia UI toolkit for the Cutefish desktop.
Built from the cutefishos/cutefish-toolkit repository (snapshot of commit %{shortcommit}).

%package devel
Summary:        Development files for cutefish-toolkit
Requires:       cutefish-toolkit%{?_isa} = %{version}-%{release}

%description devel
Headers and CMake packages needed to build Cutefish components against cutefish-toolkit.

%prep
%autosetup -n cutefish-toolkit-%{commit}
for i in 1 2 3 4 5; do scripts/fetch-skia.sh && break; [ $i = 5 ] && exit 1; echo "fetch failed, retry $i"; sleep 30; done

%build
%cmake -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
%cmake_build

%install
%cmake_install
find %{buildroot} \( -type f -o -type l \) -printf '/%%P\n' | sort > files.list
grep -E '^/usr/include/|/cmake/|/pkgconfig/' files.list > devel.list || true
grep -vxFf devel.list files.list > main.list || true

%files -f main.list
%license LICENSE

%files devel -f devel.list

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0-0.1.%{snapdate}git%{shortcommit}
- Initial COPR snapshot of %{commit}
