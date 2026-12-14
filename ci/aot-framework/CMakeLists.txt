# SPDX-License-Identifier: GPL-2.0-or-later
#
# The iOS slice of UmlArm64Aot.framework, built from an AOT artifact without
# configuring the whole emulator. The workflow that replaces the official
# framework uses it; a normal product build wraps the same artifact through
# darwin/cpu/arm64/aot/CMakeLists.txt.
cmake_minimum_required(VERSION 3.27)
project(andarium_aot_framework LANGUAGES C ASM)

if(NOT UML_AOT_ARTIFACT_DIR)
    message(FATAL_ERROR "UML_AOT_ARTIFACT_DIR must name an AOT artifact directory")
endif()
if(NOT EXISTS "${UML_AOT_ARTIFACT_DIR}/artifact.json" OR
   NOT EXISTS "${UML_AOT_ARTIFACT_DIR}/blob.bin")
    message(FATAL_ERROR "${UML_AOT_ARTIFACT_DIR} is not an AOT artifact directory")
endif()

set(_deployment "${CMAKE_OSX_DEPLOYMENT_TARGET}")
if(NOT _deployment)
    set(_deployment "26.0")
endif()
set(_framework "${CMAKE_BINARY_DIR}/lib/UmlArm64Aot.framework")
file(MAKE_DIRECTORY "${_framework}")
file(WRITE "${_framework}/Info.plist"
"<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">
<plist version=\"1.0\">
<dict>
	<key>CFBundleExecutable</key>
	<string>UmlArm64Aot</string>
	<key>CFBundleIdentifier</key>
	<string>org.uml-darwin.arm64-aot</string>
	<key>CFBundleInfoDictionaryVersion</key>
	<string>6.0</string>
	<key>CFBundleName</key>
	<string>UmlArm64Aot</string>
	<key>CFBundlePackageType</key>
	<string>FMWK</string>
	<key>CFBundleShortVersionString</key>
	<string>1.0</string>
	<key>CFBundleVersion</key>
	<string>1</string>
	<key>MinimumOSVersion</key>
	<string>${_deployment}</string>
</dict>
</plist>
")
configure_file("${CMAKE_CURRENT_SOURCE_DIR}/../../Kernarium/PrivacyManifests/UmlArm64Aot.xcprivacy"
    "${_framework}/PrivacyInfo.xcprivacy" COPYONLY)

add_library(uml_arm64_aot_framework SHARED
    "${CMAKE_CURRENT_SOURCE_DIR}/../../darwin/cpu/arm64/aot/aot_blob.S")
set_source_files_properties("${CMAKE_CURRENT_SOURCE_DIR}/../../darwin/cpu/arm64/aot/aot_blob.S"
    PROPERTIES COMPILE_DEFINITIONS
    "AOT_BLOB=\"${UML_AOT_ARTIFACT_DIR}/blob.bin\"")
set_target_properties(uml_arm64_aot_framework PROPERTIES
    LINKER_LANGUAGE C
    PREFIX ""
    SUFFIX ""
    OUTPUT_NAME "UmlArm64Aot"
    LIBRARY_OUTPUT_DIRECTORY "${_framework}"
    BUILD_WITH_INSTALL_NAME_DIR TRUE
    INSTALL_NAME_DIR "@rpath/UmlArm64Aot.framework")
add_custom_command(TARGET uml_arm64_aot_framework POST_BUILD
    COMMAND /usr/bin/codesign --force --sign - "${_framework}"
    COMMENT "Code-signing UmlArm64Aot.framework"
    VERBATIM)
