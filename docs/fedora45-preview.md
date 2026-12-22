# Fedora 45 KDE aarch64 preview

This is an isolated development branch, not a production Copr build. The paired rootfs branch is `FairyBand/caihong-linux-rootfs:fedora45-kde`. No old production Copr webhook or periodic FFmpeg update runs on this branch.

`build-fedora45-preview.sh ROOTFS_CHECKOUT OUTPUT` builds native ARM64 RPMs in Fedora 45, using a local git archive of the exact rootfs checkout and the matching kernel payload. It stages rather than flashes the device. Optional `BUILD_DROIDLOOM=1` builds the three independent Droidloom packages. Use local RPMs for the preview image; do not point production update metadata at this experimental branch.

FFmpeg 9.0.3-1.fc45 was recovered from the official Fedora Koji SRPM (SHA256 `3cfc9db4c36f1ae35ba2475d00542eb951dc2310b30ffd4f116dffa9c8538f0d`) because dist-git clone returned HTTP 503. The two Iris encoder patches were rebased onto 9.0.3 (includes/driver-padded source frames/global-header extradata); all Fedora and Caihong patches were applied to the pristine source, and both changed V4L2 objects compiled on the cloud x86_64 host with the V4L2 encoder/decoder configuration enabled. OBS encoder runtime, playback and Fedora 45 dependency solve still require validation. Do not replace upstream 9.x libs with Fedora 44 FFmpeg 8.x.

It obsoletes the old libcamera-ipa-debuginfo package that blocked the Fedora 44 upgrade, retains the latest hardware ISP branch and selectively imports upstream device support. It does not claim a hardware-validated build. See [Droidloom package validation](droidloom-fedora45-arm64.md).
