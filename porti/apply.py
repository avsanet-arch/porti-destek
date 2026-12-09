#!/usr/bin/env python3
"""Porti Destek: RustDesk kaynak kodunu Porti Destek icin ozellestirir.

Kullanim (depo kokunde):  python3 porti/apply.py destek|teknisyen

destek    -> sadece destek alir (gelen baglanti), baska yere baglanamaz
teknisyen -> hem destek alir hem verir
"""
import pathlib
import shutil
import sys

SERVER = "portisoft.com"
PUB_KEY = "QDZkcfJ1IYj9K32LyUgIF6yHJeNBIpXn2uPPz2ye8Ok="
APP_NAME = "PortiDestek"  # yalnizca harf/rakam/tire olmali (RustDesk kurali)

ROOT = pathlib.Path(__file__).resolve().parent.parent


def sub(rel, old, new):
    p = ROOT / rel
    with open(p, encoding="utf-8", newline="") as f:
        s = f.read()
    if "\r\n" in s:  # Windows'ta git CRLF ile cikarabilir
        old = old.replace("\n", "\r\n")
        new = new.replace("\n", "\r\n")
    if old not in s:
        sys.exit(f"[porti] HATA: {rel} icinde bulunamadi: {old[:80]!r}")
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s.replace(old, new, 1))
    print(f"[porti] {rel}: degistirildi")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("destek", "teknisyen"):
        sys.exit(__doc__)
    variant = sys.argv[1]

    # 1) Sunucu adresi ve anahtar (hbb_common)
    sub("libs/hbb_common/src/config.rs",
        'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
        f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{SERVER}"];')
    sub("libs/hbb_common/src/config.rs",
        'pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
        f'pub const RS_PUB_KEY: &str = "{PUB_KEY}";')

    # 2) Uygulama adi ve "sadece gelen baglanti" ayari: ozel istemci yukleyicisinin basinda
    hard = ""
    if variant == "destek":
        hard = ('    config::HARD_SETTINGS.write().unwrap()'
                '.insert("conn-type".to_owned(), "incoming".to_owned());\n')
    sub("src/common.rs",
        "pub fn load_custom_client() {\n",
        "pub fn load_custom_client() {\n"
        f'    *config::APP_NAME.write().unwrap() = "{APP_NAME}".to_owned();\n'
        + hard)

    # 3) Windows dosya bilgileri
    rc = "flutter/windows/runner/Runner.rc"
    sub(rc, '"RustDesk Remote Desktop"', '"Porti Destek"' if variant == "destek" else '"Porti Destek Teknisyen"')
    sub(rc, 'VALUE "ProductName", "RustDesk"', 'VALUE "ProductName", "Porti Destek"')
    # tek dosya paketleyicinin (asil indirilen exe) dosya bilgileri
    desc = "Porti Destek" if variant == "destek" else "Porti Destek Teknisyen"
    pc = "libs/portable/Cargo.toml"
    sub(pc, 'description = "RustDesk Remote Desktop"', f'description = "{desc}"')
    sub(pc, 'ProductName = "RustDesk"', 'ProductName = "Porti Destek"')
    sub(pc, 'OriginalFilename = "rustdesk.exe"', 'OriginalFilename = "PortiDestek.exe"')
    sub(pc, 'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{desc}"')

    # 4) Simgeler (porti/out icinde make_icons.sh ile uretilir)
    out = ROOT / "porti" / "out"
    copies = {
        "icon.ico": ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico"],
        "tray-icon.ico": ["res/tray-icon.ico"],
        "icon-256.png": ["res/icon.png", "res/128x128@2x.png", "flutter/assets/icon.png"],
        "icon-128.png": ["res/128x128.png"],
        "icon-64.png": ["res/64x64.png"],
        "icon-32.png": ["res/32x32.png"],
    }
    for src, dests in copies.items():
        f = out / src
        if not f.exists():
            sys.exit(f"[porti] HATA: simge yok: {f} (once make_icons.sh calistirin)")
        for d in dests:
            shutil.copyfile(f, ROOT / d)
            print(f"[porti] simge: {d}")
    shutil.copyfile(ROOT / "porti" / "logo.svg", ROOT / "flutter/assets/icon.svg")
    print(f"[porti] tamam: {variant}")


if __name__ == "__main__":
    main()
