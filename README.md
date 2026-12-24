<p align="center">
  <img src="icone.png" alt="EternalCut" width="128">
</p>

# EternalCut

> Save **movie clips** (MKV) **with zero quality loss**: video, audio and subtitle packets are copied byte for byte, and the result is **verified packet by packet** after writing. Made to be used before [EternalDub](https://github.com/EternalTools/EternalDub). Also saves **MP4**: lossless (video copied) or **ready for phone editing** (H.264, frame-exact cut, HDR converted, verified).

**⬇️ The easiest way:** download **[EternalTools-Instalador.exe](https://github.com/EternalTools/EternalTools/releases/latest/download/EternalTools-Instalador.exe)**, open it and click **Install** on EternalCut. It takes care of FFmpeg and updates, with no Python needed. If Windows warns you, click **More info ▸ Run anyway**. [About EternalTools](https://github.com/EternalTools/EternalTools).

🇧🇷 **[Leia em português](README.pt-BR.md)** · The interface is available in English and Portuguese (**Options**).

<!-- imagens -->
<p align="center">
  <img src="docs/en/demo.gif" alt="EternalCut saves the Moon scene without re-encoding" width="760">
</p>

<p align="center">
  <a href="docs/en/trecho.png"><img src="docs/en/trecho.png" alt="The chosen clip" title="The chosen clip" width="380"></a>
  <a href="docs/en/salvo.png"><img src="docs/en/salvo.png" alt="Saved and verified" title="Saved and verified" width="380"></a>
</p>

<sub>In the pictures: <i>A Trip to the Moon</i> (Georges Méliès, 1902), Brazilian music recorded between 1902 and 1914 (Internet Archive) and LibriVox narrations, all in the public domain.</sub>
<!-- /imagens -->

---

## Why?

[EternalDub](https://github.com/EternalTools/EternalDub) puts good audio (a dub, or a song from a digitized record) on good video. Often only **one scene** matters — a song that appears in a movie, for example. EternalCut extracts that scene without re-encoding anything, with audio/video sync intact, so EternalDub can then add the good audio to it.

Existing "lossless" cutters (such as LosslessCut) also copy without re-encoding. EternalCut aims for more **precision** and **transparency**: before writing, it shows exactly where the cut will land and why, picks every packet explicitly, and proves afterwards that nothing changed.

---

## Features

- **Truly lossless.** Nothing is re-encoded. Every packet of the new file is compared to the movie's (MD5 of the payload, size and timestamp). If anything differs, the file is not delivered.
- **Images verified.** The first and last frames are decoded from both files and compared: the clip's picture must be identical to the movie's.
- **Sync intact.** All tracks are shifted by the same whole-millisecond amount (nothing is rounded). Audio starts on a packet whose stored timestamp is exact (see *How it works*).
- **Frame-exact cut (1.7, the default).** The MKV starts and ends **exactly** on the marked frames: only the frames from the marked start to the first keyframe (and the few at the end that depend on a later frame) are re-encoded at the format's **maximum quality** (MPEG-2 q 1, ~50 dB; H.264 qp 1); everything else is copied byte for byte and verified. Works for MPEG-2 (DVD, VOB, TV recordings) and H.264 without B-frames; other video (HEVC, AV1, H.264 with B-frames) falls back to the previous keyframe without re-encoding, with a notice.
- **Or no re-encoding at all.** In the keyframe modes video can only start on a **keyframe**: EternalCut shows it and how many extra frames come along, and lets you choose the **previous** or the **next** one. These modes carry subtitles, chapters and attachments.
- **Nothing broken at either end.** In an "open GOP", the B-frames right after the keyframe depend on a frame that was left out: they are dropped (they display before the keyframe anyway). At the end, every packet the last frames need is kept, without skipping a frame.
- **Intra-only video is exact.** VHS captures in FFV1, HuffYUV, MJPEG, ProRes, DV...: the cut starts and ends exactly on the marked frame.
- **Pick by waveform, time or picture.** Waveform of the whole movie (zooms down to single frames), the exact frame at the blue line, playback with the picture following, and millisecond time fields. Everything snaps to the right frame.
- **All tracks, same flags.** Video, all audio tracks, subtitles (SRT, ASS, PGS...), attachments (fonts) and the chapters inside the clip, with the movie's language, title and flags. A subtitle line already on screen when the clip starts appears from the first frame.
- **Lossless MP4.** Same packet-level cut written as MP4: H.264/HEVC/AV1 video copied byte for byte (HEVC tagged `hvc1`) and verified like the MKV. The audio track you are listening to goes along: copied if AAC/MP3, otherwise converted to AAC 256 kb/s, trimmed at the exact sample of the first frame and verified against the movie's audio (GCC-PHAT, max 1 ms).
- **MP4 for phone editing.** Re-encoded to H.264 (CRF 18) + AAC, **starting and ending on the exact marked frame** (no keyframe needed). HDR is tone-mapped to SDR, interlaced video is deinterlaced to one frame per field, square pixels (4:3 DVD becomes 640×480), optional black-bar removal, one keyframe per second, faststart. Verified after writing: full decode, frame count, first/last frames compared to the movie through the same filter chain (shift −3..+3 must be 0), audio sync measured.
- **Fast on huge files.** The MKV index (Cues) is read directly: keyframes of the whole movie appear instantly and the cut reads from the right keyframe instead of 30 s before. The waveform is read in chunks, **where you are looking first**, all audio tracks in one pass, and cached chunk by chunk. HDR previews are tone-mapped; previews can use GPU decoding.
- **Remove commercials from TV recordings (1.2).** *Propagandas* tab: one pass over the recording finds the commercial breaks by synchronization (EternalDub's techniques): chains of 15/30/45/60 s spots (picture cuts with silence at those exact distances), the same spot airing again later (audio fingerprint) and lone segments much brighter than the show. Every boundary is snapped to the **exact frame** and, for interlaced TV, the **exact field**. Review in the list and on the waveform (red = removed), adjust if needed, and save the whole show as MKV: MPEG-2 video **copied byte for byte** between keyframes, only the few frames at each joint (≤ ~0.5 s) re-encoded at maximum quality (~50 dB), audio copied packet by packet with the original sync; everything verified after writing.
- **Show only (1.6).** An option in the Propagandas tab also removes what is not the show: end-of-broadcast news, channel idents, sponsor cards, "THE END", mid-show news flashes, each typed in the list; the show-side boundary lands on the exact black/still frame between program and wrapper, and credits over the audience stay. MKV input (e.g. an already saved "sem propagandas" file) now saves correctly.
- **Properly interleaved output (1.5).** Show audio is prepared beforehand with its final timestamps, and muxing goes through two chained FFmpeg processes (raw video → Matroska → final mux with the audio). With FFmpeg 7+ a single process could write all audio after the video (silent in VLC/Kodi). Verification now fails the file if audio and video are more than 5 s apart in file order.
- **Several clips at once**, each to its own file and format.
- **No Python needed** with the standalone Windows build.

## Requirements

FFmpeg 6 or newer, which EternalTools installs for you (`ffmpeg` and `ffprobe`, the same as EternalDub: in PATH — `winget install Gyan.FFmpeg` — or next to `EternalCut.exe`). To run from source: Python 3.10+, `numpy`, `PySide6` (`Iniciar_EternalCut.bat` installs them).

## How it works

- **Packet-level plan.** `ffprobe` lists the packets around the clip (with each packet's MD5). Video starts at the chosen keyframe K and keeps the contiguous decode-order run from K, minus packets that display before K (open GOP leading pictures); the end extends to the last packet the final frames depend on and closes the display sequence (no skipped frames).
- **Audio** keeps the packets that play during the picture plus one before it (decoder warm-up; not needed for PCM/FLAC). For tracks that mark dependencies (TrueHD) the start moves back to an independent packet.
- **Exact audio timestamps.** MKV stores milliseconds, but an AAC packet lasts 21.333 ms, so timestamps are rounded and players anchor the audio on the **first** packet's timestamp. EternalCut fits the true timeline (all packets have the same sample count) and starts on a packet whose stored timestamp is exact, avoiding up to 0.5 ms of offset.
- **The copy.** FFmpeg copies (`-c copy`) with `-copyts` and a per-track packet filter (`noise=drop=...`) that drops everything outside the computed timestamp ranges; `setts` only re-times subtitle lines already on screen. All tracks share one `-output_ts_offset` in whole milliseconds. `-ss` only seeks near the clip, so the result does not depend on how a given FFmpeg version interprets `-ss`/`-to`.
- **Verification.** (1) Every packet must be identical (MD5, size) and at the movie's timestamp minus the common offset. (2) Frames from the first and last 2 seconds are decoded from both files and compared.

Tests generate files with FFmpeg (open-GOP H.264 with pyramid B-frames, closed GOP, interlaced MPEG-2, HEVC, FFV1, 10 s GOP, MP4; AC3, E-AC3, AAC, FLAC, PCM, Opus, MP3, DTS, TrueHD; SRT/ASS; chapters, attachments). Each has a **white frame and a beep at the start of every second**; after cutting, their distance is measured by decoding like a player and must match the movie's within 0.05 ms beyond the (computed) MKV rounding. They run by themselves on Linux and Windows (GitHub Actions) on every push; before the first release they were run on Linux with FFmpeg 6.1 and 7.0.

## Limitations

Frame-exact mode (1.7) is MKV-only, for MPEG-2 and H.264 without B-frames; the re-encoded edge frames are maximum quality (~50 dB) but not bit-identical, and the file carries video and audio only (no subtitles, chapters or attachments). Elsewhere (HEVC, AV1, H.264 with B-frames, lossless MP4) video starts on a keyframe; the phone MP4 is re-encoded and frame-exact, but therefore not lossless. MP4 output carries a single audio track and no subtitles. MKV written by FFmpeg stores milliseconds: from MP4/TS sources each packet may move by up to 0.5 ms. Bitmap subtitles other than PGS that are already on screen when the clip starts are not carried over.

## Transparency

The code was written with AI assistance (Claude, by Anthropic). The project was conceived and directed by the author. Reviews from experienced developers are very welcome.

## License

[MIT](LICENSE). EternalCut runs FFmpeg as an external program and uses PySide6 and NumPy as libraries; none of them is included here, and each keeps its own license.
