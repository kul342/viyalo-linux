#!/usr/bin/env python3
"""Apply VIYALO branding and compatibility fixes to the staged live build."""

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
BUILD_ROOT = ROOT / "work/chroots/buildiso/viyalo/artix"
TOOLS_ROOT = ROOT / "work/tools/usr/local"


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if old in text:
        path.write_text(text.replace(old, new), encoding="utf-8")
    elif new not in text:
        raise ValueError(f"expected text not found in {path}: {old!r}")


def main() -> int:
    try:
        rootfs = BUILD_ROOT / "rootfs"
        livefs = BUILD_ROOT / "livefs"
        grub_dir = livefs / "usr/share/grub/cfg"
        grub_config = grub_dir / "grub.cfg"
        kernels_config = grub_dir / "kernels.cfg"
        variables_config = grub_dir / "variable.cfg"

        module_dir = rootfs / "usr/lib/grub/x86_64-efi"
        if not (module_dir / "efi_uga.mod").exists():
            if not (module_dir / "efi_gop.mod").exists():
                raise ValueError("GRUB has neither efi_uga nor efi_gop")
            text = grub_config.read_text(encoding="utf-8")
            text = "\n".join(
                line for line in text.splitlines() if line.strip() != "insmod efi_uga"
            ) + "\n"
            grub_config.write_text(text, encoding="utf-8")

        replace_once(grub_config, "--class=artix ", "--class=viyalo ")
        replace_once(
            kernels_config,
            'menuentry "From CD/DVD/ISO: artix.x86_64 " --class=artix.x86_64',
            'menuentry "VIYALO Linux (Live, CD/DVD/ISO) " --class=viyalo',
        )
        replace_once(
            kernels_config,
            'menuentry "From Stick/HDD: artix.x86_64 " --class=artix.x86_64',
            'menuentry "VIYALO Linux (Live, USB) " --class=viyalo',
        )
        replace_once(
            variables_config,
            "/boot/grub/themes/artix/theme.txt",
            "/boot/grub/themes/viyalo/theme.txt",
        )

        if not (rootfs / "usr/share/grub/themes/viyalo/theme.txt").is_file():
            raise ValueError("custom VIYALO GRUB theme is missing from rootfs")

        replace_once(
            TOOLS_ROOT / "share/artools/lib/iso/grub.sh",
            '"${theme}"/themes/artix "${grub}"/themes',
            '"${theme}"/themes/viyalo "${grub}"/themes',
        )
        # The ISO label is also written into the kernel command line by the GRUB
        # stage, so it must not depend on the build date: an image whose boot
        # files were generated in one month and whose ISO was assembled in the
        # next cannot find its own boot medium.
        for old in ('iso_label="ARTIX_$(date +%Y%m)"', 'iso_label="VIYALO_$(date +%Y%m)"'):
            build_text = (TOOLS_ROOT / "bin/buildiso").read_text(encoding="utf-8")
            if old in build_text:
                replace_once(TOOLS_ROOT / "bin/buildiso", old, 'iso_label="VIYALO_LIVE"')
        if 'iso_label="VIYALO_LIVE"' not in (TOOLS_ROOT / "bin/buildiso").read_text(encoding="utf-8"):
            raise ValueError("cannot pin the ISO label in buildiso")
        replace_once(
            TOOLS_ROOT / "share/artools/lib/iso/iso.sh",
            'appid="$(get_osname) Live/Rescue CD"',
            'appid="VIYALO Linux Live"',
        )
        replace_once(
            TOOLS_ROOT / "share/artools/lib/iso/iso.sh",
            'publisher="$(get_osname) <$(get_disturl)>"',
            'publisher="VIYALO Linux"',
        )
        replace_once(
            TOOLS_ROOT / "share/artools/lib/iso/iso.sh",
            '-preparer "Prepared by artools/${0##*/}"',
            '-preparer "VIYALO Linux ISO"',
        )
        build_script = TOOLS_ROOT / "bin/buildiso"
        build_text = build_script.read_text(encoding="utf-8")
        filename_function = (
            'gen_iso_fn(){\n'
            '    printf "%s\\n" "viyalo-linux-${INITSYS}-${ISO_VERSION}-${arch}"\n'
            '}\n'
        )
        pattern = r"gen_iso_fn\(\)\{.*?\n\}"
        if re.search(pattern, build_text, flags=re.DOTALL):
            build_text = re.sub(
                pattern,
                lambda _match: filename_function.rstrip(),
                build_text,
                count=1,
                flags=re.DOTALL,
            )
            build_script.write_text(build_text, encoding="utf-8")
        elif filename_function.strip() not in build_text:
            raise ValueError(f"cannot set the VIYALO ISO filename in {build_script}")
    except (OSError, ValueError) as error:
        print(f"VIYALO build preparation failed: {error}", file=sys.stderr)
        return 1

    print("Applied VIYALO live boot and media branding.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
