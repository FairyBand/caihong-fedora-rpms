#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Native ARM64 Fedora 45 container only. No Copr publishing or device access.
set -Eeuo pipefail
source_root=${1:?rootfs checkout path}; output=${2:?rpm output directory}
repo=$(cd -- "$(dirname -- "$0")/.." && pwd)
[[ $(uname -m) == aarch64 ]] || { echo 'native aarch64 required' >&2; exit 1; }
. /etc/os-release
[[ $ID == fedora && $VERSION_ID == 45 ]] || { echo 'Fedora 45 required' >&2; exit 1; }
[[ -s $source_root/release/KERNEL_PAYLOAD ]] || { echo 'missing isolated kernel payload' >&2; exit 1; }
dnf -y install git rpm-build rpmdevtools dnf5-plugins gcc gcc-c++ make python3 createrepo_c gpgverify
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
commit=$(git -c safe.directory="$source_root" -C "$source_root" rev-parse HEAD)
release=$(cat "$source_root/release/KERNEL_RELEASE")
kernel_version=$(printf '%s' "$release" | sed 's/[^[:alnum:].+]/_/g')
source_archive=$work/$commit.tar.gz
git -c safe.directory="$source_root" -C "$source_root" archive --format=tar.gz --prefix="caihong-linux-rootfs-$commit/" -o "$source_archive" "$commit"
mkdir -p "$output"
# Build dependency lookup optionally uses locally built RPMs, never the production project.
createrepo_c "$output"
cat >/etc/yum.repos.d/caihong-preview-build.repo <<REPO
[caihong-preview-build]
name=Caihong local preview build
baseurl=file://$output
enabled=1
gpgcheck=0
priority=10
REPO
failed=()
for name in caihong-qbootctl caihong-kernel-updater caihong-kernel-payload caihong-device-support caihong-audio caihong-firmware caihong-ssc caihong-npu power-profiles-daemon-caihong libcamera-caihong plasma-camera-caihong qcom-va-driver kde-osk caihong-adbd caihong-toolbox; do
    (
    set -Eeuo pipefail
    echo "=== Building $name ==="
    top=$work/$name
    mkdir -p "$top"/{SOURCES,SPECS,BUILD,BUILDROOT,RPMS,SRPMS}
    cp "$repo/SOURCES/"* "$top/SOURCES/"
    cp "$repo/SPECS/$name.spec" "$top/SPECS/"
    case "$name" in
      caihong-device-support|caihong-audio|caihong-firmware|caihong-ssc|caihong-npu|power-profiles-daemon-caihong|caihong-adbd) ln "$source_archive" "$top/SOURCES/" ;;
      caihong-kernel-payload) cp "$source_root/release/$(cat "$source_root/release/KERNEL_PAYLOAD")" "$top/SOURCES/" ;;
    esac
    spec="$top/SPECS/$name.spec"
    # Pin local source and kernel release without mutating any checked-out spec.
    sed -i -e "1i%global rootfs_commit $commit\n%global preview_kernel_version $kernel_version" "$spec"
    spectool -g -C "$top/SOURCES" "$spec"
    dnf -y builddep "$spec"
    rpmbuild -bb --define "_topdir $top" "$spec"
    find "$top/RPMS" -type f -name '*.rpm' -exec cp -t "$output" {} +
    createrepo_c --update "$output"
    dnf clean metadata
    rm -rf "$top"
    ) &
    # Wait outside the build subshell so its errexit stays active; continue
    # independent specs and report every failed package at the end.
    if wait $!; then
        echo "=== Built $name ==="
    else
        failed+=("$name")
        echo "::error::RPM build failed: $name" >&2
    fi
done
if (( ${#failed[@]} )); then
    printf 'Failed preview RPMs: %s\n' "${failed[*]}" >&2
    exit 1
fi

# Optional separate Droidloom RPM build. Keep it out of baseline rootfs until
# Android boot and hardware rendering have been validated on Caihong.
if [[ ${BUILD_DROIDLOOM:-0} == 1 ]]; then
for name in droidloom-base droidloom-image droidloom-runtime; do
    top=$work/$name
    mkdir -p "$top"/{SOURCES,SPECS,BUILD,BUILDROOT,RPMS,SRPMS}
    cp "$repo/SPECS/$name.spec" "$top/SPECS/"
    spec="$top/SPECS/$name.spec"
    spectool -g -C "$top/SOURCES" "$spec"
    dnf -y builddep "$spec"
    rpmbuild -bb --define "_topdir $top" "$spec"
    find "$top/RPMS" -type f -name '*.rpm' -exec cp -t "$output" {} +
    rm -rf "$top"
done
createrepo_c --update "$output"
fi

