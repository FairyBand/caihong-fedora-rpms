# Caihong Fedora 45 KDE 预览 RPM

仅限 `fedora45-kde` 开发分支。现有 Fedora 44 `master`、生产 Copr 及正式发布均不修改。配合 `FairyBand/caihong-linux-rootfs:fedora45-kde` 使用。

- 保留设备支持、固件、音频、SSC、qbootctl、kernel updater/payload、硬件 ISP 版 libcamera 等模块化 RPM。
- 视频改用 `qcom-va-driver`（上游固定 `0980a1decf26`），系统标准 FFmpeg、GStreamer、OBS 通过 libva 使用 Iris 硬件编解码。不再打包自定义 FFmpeg/V4L2 补丁或 OBS V4L2 插件。
- Fedora 官方 `ffmpeg-free` 搭配 RPM Fusion free 的 `libavcodec-freeworld` 以提供 H.264/HEVC 解码；不再用自定义 Epoch 和 repo override 强制替换发行版 FFmpeg。
- KDE OSK 与 Droidloom ARM64 独立构建，暂不默认启用。

构建脚本：`scripts/build-fedora45-preview.sh ROOTFS_CHECKOUT RPM_OUTPUT`。在 Fedora 45 ARM64 容器中原生构建，输出到本地目录供 rootfs CI 使用；无 Copr 发布操作。详见 [开发说明](docs/fedora45-preview.md)、[Droidloom ARM64](docs/droidloom-fedora45-arm64.md)。
