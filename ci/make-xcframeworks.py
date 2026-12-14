#!/usr/bin/env python3
"""Wrap the official device frameworks in .xcframework bundles.

The official IPA ships plain .framework bundles. The Andarium Xcode project
links and embeds .xcframework bundles, so this script creates a one-slice
(ios-arm64) .xcframework around each official framework.
"""

from __future__ import annotations

import os
import plistlib
import shutil
import sys

NAMES = (
    "KRuntime_Android_6_18_4K",
    "MesaEGL",
    "MesaGallium",
    "KosmicKrisp",
    "UmlArm64Aot",
)


def main() -> int:
    if len(sys.argv) != 3:
        print(f"usage: {sys.argv[0]} FRAMEWORKS_DIR XCFRAMEWORKS_DIR", file=sys.stderr)
        return 2
    source, destination = sys.argv[1:]
    for name in NAMES:
        framework = os.path.join(source, f"{name}.framework")
        if not os.path.isdir(framework):
            print(f"error: missing {framework}", file=sys.stderr)
            return 1
        xcframework = os.path.join(destination, f"{name}.xcframework")
        slice_dir = os.path.join(xcframework, "ios-arm64")
        os.makedirs(slice_dir, exist_ok=True)
        target = os.path.join(slice_dir, f"{name}.framework")
        if os.path.isdir(target):
            shutil.rmtree(target)
        shutil.copytree(framework, target, symlinks=True)
        info = {
            "AvailableLibraries": [
                {
                    "LibraryIdentifier": "ios-arm64",
                    "LibraryPath": f"{name}.framework",
                    "SupportedArchitectures": ["arm64"],
                    "SupportedPlatform": "ios",
                }
            ],
            "CFBundlePackageType": "XFWK",
            "XCFrameworkFormatVersion": "1.0",
        }
        with open(os.path.join(xcframework, "Info.plist"), "wb") as handle:
            plistlib.dump(info, handle)
        print(f"wrapped {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
