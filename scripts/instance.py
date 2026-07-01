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


def weight_values(font):
    """Distinct wght values, one per fvar named instance (9 per file)."""
    vals, seen = [], set()
    for inst in font["fvar"].instances:
        wght = inst.coordinates.get("wght")
        if wght is None:
            continue
        key = round(wght)
        if key in seen:
            continue
        seen.add(key)
        vals.append(wght)
    return vals


def ps_name(font):
    n = font["name"].getDebugName(6)
    return n or font["name"].getDebugName(4) or "DMSans"


def strip_opsz_from_stat(font):
    """Drop the opsz AxisValues from STAT.

    DM Sans's STAT names every optical size (9pt, 14pt, ...) with non-elided
    AxisValue records. If they survive, fontTools' updateFontNames stamps the
    pinned opsz (e.g. "14pt") into the family/subfamily and the patcher then
    emits "DM Sans 14pt Nerd Font". Removing them keeps the family "DM Sans".
    """
    if "STAT" not in font:
        return
    stat = font["STAT"].table
    opsz_idx = {i for i, a in enumerate(stat.DesignAxisRecord.Axis)
                if a.AxisTag == "opsz"}
    if not opsz_idx or not stat.AxisValueArray:
        return
    kept = []
    for av in stat.AxisValueArray.AxisValue:
        if av.Format == 4:
            if {r.AxisIndex for r in av.AxisValueRecord} & opsz_idx:
                continue
        elif av.AxisIndex in opsz_idx:
            continue
        kept.append(av)
    stat.AxisValueArray.AxisValue = kept
    stat.AxisValueCount = len(kept)


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    count = 0
    for src in sorted(os.listdir(SRC_DIR)):
        if not src.endswith(".ttf"):
            continue
        src_path = os.path.join(SRC_DIR, src)
        base = ttLib.TTFont(src_path)
        for wght in weight_values(base):
            f = ttLib.TTFont(src_path)
            # Remove the opsz optical-size names first, then instance both axes
            # with name updates: the name is built from wght alone, yielding a
            # clean "DM Sans <weight>" family with no "14pt" token.
            strip_opsz_from_stat(f)
            instantiateVariableFont(
                f, {"opsz": OPSZ_PIN, "wght": wght},
                inplace=True, updateFontNames=True,
            )
            out = os.path.join(BUILD_DIR, ps_name(f).replace(" ", "") + ".ttf")
            f.save(out)
            count += 1
            print("wrote", out)
    print(f"instanced {count} statics into {BUILD_DIR}")


if __name__ == "__main__":
    main()
