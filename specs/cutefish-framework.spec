%global commit c738f9b2bc5d6e58b0ff0d79b7269daa32602aeb
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202
%global debug_package %{nil}
%global _lto_cflags %{nil}

Name:           cutefish-framework
Version:        1.0
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Cutefish framework: system service clients, file operations, PDF
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/cutefish-framework
Source0:        %{url}/archive/%{commit}/cutefish-framework-%{commit}.tar.gz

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
BuildRequires:  pkgconfig(libpipewire-0.3) >= 0.3.65
BuildRequires:  pkgconfig(libspa-0.2)
BuildRequires:  pkgconfig(harfbuzz-subset)
BuildRequires:  pkgconfig(lcms2)
BuildRequires:  pkgconfig(libopenjp2)
BuildRequires:  pkgconfig(libhwy)
BuildRequires:  pkgconfig(absl_flat_hash_set)
BuildRequires:  pkgconfig(absl_inlined_vector)
BuildRequires:  pkgconfig(absl_cleanup)
BuildRequires:  cutefish-toolkit-devel
BuildRequires:  /usr/bin/pipewire
BuildRequires:  /usr/bin/pw-cli
BuildRequires:  /usr/bin/wireplumber
Requires:       cutefish-toolkit

%description
Cutefish framework: system service clients, file operations, PDF.
Built from the cutefishos/cutefish-framework repository (snapshot of commit %{shortcommit}).

%package devel
Summary:        Development files for cutefish-framework
Requires:       cutefish-framework%{?_isa} = %{version}-%{release}
Requires:       pkgconfig(libpipewire-0.3)
Requires:       pkgconfig(libspa-0.2)

%description devel
Headers and CMake packages needed to build Cutefish components against cutefish-framework.

%prep
%autosetup -n cutefish-framework-%{commit}
for i in 1 2 3 4 5; do scripts/fetch-pdfium.sh && break; [ $i = 5 ] && exit 1; echo "fetch failed, retry $i"; sleep 30; done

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
