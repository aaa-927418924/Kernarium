// SPDX-License-Identifier: GPL-2.0-or-later

import Foundation

/// A diagnostic build's runtime environment. A normal build compiles none of
/// this and changes nothing; the CI diagnostic lane passes
/// `-DANDARIUM_DIAGNOSTICS` (and optionally `-DANDARIUM_JIT_LEGACY`).
enum Diagnostics {
    static func install() {
#if ANDARIUM_DIAGNOSTICS
        setenv("UML_GPU_FRAME_STATS", "1", 1)
#if ANDARIUM_JIT_LEGACY
        setenv("DARWIN_UML_A64_JIT_BACKEND", "legacy", 1)
#endif
#endif
    }
}
