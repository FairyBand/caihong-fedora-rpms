# Droidloom on Fedora 45 AArch64 (experimental)

Upstream Droidloom 0.1.0-69 (main at dcbf7c01a093a808e8b70f679a4f067b6e33b41c, 2026-12-21) publishes native AArch64 pacman packages but its Fedora converter hard-codes x86_64. The three SPECS convert the official, immutable aarch64 assets rather than building AOSP again. The source archives are also included in the source RPMs; they document corresponding pinned upstream inputs and licenses. Missing Google apps are intentional; no proprietary app bundle is added.

## Build and install

Use a Fedora 45 aarch64 builder. For each of `droidloom-base`, `droidloom-image`, `droidloom-runtime`, download its Source0 and Source1 (e.g. spectool -g -R), then run the normal rpmbuild/Copr package workflow. Source0 and Source1 SHA-256 hashes are pinned in each spec; base partitions have an additional upstream SHA-256 check.

The package dependency chain is exact:
- droidloom-runtime 0.1.0-69 → droidloom-image 0.1.0-69
- droidloom-image 0.1.0-69 → droidloom-base 0.1.0-49
- Each Fedora package uses the same `.caihong.fc45` suffix.

The source/base image is ~903 MB compressed. Keep the optional Droidloom packages outside the default rootfs payload unless opting in; review Copr source size and storage limits before submitting. If all packages exist in a separate Fedora 45 testing repo, `sudo dnf install droidloom-runtime` resolves the image and base dependencies. Alternatively use supplied matching local RPMs in one DNF transaction.

The packages preserve upstream paths, notably /usr/lib/droidloom (not /usr/lib64), and the upstream Fedora SELinux CIL and before/after package hooks. No rootfs flash, automatic daemon startup, or SELinux mode change is performed by the build. User Android data is retained on package removal per upstream helper. RPM scriptlets have not been tested against real systemd or SELinux on caihong; if the CIL install warns, resolve policy issues before enabling enforcing mode.

Run the following in a normal KDE Wayland user session, not as root, after the Linux device is confirmed:
```sh
droidloom-doctor --format json --pretty
droidloomctl start
droidloomctl status
droidloomctl launch com.android.settings
droidloomctl stop
```
Do not proceed to live storage or network tests until the doctor confirms host prerequisites. Check Binder IPC/BinderFS, memory and pids cgroup v2 controllers, user/PID/mount/IPC/UTS/network/cgroup namespaces, seccomp, veth/nftables, renderD node, DMA-BUF and sync_file (DMA-BUF heaps recommended). The upstream caihong defconfig pinned at 176d74a46d explicitly enables Android Binder IPC and BinderFS, veth (module), nftables, user namespaces and DMA-BUF heaps; the generated config and live device must still be checked.

Test on real hardware: native Adreno Vulkan acceleration, Android boot, resize/touch/pen, Chinese input and auto OSK, audio, network, sleep/wake, stop/upgrade/remove lifecycle, SELinux AVCs, battery idle. Do not infer any of these from RPM creation or command help.

## Cloud verified

- Retrieved the official runtime/image/base AArch64 package archives and two corresponding source archives, matching GitHub release asset SHA-256 metadata.
- All three RPMs built with private RPM 4.20.1 in a disposable Debian x86_64 cloud workspace using --target aarch64, --nodeps and dist=.fc45. No Fedora chroot dependency resolution or installation was simulated.
- RPM check phase confirmed arm64 host binaries, Android arm64 framework and current symlink, and three Android base partition SHA-256 hashes.
- Compared source tar file contents, permissions and symlinks against RPM metadata: 424 runtime, 252 image, 16 base entries identical (except pacman metadata/hooks removed; one upstream Fedora CIL added to runtime).
- Extracted the built runtime RPM and executed droidloomctl --help, --version, droidloom-doctor --help and package-helper --help via private qemu-aarch64 with Debian ARM64 glibc 2.41. Every command returned successfully.
- Every runtime host ELF is AArch64; max required glibc symbol is GLIBC_2.39. libwayland-server is explicitly required in addition to upstream's Fedora dependency set.

This is **packaging and command-entry smoke verification**, not native Fedora 45 dependency verification, Android startup, or a test on the tablet. The GPL and third-party license files remain included, and source snapshots refer to upstream source inputs.
