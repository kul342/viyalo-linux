# ISO build notes

The preview images were assembled with Artix `artools-iso` / `buildiso` and the
profile in `iso-profiles/viyalo`. The generated images and SHA-256 files are in
the ignored `iso-output/viyalo/` directory. Checksums are written from that
directory, so `sha256sum -c '*.sha256'` works there.

For a rootless build, map the current host UID/GID to namespace root and map
subordinate IDs for the remaining UIDs. Mapping only namespace root to the host user
leaves `/home/viyalo` owned by `nobody` inside SquashFS, which prevents the live
session from starting. This host has `100000:65536` subordinate UID and GID
ranges; the working mapping for the 20261126 image was:

```sh
unshare -Urm --map-users=1:100000:1000 --map-groups=1:100000:1000 ...
```

With that mapping, host UID/GID `100999` (live user `1000` in the chroot) is
visible as UID/GID `1000` inside the namespace and is stored correctly in the
SquashFS image.

The VIYALO boot patch must run after the chroots are prepared and before GRUB
is generated. It applies the custom menu labels and theme, removes the missing
EFI UGA module request, and sets the ISO label and filename. The staged workflow
used for this image was:

1. `buildiso -p viyalo -x` to prepare the root and live filesystems.
2. `python3 scripts/patch-live-build.py` to apply VIYALO boot branding and
   compatibility settings.
3. `buildiso -p viyalo -bc` to generate the boot files and GRUB config.
4. `buildiso -p viyalo -sc` to create the SquashFS images.
5. `buildiso -p viyalo -zc` to assemble the ISO.

The staged `-x`, `-b`, `-s` and `-z` modes return after their requested stage;
`-c` preserves the build workspace between stages. The `buildiso` executable,
its libraries, pacman configuration and package cache used for this build were
kept under ignored `work/`. Package versions came from rolling Artix
repositories and are not locked, so rerunning later can produce different
contents.

Builds need the local tool roots on `PATH`: `work/tools/usr/local/bin` for
`buildiso` and `work/host-tools/usr/bin` for `mksquashfs` and `xorriso`. The
local `xorriso` wrapper in `work/tools/usr/local/bin` points at the bundled
`libisoburn` libraries. When a module config or package is added, sync the
overlay into `work/chroots/buildiso/viyalo/artix/{rootfs,livefs}` from inside
the user namespace, install new packages into the staged rootfs with
`pacman --root`, then rerun `-sc` and `-zc`. Regenerate the SquashFS `.md5`
files in `work/chroots/buildiso/viyalo/iso/LiveOS/` if `md5sum` was unavailable
during the SquashFS step.

For an overlay-only change there is no need to rebuild the chroots. Copy the
changed files from `iso-profiles/viyalo/root-overlay/` into
`work/chroots/buildiso/viyalo/artix/rootfs/` from inside the user namespace,
then rerun `buildiso -p viyalo -sc` and `buildiso -p viyalo -zc` with
`ISO_VERSION` set to the new image date. Recreate the `.sha256` file after the
ISO is assembled. Do not copy the `etc/calamares` symlink as a directory; copy
the files under `etc/calamares-offline/` instead. Remove the hidden
`viyalo-debug` autostart and the partial `livefs/etc/calamares-offline` overlay
if an older staged tree still contains them; the live session must use the
single Calamares configuration from the root filesystem.
