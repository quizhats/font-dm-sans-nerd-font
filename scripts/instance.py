#!/usr/bin/env python3
"""Instance DM Sans variable fonts into 18 static named-weight TTFs.

For each source variable TTF, pin opsz to 14 (text optical size) and wght to
each distinct fvar named-instance value, producing one static per weight. Runs
inside a pinned python:3.12-slim image with fonttools installed.
"""
import os
from fontTools import ttLib
from fontTools.varLib.instancer import instantiateVariableFont

SRC_DIR = os.environ.get("SRC_DIR", "src")
BUILD_DIR = os.environ.get("BUILD_DIR", "build/static")

# Text optical size. The font's fvar opsz default is 9 (caption/min); we
# override to 14 as the general-purpose text pin (project decision).
OPSZ_PIN = 14


def weight_locations(font):
    """One location dict per distinct wght named instance, opsz pinned to 14."""
    locs, seen = [], set()
    for inst in font["fvar"].instances:
        wght = inst.coordinates.get("wght")
        if wght is None:
            continue
        key = round(wght)
        if key in seen:
            continue
        seen.add(key)
        locs.append({"opsz": OPSZ_PIN, "wght": wght})
    return locs


def ps_name(font):
    n = font["name"].getDebugName(6)
    return n or font["name"].getDebugName(4) or "DMSans"


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    count = 0
    for src in sorted(os.listdir(SRC_DIR)):
        if not src.endswith(".ttf"):
            continue
        src_path = os.path.join(SRC_DIR, src)
        base = ttLib.TTFont(src_path)
        for loc in weight_locations(base):
            f = ttLib.TTFont(src_path)
            instantiateVariableFont(f, loc, inplace=True, updateFontNames=True)
            out = os.path.join(BUILD_DIR, ps_name(f).replace(" ", "") + ".ttf")
            f.save(out)
            count += 1
            print("wrote", out)
    print(f"instanced {count} statics into {BUILD_DIR}")


if __name__ == "__main__":
    main()
