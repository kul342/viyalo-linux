#!/bin/sh
# Record the exact package versions of a staged buildiso rootfs, so an image can
# be compared with or rebuilt from the same inputs. Read-only: it only queries
# the pacman database inside the rootfs.
# Usage: scripts/capture-lock.sh <image-id> [rootfs]
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
id=${1:?usage: capture-lock.sh <image-id> [rootfs]}
rootfs=${2:-$ROOT/work/chroots/buildiso/viyalo/artix/rootfs}
out=$ROOT/packages/lock-$id.txt
db=$rootfs/var/lib/pacman
{
    printf '# Package versions in the VIYALO %s rootfs (pacman -Q).\n' "$id"
    printf '# Repository snapshot: Artix rolling, no pinned mirror date.\n'
    pacman -Q --dbpath "$db" | LC_ALL=C sort
} > "$out"
printf 'Wrote %s (%s packages)\n' "${out#"$ROOT"/}" "$(pacman -Q --dbpath "$db" | wc -l)"
