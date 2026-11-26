#!/bin/sh
# Read-only check for the local prerequisites required by the Artix ISO workflow.
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
missing=0
required='pacman buildiso python3 mksquashfs xorriso'

printf 'VIYALO ISO build preflight\n'
printf 'Project: %s\n' "$ROOT"

if [ -r /etc/os-release ]; then
    . /etc/os-release
    printf 'Host: %s (%s)\n' "${PRETTY_NAME:-unknown}" "${ID:-unknown}"
fi

find_tool() {
    name=$1
    if command -v "$name" >/dev/null 2>&1; then
        return 0
    fi
    for root in "$ROOT/work/tools/usr/local/bin" "$ROOT/work/host-tools/usr/bin"; do
        if [ -x "$root/$name" ]; then
            return 0
        fi
    done
    return 1
}

for name in $required; do
    if find_tool "$name"; then
        printf '  found  %s\n' "$name"
    else
        printf '  missing %s\n' "$name"
        missing=1
    fi
done

for file in \
    "$ROOT/iso-profiles/common/common.yaml" \
    "$ROOT/iso-profiles/viyalo/profile.yaml" \
    "$ROOT/iso-profiles/viyalo/root-overlay/usr/share/lxqt/themes/viyalo/lxqt-panel.qss"; do
    if [ -r "$file" ]; then
        printf '  found  %s\n' "${file#"$ROOT"/}"
    else
        printf '  missing project input: %s\n' "${file#"$ROOT"/}"
        missing=1
    fi
done

if command -v python3 >/dev/null 2>&1; then
    if ! python3 "$ROOT/scripts/validate-profile.py"; then
        missing=1
    fi
else
    printf '  missing python3 (profile structure validation unavailable)\n'
    missing=1
fi

if grep -Eq '^[[:space:]]*-[[:space:]]*(systemd|gdm)([[:space:]]|$)' \
    "$ROOT/iso-profiles/common/common.yaml" "$ROOT/iso-profiles/viyalo/profile.yaml"; then
    printf 'ERROR: a forbidden init/display-manager package is listed in the profile.\n' >&2
    exit 1
fi

if command -v qemu-system-x86_64 >/dev/null 2>&1; then
    printf '  found  qemu-system-x86_64 (boot verification available)\n'
else
    printf '  note   qemu-system-x86_64 missing (ISO can build, VM boot check unavailable)\n'
fi

if [ "$missing" -ne 0 ]; then
    printf '\nPreflight failed. This script made no system changes and did not build an ISO.\n' >&2
    exit 1
fi

printf '\nPreflight passed. This confirms tool/input presence only; package resolution and VM boot still need to be run.\n'
