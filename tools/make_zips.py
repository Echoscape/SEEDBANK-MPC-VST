#!/usr/bin/env python3
"""Splits the folder the SDK built into one zip per MPC generation:  python3 tools/make_zips.py [out folder, default releases]"""
import json
import os
import shutil
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "ECHOSCAPE - VST - Seedbank"
BUILD = os.path.join(ROOT, "build", NAME)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "releases")
GENERATIONS = {
    "Gen1": ("arm32", "file64", "MPC Live, Live II, One, One+, X, X SE, Key 61, Key 37 and Force (32-bit)"),
    "Gen2": ("arm64", "file32", "MPC Live III, MPC XL and later 64-bit MPCs"),
}
INSTALL = """ECHOSCAPE Seedbank {version} - MPC standalone, {gen}
============================================================

For: {models}

Needs MPC OS 3.10.1 or later with External Plugin Support turned on:
  Preferences > Enhancements (Beta) > Enable Enhancements and External Plugin Support.

Install
  1. Unzip.
  2. On your MPC's drive, delete the old "{name}" folder
     inside "VST2 Plugins", if there is one.
  3. Copy the new "{name}" folder into "VST2 Plugins"
     (at the top of the internal drive, SD card or USB stick; create the folder if needed).
  4. Restart the MPC, then load Seedbank on a plugin track.

Seedbank starts and stops with the MPC. While the MPC is stopped, hold a pad to hear the idea.
Projects saved with Seedbank 1.0 keep their old setting, which plays all the time:
tap WITH THE MPC on the IDEA page to change that.

The pages
  F1 IDEA     ROLL makes a new idea. See what each part plays, and choose when it plays.
  F2 PARTS    Level, tone, length, octave, mute, keep and new for each part.
  F3 SENDS    Echo and reverb for each part.
  F4 EFFECTS  Effects on everything.
  F5 SETUP    What the pads do, key, feel and the picture on the IDEA page.

ECHOSCAPE - https://www.thumpermusic.us
"""

# The SDK adds a page of its own (MPE settings) to the copy it builds. Ship the skin as mpc/skins/ has it: only parts known to work.
shutil.rmtree(os.path.join(BUILD, "Plugin Skins"))
shutil.copytree(os.path.join(ROOT, "skins"), os.path.join(BUILD, "Plugin Skins"))
os.makedirs(OUT, exist_ok=True)
version = json.load(open(os.path.join(BUILD, "plugin.json")))["version"]
for gen, (arch, drop, models) in GENERATIONS.items():
    path = os.path.join(OUT, "Seedbank-%s-MPC-%s.zip" % (version, gen))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, _, files in os.walk(BUILD):
            for f in sorted(files):
                full = os.path.join(folder, f)
                rel = os.path.join(NAME, os.path.relpath(full, BUILD))
                if f.endswith(".so") and arch not in f:
                    continue
                if rel == os.path.join(NAME, "plugin.json"):
                    info = json.load(open(full))
                    info.pop(drop)
                    z.writestr(rel, json.dumps(info, indent=2))
                else:
                    z.write(full, rel)
        z.writestr("INSTALL.txt", INSTALL.format(version=version, gen=gen, models=models, name=NAME))
    print(path, "%.1f MB" % (os.path.getsize(path) / 1e6))
