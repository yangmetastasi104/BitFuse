"""Rebrand the GPL-3.0 BitChord iOS build into BitFuse.

Source: BitChord-1.1.2-build71-ios-unsigned.ipa (flyingsquirrel0419/BitChord,
GPL-3.0). The bundle is unsigned, so it is rebranded in place: identifiers,
display name, version, URL scheme, icons and the localized string tables. The
Mach-O binaries are left untouched -- the build is re-signed by whatever
sideload tool the user runs.
"""

import os
import plistlib
import shutil
import sys
import zipfile

from PIL import Image

SRC_IPA = r"C:\Users\zak\Downloads\bbb\bitfuse-build\ios-downloads\BitChord-1.1.2-build71-ios-unsigned.ipa"
WORK = r"C:\Users\zak\AppData\Local\Temp\opencode\bitfuse-ios-work"
STAGE = os.path.join(WORK, "Payload")
OUT_DIR = r"C:\Users\zak\Downloads\bbb\bitfuse-build\ios"
OUT_IPA = os.path.join(OUT_DIR, "BitFuse-1.9.2-ios-unsigned.ipa")

RES = r"C:\Users\zak\Downloads\bbb\bitfuse-src\BitFuse-main\app\src\main\res"
ICON_BG = os.path.join(RES, "drawable-xxxhdpi", "ic_launcher_background.webp")
ICON_FG = os.path.join(RES, "drawable-xxxhdpi", "ic_launcher_foreground.webp")

APP_ID = "com.music.bitfuse"
WIDGET_ID = APP_ID + ".widget"
APP_NAME = "BitFuse"
VERSION = "1.9.2"
BUILD = "37"
URL_SCHEME = "bitfuse"
OLD_NAME = "BitChord"
NEW_NAME = "BitFuse"
OLD_ID = "app.bitchord.BitChord"
OLD_WIDGET_ID = "app.bitchord.BitChord.widget"


def log(msg):
    print(msg, flush=True)


def extract():
    if os.path.isdir(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK)
    with zipfile.ZipFile(SRC_IPA) as z:
        z.extractall(WORK)
    log("extracted -> " + WORK)


def app_bundle():
    payload = os.path.join(WORK, "Payload")
    apps = [d for d in os.listdir(payload) if d.endswith(".app")]
    if len(apps) != 1:
        sys.exit("expected one .app, found %r" % apps)
    return os.path.join(payload, apps[0])


def rename_bundle(app):
    """The .app folder name carries the display name; keep it consistent."""
    target = os.path.join(os.path.dirname(app), APP_NAME + ".app")
    if app != target:
        os.rename(app, target)
    return target


def patch_app_plist(app):
    path = os.path.join(app, "Info.plist")
    with open(path, "rb") as f:
        d = plistlib.load(f)

    d["CFBundleIdentifier"] = APP_ID
    d["CFBundleName"] = APP_NAME
    d["CFBundleDisplayName"] = APP_NAME
    d["CFBundleShortVersionString"] = VERSION
    d["CFBundleVersion"] = BUILD

    # Only the app's own scheme survives; the Discord partner scheme goes with
    # the rebrand, and an unregistered scheme is a dead callback anyway.
    d["CFBundleURLTypes"] = [
        {
            "CFBundleURLName": APP_ID,
            "CFBundleURLSchemes": [URL_SCHEME],
        }
    ]

    # Drop the asset-catalog icon name so iOS falls back to the loose PNGs,
    # which is the only icon surface a Windows-side rebrand can rewrite.
    d.pop("CFBundleIconName", None)
    icons = d.get("CFBundleIcons")
    if isinstance(icons, dict):
        icons.pop("CFBundleIconName", None)
        primary = icons.get("CFBundlePrimaryIcon")
        if isinstance(primary, dict):
            primary.pop("CFBundleIconName", None)

    with open(path, "wb") as f:
        plistlib.dump(d, f, fmt=plistlib.FMT_BINARY)
    log("patched app Info.plist -> %s %s (%s)" % (APP_ID, VERSION, BUILD))


def patch_widget_plist(app):
    plugins = os.path.join(app, "PlugIns")
    if not os.path.isdir(plugins):
        return
    for name in os.listdir(plugins):
        if not name.endswith(".appex"):
            continue
        path = os.path.join(plugins, name, "Info.plist")
        with open(path, "rb") as f:
            d = plistlib.load(f)
        old = d.get("CFBundleIdentifier", "")
        if old == OLD_WIDGET_ID:
            d["CFBundleIdentifier"] = WIDGET_ID
        elif old.startswith(OLD_ID + "."):
            d["CFBundleIdentifier"] = APP_ID + old[len(OLD_ID):]
        d["CFBundleName"] = APP_NAME + "Widget"
        d["CFBundleDisplayName"] = APP_NAME + " Widget"
        d["CFBundleShortVersionString"] = VERSION
        d["CFBundleVersion"] = BUILD
        with open(path, "wb") as f:
            plistlib.dump(d, f, fmt=plistlib.FMT_BINARY)
        log("patched %s -> %s" % (name, d["CFBundleIdentifier"]))


def rebrand_value(value):
    if isinstance(value, str):
        return value.replace(OLD_NAME, NEW_NAME)
    return value


def patch_strings(app):
    """Rewrite display values, never the lookup keys.

    Keys are the English source strings the binary asks for; changing them
    would break the lookup. Values are what the user reads, so they get the
    new name. English has no .lproj in this build -- the key is the display
    text -- so an en.lproj is synthesized from one of the translated tables.
    """
    locales = []
    key_source = None
    for name in sorted(os.listdir(app)):
        if not name.endswith(".lproj"):
            continue
        path = os.path.join(app, name, "Localizable.strings")
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            try:
                d = plistlib.load(f)
            except Exception as exc:  # a malformed table is left alone
                log("  skip %s (%s)" % (name, exc))
                continue
        if key_source is None:
            key_source = list(d.keys())
        new = {k: rebrand_value(v) for k, v in d.items()}
        changed = sum(1 for k in d if d[k] != new[k])
        with open(path, "wb") as f:
            plistlib.dump(new, f, fmt=plistlib.FMT_BINARY)
        locales.append((name, changed))

    for name, changed in locales:
        log("  strings %-10s %d value(s) renamed" % (name, changed))

    if key_source is None:
        log("  no string tables found")
        return

    en_dir = os.path.join(app, "en.lproj")
    os.makedirs(en_dir, exist_ok=True)
    en = {k: rebrand_value(k) for k in key_source}
    with open(os.path.join(en_dir, "Localizable.strings"), "wb") as f:
        plistlib.dump(en, f, fmt=plistlib.FMT_BINARY)
    log("  synthesized en.lproj (%d keys)" % len(en))


def build_master_icon():
    bg = Image.open(ICON_BG).convert("RGBA")
    fg = Image.open(ICON_FG).convert("RGBA")
    size = max(bg.size)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    canvas.alpha_composite(bg.resize((size, size), Image.LANCZOS), (0, 0))
    canvas.alpha_composite(fg.resize((size, size), Image.LANCZOS), (0, 0))
    # iOS masks the corners itself and renders alpha as black: flatten.
    flat = Image.new("RGB", (size, size), (0, 0, 0))
    flat.paste(canvas, (0, 0), canvas)
    return flat


def write_icons(app, master):
    targets = [
        ("AppIcon60x60@2x.png", 120),
        ("AppIcon60x60@3x.png", 180),
        ("AppIcon76x76@2x~ipad.png", 152),
        ("AppIcon83.5x83.5@2x~ipad.png", 167),
    ]
    for name, px in targets:
        master.resize((px, px), Image.LANCZOS).save(os.path.join(app, name), "PNG", optimize=True)
        log("  icon %-30s %dx%d" % (name, px, px))


def add_icon_entries(app):
    """The plist lists two icon files; add the retina variants so every
    device class has a native size instead of an upscaled one."""
    path = os.path.join(app, "Info.plist")
    with open(path, "rb") as f:
        d = plistlib.load(f)
    icons = d.setdefault("CFBundleIcons", {})
    primary = icons.setdefault("CFBundlePrimaryIcon", {})
    primary["CFBundleIconFiles"] = [
        "AppIcon60x60",
        "AppIcon60x60@3x",
        "AppIcon76x76@2x~ipad",
        "AppIcon83.5x83.5@2x~ipad",
    ]
    primary.pop("CFBundleIconName", None)
    with open(path, "wb") as f:
        plistlib.dump(d, f, fmt=plistlib.FMT_BINARY)


def patch_frameworks(app):
    """First-party frameworks keep the old identifier otherwise; Discord's
    own SDK framework keeps its vendor id, as it must."""
    fw_dir = os.path.join(app, "Frameworks")
    if not os.path.isdir(fw_dir):
        return
    for name in sorted(os.listdir(fw_dir)):
        if not name.endswith(".framework"):
            continue
        path = os.path.join(fw_dir, name, "Info.plist")
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            d = plistlib.load(f)
        old = d.get("CFBundleIdentifier", "")
        if not old.startswith(OLD_ID + "."):
            log("  framework %-28s kept as %s" % (name, old))
            continue
        d["CFBundleIdentifier"] = APP_ID + old[len(OLD_ID):]
        with open(path, "wb") as f:
            plistlib.dump(d, f, fmt=plistlib.FMT_BINARY)
        log("  framework %-28s -> %s" % (name, d["CFBundleIdentifier"]))


def rename_executables(app):
    """The Mach-O names are what the old plist pointed at; renaming the file
    and the key together keeps the bundle self-consistent."""
    plan = [(app, "BitChord", APP_NAME)]
    plugins = os.path.join(app, "PlugIns")
    if os.path.isdir(plugins):
        for name in os.listdir(plugins):
            if name.endswith(".appex"):
                plan.append((os.path.join(plugins, name), "BitChordWidget", APP_NAME + "Widget"))

    for bundle, old_exe, new_exe in plan:
        old_path = os.path.join(bundle, old_exe)
        if not os.path.isfile(old_path):
            log("  executable %s not found, skipped" % old_exe)
            continue
        os.rename(old_path, os.path.join(bundle, new_exe))
        plist = os.path.join(bundle, "Info.plist")
        with open(plist, "rb") as f:
            d = plistlib.load(f)
        d["CFBundleExecutable"] = new_exe
        with open(plist, "wb") as f:
            plistlib.dump(d, f, fmt=plistlib.FMT_BINARY)
        log("  executable %-16s -> %s" % (old_exe, new_exe))


def prune_signature(app):
    for root, dirs, files in os.walk(app):
        for d in list(dirs):
            if d == "_CodeSignature":
                shutil.rmtree(os.path.join(root, d))
                dirs.remove(d)
                log("  dropped stray _CodeSignature in " + os.path.relpath(root, app))
        for f in files:
            if f == "embedded.mobileprovision":
                os.remove(os.path.join(root, f))
                log("  dropped embedded.mobileprovision")


def package():
    os.makedirs(OUT_DIR, exist_ok=True)
    if os.path.exists(OUT_IPA):
        os.remove(OUT_IPA)
    entries = 0
    with zipfile.ZipFile(OUT_IPA, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, dirs, files in os.walk(WORK):
            dirs.sort()
            for f in sorted(files):
                full = os.path.join(root, f)
                rel = os.path.relpath(full, WORK).replace(os.sep, "/")
                info = zipfile.ZipInfo.from_file(full, rel)
                info.compress_type = zipfile.ZIP_DEFLATED
                # Mach-O binaries need the exec bit; sideload tools re-sign but
                # a correct archive costs nothing.
                if f in ("BitChord", "BitFuse", "BitFuseWidget") or ".framework/" in rel or rel.endswith(".appex/BitFuseWidget"):
                    info.external_attr = (0o100755 << 16)
                else:
                    info.external_attr = (0o100644 << 16)
                info.create_system = 3
                with open(full, "rb") as src, z.open(info, "w") as dst:
                    shutil.copyfileobj(src, dst)
                entries += 1
    log("packaged %s (%d entries, %.1f MB)" % (OUT_IPA, entries, os.path.getsize(OUT_IPA) / 1048576))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    extract()
    app = app_bundle()
    app = rename_bundle(app)
    patch_app_plist(app)
    patch_widget_plist(app)
    log("frameworks:")
    patch_frameworks(app)
    log("executables:")
    rename_executables(app)
    prune_signature(app)
    log("string tables:")
    patch_strings(app)
    master = build_master_icon()
    log("icons:")
    write_icons(app, master)
    add_icon_entries(app)
    master.save(os.path.join(OUT_DIR, "BitFuse-icon-1024.png"), "PNG")
    package()


if __name__ == "__main__":
    main()
