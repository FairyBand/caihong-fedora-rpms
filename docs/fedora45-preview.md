# Fedora 45 KDE aarch64 preview

This is an isolated development branch, not a production Copr build. The paired rootfs branch is `FairyBand/caihong-linux-rootfs:fedora45-kde`. No old production Copr webhook or periodic FFmpeg update runs on this branch.

`build-fedora45-preview.sh ROOTFS_CHECKOUT OUTPUT` builds native ARM64 RPMs in Fedora 45, using a local git archive of the exact rootfs checkout and the matching kernel payload. It stages rather than flashes the device. Optional `BUILD_DROIDLOOM=1` builds the three independent Droidloom packages. Use local RPMs for the preview image; do not point production update metadata at this experimental branch.

Video now uses the upstream Qualcomm Iris VA-API driver, pinned to `0980a1decf26d34c9aa71cd0a4a0d25703a7a17f`. The FFmpeg private V4L2 M2M patches, custom OBS encoder plugin, and forced repo exclusion are removed from this preview branch. Use stock Fedora `ffmpeg-free` plus RPM Fusion Free `libavcodec-freeworld` for H.264/HEVC, upstream GStreamer VA, and OBS's stock VA-API encoder. Keep the kernel Iris/V4L2 path intact: the VA-API backend uses it. Upstream VA-API encoding supports 8-bit H.264/HEVC and the hardware/firmware determine supported profiles; do not equate tested decode on Caihong with proven H.264/HEVC encode or MKV recording. Upstream recommends MP4/raw and remux for Matroska. Real hardware tests must confirm VA profiles, decoding, encoding, OBS muxing and sustained performance before release.

It obsoletes the old libcamera-ipa-debuginfo package that blocked the Fedora 44 upgrade, retains the latest hardware ISP branch and selectively imports upstream device support. It does not claim a hardware-validated build. See [Droidloom package validation](droidloom-fedora45-arm64.md).

Cloud x86_64 smoke test built the exact upstream qcom driver with GPU-copy enabled and disabled CDSP/Vulkan VPP, passed the MSM allocation cache and decoder CAPTURE memory budget unit tests (2/2), and installed the qcom driver plus MSM symlink into a private staging directory. That does not validate a Qualcomm hardware device. The ARM64 Fedora 45 CI builds the RPM separately as well as in the full image.
