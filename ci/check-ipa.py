#!/usr/bin/env python3
"""Check an Andarium IPA's identifier, version and required payload."""

from __future__ import annotations

import plistlib
import sys
import zipfile

BUNDLE_ID = "com.imxieyi.andarium"
FRAMEWORKS = (
    "KRuntime_Android_6_18_4K",
    "MesaEGL",
    "MesaGallium",
    "KosmicKrisp",
    "UmlArm64Aot",
)


def main() -> int:
    if len(sys.argv) != 4:
        print(f"usage: {sys.argv[0]} IPA VERSION BUILD", file=sys.stderr)
        return 2
    ipa, version, build = sys.argv[1:]
    with zipfile.ZipFile(ipa) as archive:
        names = set(archive.namelist())
        root = "Payload/Andarium.app/"
        info = plistlib.loads(archive.read(root + "Info.plist"))
        expected = {
            "CFBundleIdentifier": BUNDLE_ID,
            "CFBundleShortVersionString": version,
            "CFBundleVersion": build,
            "UpdateAppIdentifier": BUNDLE_ID,
        }
        for key, wanted in expected.items():
            actual = info.get(key)
            if actual != wanted:
                raise SystemExit(
                    f"error: {key}: expected {wanted!r}, got {actual!r}"
                )
        for name in ("Andarium", "andarium-system/guest/system.img"):
            if root + name not in names:
                raise SystemExit(f"error: missing {name}")
        for framework in FRAMEWORKS:
            binary = f"{root}Frameworks/{framework}.framework/{framework}"
            if binary not in names:
                raise SystemExit(f"error: missing {binary}")
        bad = archive.testzip()
        if bad is not None:
            raise SystemExit(f"error: corrupt zip entry {bad}")
    print(
        f"IPA OK: {BUNDLE_ID} {version} ({build}), "
        f"{len(FRAMEWORKS)} frameworks, system image present"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
