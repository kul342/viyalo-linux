# ISO build notes

The preview images were assembled with Artix `artools-iso` / `buildiso` and the
profile in `iso-profiles/viyalo`. The generated images and SHA-256 files are in
the ignored `iso-output/viyalo/` directory. Checksums are written from that
directory, so `sha256sum -c '*.sha256'` works there.

For a rootless build, map the current host UID/GID to namespace root and map
subordinate IDs for the remaining UIDs. Mapping only namespace root to the host user
leaves `/home/viyalo` owned by `nobody` inside SquashFS, which prevents the live
session from starting. This host has `100000:65536` subordinate UID and GID
ranges; the working mapping was:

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
`libisoburn` libraries.

## Updating an existing build tree

For overlay or package changes there is no need to rebuild the chroots. Inside
the user namespace shown above:

1. Install new packages into the staged `rootfs` with `pacman --root`, using
   `work/home/.config/artools/pacman.conf.d/iso-x86_64.conf`, with `/dev`,
   `/proc` and `/sys` bind-mounted. Remove the generated
   `rootfs/boot/initramfs*.img` afterwards.
2. Copy changed files from `root-overlay/` into
   `work/chroots/buildiso/viyalo/artix/rootfs/`, and from `live-overlay/` into
   `.../artix/livefs/`. Delete files that were removed from the overlay.
   Keep `sudoers.d` files owned by namespace root with mode `0440`.
3. Do not copy the `etc/calamares` symlink as a directory; copy the files under
   `etc/calamares-offline/`.
4. Run the SquashFS and ISO stages:

```sh
W=$PWD/work; T=$W/tools/usr/local
export HOME=$W/home PATH=$T/bin:$PATH:$W/host-tools/usr/bin USER=root
export LIBDIR=$T/share/artools/lib DATADIR=$T/share/artools
export ISO_VERSION=YYYYMMDD
buildiso -p viyalo -sc   # can exit nonzero after printing the next step
buildiso -p viyalo -zc
```

5. Recreate the `.sha256` file and check the images with `md5sum -c *.md5` in
   `work/chroots/buildiso/viyalo/iso/LiveOS/`.

Set `BUILD_ID` in `root-overlay/usr/lib/os-release` to the image date.

The ISO label is fixed to `VIYALO_LIVE` by `scripts/patch-live-build.py`. Stock `buildiso` uses the build month, and the GRUB stage copies that label into `boot/grub/kernels.cfg`; if the ISO is assembled in a later month than the boot files were generated, the kernel waits for a disk label that does not exist and drops to an emergency shell. If you see `label=` with another value in `iso/boot/grub/kernels.cfg`, correct it before running `-zc`.

Installing a new package usually needs a full `pacman -Syu` in the staged
`rootfs`, because the repositories are rolling. Use `--ignore linux` unless the
boot files are rebuilt too. After an upgrade, copy the whole `root-overlay/`
again: upgraded packages can replace configuration files.
