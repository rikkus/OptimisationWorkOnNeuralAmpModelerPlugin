#!/usr/bin/env python3
"""Duplicate the NeuralAmpModeler iPlug2 project into a differently-identified sibling.

Used to build two AUv3s that can be installed and loaded side by side (e.g. in AUM)
so the fused NEON WaveNet engine can be A/B'd against the generic path on-device.

Unlike the stock duplicate.py this:
  - protects the substring "NeuralAmpModelerCore", so the ~40 include paths and
    Xcode group paths pointing at the DSP submodule keep resolving;
  - writes nothing outside the new project directory;
  - sets the AU identity and the fused define itself, so a variant can be
    regenerated reproducibly after the master project changes.

Run from the repo root:

    ./make_ab_variant.py NAMFused   "NAM Fused"   NMf1 "NAM FUSED"   fused
    ./make_ab_variant.py NAMGeneric "NAM Generic" NMg1 "NAM GENERIC" generic
"""

import os
import re
import shutil
import subprocess
import sys

SRC = "NeuralAmpModeler"
CORE = "NeuralAmpModelerCore"
SENTINEL = "\x00__NAM_CORE__\x00"

# Fixed across both variants: only the AU subtype and the fused define differ.
PLUG_MFR = "Rik"
PLUG_MFR_ID = "RkHm"
BUNDLE_DOMAIN = "cc"
BUNDLE_MFR = "hemsley"

SKIP_DIRS = {".git", "xcuserdata", "build", "build-ios", "build-mac", "build-win"}
SKIP_FILES = {".DS_Store"}


def ignore(directory, names):
    return [n for n in names if n in SKIP_DIRS or n in SKIP_FILES]


def rewrite(text, new_name):
    """Rename the project everywhere, leaving NeuralAmpModelerCore alone."""
    text = text.replace(CORE, SENTINEL)
    text = text.replace(SRC, new_name)
    text = text.replace(SRC.upper(), new_name.upper())
    return text.replace(SENTINEL, CORE)


def rewrite_tree(root, new_name):
    """Rewrite file contents, then rename paths, bottom-up."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for filename in filenames:
            if filename in SKIP_FILES:
                continue
            path = os.path.join(dirpath, filename)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    original = f.read()
            except (UnicodeDecodeError, IsADirectoryError):
                continue  # binary resource (image, font, ...) - leave alone
            updated = rewrite(original, new_name)
            if updated != original:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(updated)

    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        for name in filenames + dirnames:
            if SRC not in name:
                continue
            os.rename(
                os.path.join(dirpath, name),
                os.path.join(dirpath, rewrite(name, new_name)),
            )


def sub_file(path, pattern, replacement, expected=1):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    updated, count = re.subn(pattern, replacement, text)
    if count != expected:
        sys.exit(f"{path}: expected {expected} match(es) for {pattern!r}, found {count}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(updated)


def set_identity(root, name, plug_name, unique_id, title, fused):
    config_h = os.path.join(root, "config.h")
    sub_file(config_h, r'#define PLUG_NAME ".*"', f'#define PLUG_NAME "{plug_name}"')
    sub_file(config_h, r'#define PLUG_MFR ".*"', f'#define PLUG_MFR "{PLUG_MFR}"')
    sub_file(config_h, r"#define PLUG_MFR_ID '.*'", f"#define PLUG_MFR_ID '{PLUG_MFR_ID}'")
    sub_file(config_h, r"#define PLUG_UNIQUE_ID '.*'", f"#define PLUG_UNIQUE_ID '{unique_id}'")
    sub_file(config_h, r'#define BUNDLE_MFR ".*"', f'#define BUNDLE_MFR "{BUNDLE_MFR}"')
    sub_file(config_h, r'#define BUNDLE_DOMAIN ".*"', f'#define BUNDLE_DOMAIN "{BUNDLE_DOMAIN}"')

    # Bundle IDs must stay in lockstep with BUNDLE_DOMAIN.BUNDLE_MFR.BUNDLE_NAME
    # (composed in iPlug2/IPlug/IPlug_include_in_plug_hdr.h) or the AUv3 finds no
    # resources at runtime and renders blank.
    pbxproj = os.path.join(root, "projects", f"{name}-iOS.xcodeproj", "project.pbxproj")
    sub_file(
        pbxproj,
        rf"com\.StevenAtkinson\.{re.escape(name)}",
        f"{BUNDLE_DOMAIN}.{BUNDLE_MFR}.{name}",
        expected=6,
    )

    # On-screen title: a hard-coded literal, not PLUG_NAME.
    sub_file(os.path.join(root, f"{name}.cpp"), r'"NEURAL AMP MODELER"', f'"{title}"')
    sub_file(os.path.join(root, f"{name}Controls.h"), r'"NEURAL AMP MODELER"', f'"{title}"')

    # The only functional difference between the two variants.
    xcconfig = os.path.join(root, "config", f"{name}-ios.xcconfig")
    if not fused:
        sub_file(xcconfig, r" NAM_ENABLE_FUSED", "")


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    name, plug_name, unique_id, title, engine = sys.argv[1:]
    if engine not in ("fused", "generic"):
        sys.exit("engine must be 'fused' or 'generic'")
    if len(unique_id) != 4:
        sys.exit("unique_id (the AU subtype) must be exactly 4 characters")
    if not os.path.isdir(SRC):
        sys.exit(f"run this from the repo root (no {SRC}/ here)")
    if os.path.exists(name):
        sys.exit(f"{name}/ already exists - remove it first")

    shutil.copytree(SRC, name, ignore=ignore)
    rewrite_tree(name, name)
    set_identity(name, name, plug_name, unique_id, title, engine == "fused")

    # Regenerate the Info.plists (AudioComponents name/subtype/manufacturer) from
    # the new config.h. Must run with cwd=projects/, as the Xcode build phase does.
    subprocess.run(
        [sys.executable, "../scripts/update_version-ios.py"],
        cwd=os.path.join(name, "projects"),
        check=True,
    )

    print(f"created {name}/  ({plug_name}, subtype {unique_id}, {engine} engine)")


if __name__ == "__main__":
    main()
