%global debug_package %{nil}
%global zigver 0.17.1
%global gvt 1.0.1
%global zigdir zig-%{_arch}-linux-%{zigver}
%global gbase https://release.files.ghostty.org/libghostty-vt/%{gvt}

Name:           cutefish-ghostty-vt-devel
Version:        1.0.1
Release:        2%{?dist}
Summary:        Static libghostty-vt for building the Cutefish terminal
License:        MIT
URL:            https://github.com/ghostty-org/ghostty
# Both architectures' Zig are listed so the source RPM is the same whichever
# machine builds it; %prep picks the one for the build architecture.
Source0:        https://ziglang.org/download/%{zigver}/zig-x86_64-linux-%{zigver}.tar.xz
Source1:        https://ziglang.org/download/%{zigver}/zig-x86_64-linux-%{zigver}.tar.xz.minisig
Source2:        https://ziglang.org/download/%{zigver}/zig-aarch64-linux-%{zigver}.tar.xz
Source3:        https://ziglang.org/download/%{zigver}/zig-aarch64-linux-%{zigver}.tar.xz.minisig
Source4:        %{gbase}/libghostty-vt-%{gvt}.tar.gz
Source5:        %{gbase}/libghostty-vt-%{gvt}.tar.gz.minisig
Source6:        %{gbase}/libghostty-vt-%{gvt}-deps.tar.gz
Source7:        %{gbase}/libghostty-vt-%{gvt}-deps.tar.gz.minisig
ExclusiveArch:  x86_64 aarch64
BuildRequires:  minisign
BuildRequires:  tar
BuildRequires:  xz
BuildRequires:  gzip
Provides:       cutefish-ghostty-vt-static = %{version}-%{release}

%description
libghostty-vt %{gvt}, built with Zig %{zigver} as a static library and installed
under /usr/lib/cutefish-ghostty-vt, with a pkg-config module named
cutefish-ghostty-vt. Only needed to build cutefish-terminal.

%prep
%setup -c -T
%ifarch aarch64
zigsrc=%{SOURCE2}
zigsig=%{SOURCE3}
%else
zigsrc=%{SOURCE0}
zigsig=%{SOURCE1}
%endif
minisign -Vm "$zigsrc" -x "$zigsig" -P RWSGOq2NVecA2UPNdBUZykf1CCb147pkmdtYxgb3Ti+JO/wCYvhbAb/U
minisign -Vm %{SOURCE4} -x %{SOURCE5} -P RWQlAjJC23149WL2sEpT/l0QKy7hMIFhYdQOFy0Z7z7PbneUgvlsnYcV
minisign -Vm %{SOURCE6} -x %{SOURCE7} -P RWQlAjJC23149WL2sEpT/l0QKy7hMIFhYdQOFy0Z7z7PbneUgvlsnYcV
tar -xJf "$zigsrc"
tar -xzf %{SOURCE4}
tar -xzf %{SOURCE6}

%build
export ZIG_GLOBAL_CACHE_DIR=$PWD/zig-cache
export ZIG_LOCAL_CACHE_DIR=$PWD/zig-local-cache
cd libghostty-vt-%{gvt}
DESTDIR=%{_builddir}/%{name}-%{version}/stage ../%{zigdir}/zig build --prefix /usr \
    --prefix-lib-dir lib/cutefish-ghostty-vt --prefix-include-dir include/cutefish-ghostty-vt \
    --system ../libghostty-vt-%{gvt}-deps -Doptimize=ReleaseFast -Dcpu=baseline

%install
cd stage/usr
install -Dm644 -t %{buildroot}/usr/lib/cutefish-ghostty-vt lib/cutefish-ghostty-vt/libghostty-vt.a
mkdir -p %{buildroot}/usr/include
cp -r include/cutefish-ghostty-vt %{buildroot}/usr/include/
install -d %{buildroot}%{_datadir}/pkgconfig
cat > %{buildroot}%{_datadir}/pkgconfig/cutefish-ghostty-vt.pc << 'EOF'
libdir=/usr/lib/cutefish-ghostty-vt
includedir=/usr/include/cutefish-ghostty-vt

Name: cutefish-ghostty-vt
Description: libghostty-vt, static, for building Cutefish
Version: 1.0.1
Cflags: -I${includedir} -DGHOSTTY_STATIC
Libs: -L${libdir} -lghostty-vt -lm
EOF

%files
/usr/lib/cutefish-ghostty-vt/
/usr/include/cutefish-ghostty-vt/
%{_datadir}/pkgconfig/cutefish-ghostty-vt.pc

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0.1-1
- Initial package
