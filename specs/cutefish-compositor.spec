%global commit 13e23ea86126afd20c6bfd948ab5a725ea3e76a1
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202

Name:           cutefish-compositor
Version:        1.0
Release:        0.3.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Cutefish Wayland compositor, menu bar, dock, launcher and lock screen
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/cutefish-compositor
Source0:        %{url}/archive/%{commit}/cutefish-compositor-%{commit}.tar.gz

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
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(libseat)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-composite)
BuildRequires:  pkgconfig(xcb-xfixes)
BuildRequires:  pkgconfig(xcb-shape)
BuildRequires:  pkgconfig(xcb-sync)
BuildRequires:  pam-devel
BuildRequires:  cutefish-toolkit-devel
BuildRequires:  cutefish-framework-devel
Requires:       cutefish-toolkit
Requires:       cutefish-framework
Requires:       cutefish-core
Requires:       cutefish-filemanager
Requires:       xorg-x11-server-Xwayland
Requires:       pam

%description
Cutefish Wayland compositor, menu bar, dock, launcher and lock screen.
Built from the cutefishos/cutefish-compositor repository (snapshot of commit %{shortcommit}).

%prep
%autosetup -n cutefish-compositor-%{commit}
# Fedora puts PAM modules in /usr/lib64/security
sed -i 's|"/usr/lib/security/pam_fprintd.so",|"/usr/lib/security/pam_fprintd.so", "/usr/lib64/security/pam_fprintd.so",|' src/auth/pam_backend.cpp
# Fedora PAM stacks (system-auth), not Debian's common-*; the build chroot may not have system-auth for the auto-detection
cp data/cutefish-auth-fedora data/cutefish-auth
cp data/cutefish-auth-fingerprint-fedora data/cutefish-auth-fingerprint
# Apple Silicon: advertise the GPU render node (not the display controller) as the dmabuf main device,
# otherwise clients fall back to software rendering (replaces an LD_PRELOAD fstat shim)
cat > asahi-main-device.patch <<'PATCHEOF'
--- orig/src/render/egl_dmabuf_importer.cpp	2026-12-04 01:09:27.769067242 -0600
+++ cutefish-compositor-main/src/render/egl_dmabuf_importer.cpp	2026-12-04 01:09:27.820556773 -0600
@@ -10,6 +10,9 @@
 #include <drm_fourcc.h>
 #include <gbm.h>
 #include <sys/stat.h>
+#include <xf86drm.h>
+
+#include <cstdlib>
 
 #include "core/logging.h"
 #include "base/geometry.h"
@@ -18,6 +21,55 @@
 
 namespace {
 
+// The device clients should render on. On Apple Silicon the display controller
+// (the node GBM was created on) has no render node; the GPU is a separate
+// device. Advertising the display controller makes Mesa in clients fail to find
+// a render node and fall back to llvmpipe, so prefer a real render node.
+dev_t renderMainDevice(EGLDisplay display, int gbmFd)
+{
+    struct stat nodeStat = {};
+
+    // 1. The GBM device has its own render node (the usual single-GPU case).
+    if (gbmFd >= 0) {
+        if (char *node = drmGetRenderDeviceNameFromFd(gbmFd)) {
+            const bool ok = stat(node, &nodeStat) == 0;
+            free(node);
+            if (ok)
+                return nodeStat.st_rdev;
+        }
+    }
+
+    // 2. Ask EGL which render node actually backs this display (kmsro).
+    auto queryDisplayAttrib = reinterpret_cast<PFNEGLQUERYDISPLAYATTRIBEXTPROC>(
+            eglGetProcAddress("eglQueryDisplayAttribEXT"));
+    auto queryDeviceString = reinterpret_cast<PFNEGLQUERYDEVICESTRINGEXTPROC>(
+            eglGetProcAddress("eglQueryDeviceStringEXT"));
+    EGLAttrib eglDevice = 0;
+    if (queryDisplayAttrib && queryDeviceString
+        && queryDisplayAttrib(display, EGL_DEVICE_EXT, &eglDevice) && eglDevice) {
+        const char *node = queryDeviceString(reinterpret_cast<EGLDeviceEXT>(eglDevice),
+                                             EGL_DRM_RENDER_NODE_FILE_EXT);
+        if (node && stat(node, &nodeStat) == 0)
+            return nodeStat.st_rdev;
+    }
+
+    // 3. Last resort: the only GPU with a render node on the system.
+    drmDevicePtr devices[16] = {};
+    const int count = drmGetDevices2(0, devices, 16);
+    dev_t found = 0;
+    int renderNodes = 0;
+    for (int i = 0; i < count; ++i) {
+        if ((devices[i]->available_nodes & (1 << DRM_NODE_RENDER))
+            && stat(devices[i]->nodes[DRM_NODE_RENDER], &nodeStat) == 0) {
+            found = nodeStat.st_rdev;
+            ++renderNodes;
+        }
+    }
+    if (count > 0)
+        drmFreeDevices(devices, count);
+    return renderNodes == 1 ? found : 0;
+}
+
 bool drmFormatHasAlpha(uint32_t format)
 {
     switch (format) {
@@ -91,7 +143,8 @@
     // Without it the protocol falls back to the pre-feedback version.
     struct stat deviceStat = {};
     const int gbmFd = device ? gbm_device_get_fd(device) : -1;
-    if (gbmFd >= 0 && fstat(gbmFd, &deviceStat) == 0)
+    m_dmaBufMainDevice = renderMainDevice(m_context->display(), gbmFd);
+    if (!m_dmaBufMainDevice && gbmFd >= 0 && fstat(gbmFd, &deviceStat) == 0)
         m_dmaBufMainDevice = deviceStat.st_rdev;
 
     auto queryFormats = reinterpret_cast<PFNEGLQUERYDMABUFFORMATSEXTPROC>(
PATCHEOF
patch -p1 --fuzz=0 < asahi-main-device.patch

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
