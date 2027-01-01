# Seedbank

**A one-button generative synth for Akai MPC standalone. ROLL invents a genre-shaped idea (key, chords, lead, chords, bass, texture, drums and FX) that starts and stops with the MPC.**

![Seedbank](images/idea.png)

## Download

### Seedbank 1.1.0 for the MPC, 1.0.0 for Windows

| File | For |
|---|---|
| [Seedbank-1.1.0-MPC-Gen1.zip](releases/Seedbank-1.1.0-MPC-Gen1.zip) | MPC standalone, 32-bit models (Live, Live II, One, X, Key 61, Force) |
| [Seedbank-1.1.0-MPC-Gen2.zip](releases/Seedbank-1.1.0-MPC-Gen2.zip) | MPC standalone, 64-bit models (Live 3, One gen2 and newer) |
| [Seedbank-1.0.0-Windows-VST3.zip](releases/Seedbank-1.0.0-Windows-VST3.zip) | Windows 64-bit DAWs, VST3 |
| [Seedbank-1.0.0-Windows-CLAP.zip](releases/Seedbank-1.0.0-Windows-CLAP.zip) | Windows 64-bit DAWs, CLAP |

Each zip has an INSTALL.txt. Not sure which MPC zip you need? Install from the ECHOSCAPE Plugin Store, which works on every model.
The Windows versions open the plugin's own MPC touch-screen skin in their window (75% to 200% size): drag knobs (Shift for fine moves), double-click to reset, right-click a stepped control for its list of values.

## Demos

Offline renders, 8 bars each: [Hyperpop](demos/Seedbank-demo-Hyperpop.mp3) · [Future Bass](demos/Seedbank-demo-Future-Bass.mp3) · [Slushwave](demos/Seedbank-demo-Slushwave.mp3)

## New in 1.1.0

- Starts and stops with the MPC. Before, a new Seedbank played by itself as soon as it was loaded.
- While the MPC is stopped, hold a pad to hear the idea.
- New pages: every box and knob has its name on it, and the writing is bigger.
- The IDEA page shows the notes each part plays, and a beat bar that shows whether it is playing.
- One tap on PREVIOUS, NEXT, NEW NOTES or NEW counts once.
- Projects made with 1.0 open with the same sound and settings. That includes playing all the time: tap WITH THE MPC to change it.

## Screenshots

![The five parts](images/parts.png)

![Sends](images/sends.png)

![Effects](images/effects.png)

![Setup](images/setup.png)

## Details

A one-button generative synth for the Akai MPC. Press **ROLL** and Seedbank makes up a whole musical
idea from a random seed:

- a key and scale
- a chord progression
- up to five parts: lead, chords, bass, texture and drums
- for each part, one of ten synth engines plus a pattern
- FX that suit the genre

The idea plays in time with the MPC. Hold a pad to move it to another key. The IDEA page shows the
notes of each part.

It's inspired by one-button random synths like the RND (Cyma Forma / Bambounou). Seedbank uses
none of their code, firmware or sounds: every engine, pattern and visual is original.

## Genres

Hyperpop · Botanica · RnB · Nu Disco · Future Bass · Trap · Digicore · Synthwave · Slushwave ·
Nuwave · Future RnB · **Any** (picks a genre at random on each roll)

Each genre shapes:
- **Harmony:** which scales, progressions and chord extensions (7ths, 9ths) it uses, and how long
  each chord lasts.
- **Engines:** which engines each part tends to get.
- **Patterns:**
  - Lead: arp, melody, chip arp or delayed plucks.
  - Chords: pad, stabs, offbeat, chops or strum.
  - Bass: roots, octaves, 808 slides, acid, funk or pulse.
  - Texture: echo plucks, sparkle, vox chops, drone or counter-melody.
- **Drums:** the drum style.
- **FX ranges:** delay, reverb, chorus, crush, pump, wobble, drive, lofi and swing.

**Engines:** Analog, FM, Acid, Noise, Vox (formant), Pluck (Karplus-Strong), SuperSaw, Additive,
Chip (pulse, 4-bit volume steps) and 808.

## Playing it

| Control | What it does |
| --- | --- |
| **ROLL** | Makes a new idea. Kept parts stay. |
| **PREVIOUS / NEXT** | Steps through the last 64 rolls. |
| **NEW NOTES** | Rewrites the patterns of one or two parts that aren't kept. The sounds stay. |
| **KEEP / NEW** (PARTS page) | KEEP holds on to a part through rolls. NEW re-rolls only that part. |
| **KEEP KEY** | Keeps the key and progression when you roll. |
| **Pads** | The pad you hold sets the key; the chords and every part follow. SETUP decides if the key stays after you let go. |
| **WHEN DOES IT PLAY?** | **With the MPC** (the default): starts and stops with the MPC; while it is stopped, hold a pad to listen. **Pad hold**: plays while you hold a pad. **All the time**: never stops. |
| **HOW BUSY** | Thins out the patterns below 50%. Above 50% it adds ghost notes. |
| **GENRE** | Changing it rolls a new idea in that genre. Each built-in program is a genre preset. |
| **Picture** (SETUP page) | Parts Map, or one of the pixel pictures: Life, Rain, Bars, Tunnel, Roll, Scope, Dust, Steps. |

Every roll sets:
- the FX (delay, reverb, chorus, crush, pump, wobble, drive, lofi)
- each part's echo and space sends
- the swing

It also puts Tone, Length and Octave back in the middle. Your part levels are left alone.

A project remembers its idea as seeds, so it plays the same idea when you reopen it. To keep
several ideas, save each one as a program.

## Pages

| Key | Page | What's on it |
| --- | --- | --- |
| F1 | IDEA | The idea and its notes, ROLL, previous/next, new notes, keep key, genre, when it plays |
| F2 | PARTS | For each part: level, tone, length, octave, mute, keep, new |
| F3 | SENDS | Echo and reverb for each part |
| F4 | EFFECTS | Echo, reverb, chorus, drive, crush, lofi, wobble, pump, volume |
| F5 | SETUP | Pads, key, feel, picture |

## Honest notes

- It assumes 4/4. Ideas loop over 2–8 bars.
- **CPU:** on a desktop it uses about 1.5–2.7% of one core with all five parts and the FX running.
  Pads made of 6 voices of FM or SuperSaw are the heaviest. On the MPC, expect several times
  that. Mute parts you don't need.
- **Levels:** each new idea is loudness-matched part by part. Seedbank renders each part silently
  for a moment to measure it, so ROLL takes a fraction of a second.
- **Pixel pictures:** each pixel is a read-only parameter (384 of them). The Parts Map only changes with the idea.
- **Test host warnings:** the SDK's host test warns that sound continues after all-notes-off.
  That's expected when it plays all the time, because the pattern keeps playing; voices are released, and
  any held pad keys are cleared unless Latch is on. It also warns that the saved state changes
  between saves; that's because the pixel pictures keep moving.

## Requirements

- MPC OS 3.10.1 or newer.
- On the MPC, go to **Preferences → Enhancements (Beta)** and turn on **Enable Enhancements** and
  **External Plugin Support**.
- Seedbank is an instrument, so it does not run on the MPC Sample.

## Building from source

These are plugins for Akai's MPC plugin builder SDK.

1. Copy this repository's contents into `plugins/Seedbank/` inside the SDK.
2. Build with `python3 tools/build.py "plugins/Seedbank"`.
3. Package with `python3 plugins/Seedbank/tools/make_zips.py`.

The skin is generated by `tools/make_skin.py`, and `tools/preview.py` draws the pages in
`images/`. `tools/render.cpp` is a desktop harness for offline renders, and `tests/transport_test.cpp` checks
a finished build: when it plays, what one tap does, and that 1.0 projects still open. Needs SDK 1.2.

## About

Made by **ECHOSCAPE**: [thumpermusic.us](https://www.thumpermusic.us/)

Seedbank is inspired by one-button random synths such as the RND by Cyma Forma and Bambounou. It contains none of their code, firmware or sounds, and it isn't affiliated with or endorsed by them. Akai and MPC are trademarks of inMusic Brands. Seedbank is an independent plugin and isn't affiliated with or endorsed by inMusic.

## Support ECHOSCAPE

If you enjoy this, you can support ECHOSCAPE and find more music and plugins here:

- **Bandcamp:** [thumper1.bandcamp.com](https://thumper1.bandcamp.com/)
- **Ko-fi:** [ko-fi.com/jamiestarrmusic](https://ko-fi.com/jamiestarrmusic)
