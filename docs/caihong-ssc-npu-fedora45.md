# Caihong SSC/NPU: source port and payload verification

Pinned upstream: Osilvfe/caihong-linux-rootfs 1444453c714bf24458dce6e6515fab5ecf3c88e1.

## SSC

The existing caihong-ssc RPM name remains. The new build uses libssc 0.4.4 commit 0cf77b93b55752da34dca2dcecc06fca8665184b and iio-sensor-proxy 3.9, instead of distributing the old ALARM-built binaries. The Debian original source archive for libssc has exactly the requested Git commit in its PAX comment and the patched C source has the expected Git object SHA; both source archives have pinned SHA-256s.

Uses upstream three patches: per-operation report handler for concurrent enables, discover before D-Bus registration, stabilize SSC light. The package builds a private Fedora native libssc and SensorProxy executable and retains the known FastRPC listener (hexagonrpcd and libhexagonrpc) and device seed verified against upstream SHA256SUMS. The package does not overwrite system SensorProxy or its D-Bus policy; only its service override starts the private version. Fedora paths are /usr/libexec/caihong-ssc and /usr/lib64/caihong-ssc, not /usr/local. Calibration seed files are marked %config(noreplace) so altered registry files are not replaced by a package update. Rootfs builder should enable caihong-ssc.service; /usr/lib/systemd/system/iio-sensor-proxy.service.d/caihong-ssc.conf handles the SensorProxy dependency.

Cloud checks: exact libssc checkout patch applied, both iio-sensor-proxy patches applied; 813 shipped SSC files matched SHA-256; built libssc with GCC 14.2, GLib 2.84.4, QMI 1.36 and protobuf-c 1.5.1 in a private Debian x86_64 build dependency tree. Upstream concurrent-open measurement-first test (256 rounds, 2 concurrent operations each), configuration-first (256 rounds, 2 operations each) and zero-lux regression all passed. Built iio-sensor-proxy with SSC enabled against newly built libssc via Meson uninstalled pkg-config; orientation and mount matrix tests both passed (2/2). Meson staged executable links libssc.so.2 and has no RPATH/RUNPATH. This validates relevant portable source entry points/tests, not a native Fedora aarch64 build or live hardware.

## NPU

caihong-npu is a new independent RPM. Compile the in-tree caihong-npu-info entry from source. Retain exactly the upstream verified FastRPC/QAIRT/CDSP payload: FastRPC a56e9d4de3614a8d8f4b0e15ff561350c4b686e3, geniex-qairt-plugin e6d55652c174f5669608abaf04d529faa631f834, QAIRT v2.45.0.260326. The ARM64 native runtime remains under /usr/lib64/caihong-npu, with standard libcdsprpc and QNN library symlinks; Hexagon DSP files live under /usr/share/caihong-npu/dsp/v75 and /usr/lib/dsp symlinks used by FastRPC. The self-test executables move from /usr/local/libexec to /usr/libexec and the source utility references are adjusted to match. The udev rule grants the existing render group/session access only to fastrpc-cdsp. Host RPM auto-dependency generation is disabled for this mixed-architecture package, with explicit Fedora dependencies from the host ELF NEEDED entries checked.

Use upstream SOURCE.md and included BSD and Qualcomm third-party EULA notices. QAIRT libraries are proprietary and stock DSP files are device firmware; do not label them GPL or assume additional redistribution permission. The spec references upstream already-shipped assets; no new binary or SDK downloads are committed. Public Copr redistribution remains subject to the vendor EULA.

Cloud checks: ran upstream install-caihong-npu.sh with lib64 destination; the whole bundle's SHA256SUMS and each ARM64 and Hexagon ELF type check passed, DSP symlinks resolved; compiled caihong-npu-info on x86_64 with -Wall -Wextra -Werror and its --help succeeded. No actual DSP/NPU operation was attempted. Native ARM64 source compilation, package installation, CDSP service and QNN HTP graph/Conv2d tests remain real-device acceptance.

Rootfs integration: install new caihong-npu alongside caihong-ssc, avoid an overlapping caihong-npu-info or vendor payload from caihong-device-support/rootfs overlay. Verify /usr/sbin/caihong-npu-info and /usr/libexec/caihong-npu-htp-*; /usr/lib64/caihong-npu/qnn/libQnnHtp.so and /usr/lib/dsp symlinks; /usr/share/caihong/ssc-build-info.

On actual tablet after driver readiness: monitor-sensor (rotate, vary room light including zero, compass if supported); monitor repeated claim/release and suspend/resume. Run caihong-npu-info, then --self-test, --htp-self-test and --htp-conv-self-test. Do not infer hardware success from cloud tests.
