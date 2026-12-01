#!/usr/bin/env bash
# Server kernel + USB Ethernet (RTL8152/8153) for docks. Separate output dir; the installed
# kernel's build dir (kernel-clang) and artifacts are left untouched.
set -euo pipefail
root="$HOME/android/lineage"
ws="$(cd "$(dirname "$0")" && pwd)"   # folder holding merlin-usb.config
export PATH="$root/prebuilts/clang/kernel/linux-x86/clang-r416183b/bin:$PATH"
cd "$root/kernel/xiaomi/mt6768"
cp "$ws/merlin-usb.config" arch/arm64/configs/vendor/merlin-usb.config
base="$HOME/android/merlinx-build/kernel-clang"
out="$HOME/android/merlinx-build/kernel-clang-usb"
log="$HOME/android/merlinx-build/logs"
[ -d "$out" ] || cp -a "$base" "$out"
args=(O="$out" ARCH=arm64 CC=clang LD=ld.lld AR=llvm-ar NM=llvm-nm OBJCOPY=llvm-objcopy OBJDUMP=llvm-objdump READELF=llvm-readelf STRIP=llvm-strip CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_ARM32=arm-linux-gnueabi- CLANG_TRIPLE=aarch64-linux-gnu- LLVM_IAS=1)
make "${args[@]}" vendor/mt6768_defconfig vendor/merlin.config vendor/merlin-server.config vendor/merlin-usb.config > "$log/kernel-usb-config.log" 2>&1
python3 - "$out/.config" <<'PY'
import sys
from pathlib import Path
s=set(Path(sys.argv[1]).read_text().splitlines())
want=[x for f in ('arch/arm64/configs/vendor/merlin-server.config','arch/arm64/configs/vendor/merlin-usb.config') for x in Path(f).read_text().splitlines() if x.startswith('CONFIG_')]
missing=[x for x in want if x not in s]
assert not missing, missing
print(f'{len(want)} fragment options retained', flush=True)
PY
diff <(grep '^CONFIG_' "$base/.config" | sort) <(grep '^CONFIG_' "$out/.config" | sort) > "$log/kernel-usb-config.diff" || true
echo "config diff vs installed kernel:"; cat "$log/kernel-usb-config.diff"
make -j6 "${args[@]}" Image.gz dtbs modules > "$log/kernel-usb-compile.log" 2>&1
mkdir -p "$HOME/android/merlinx-build/artifacts"
cp "$out/arch/arm64/boot/Image.gz" "$HOME/android/merlinx-build/artifacts/merlinx-server-usb-Image.gz"
sha256sum "$HOME/android/merlinx-build/artifacts/merlinx-server-usb-Image.gz"
echo 'USB kernel build complete.'
