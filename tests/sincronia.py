# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Mede a sincronia de um arquivo de teste "de fora", decodificando a imagem e o som como um player faria:
o quadro branco (comeco de cada segundo no video original) e o bipe (comeco de cada segundo no audio original).
Usado para provar que o trecho cortado tem a MESMA sincronia do filme.
"""
import json
import os
import subprocess

import numpy as np

FFMPEG = os.environ.get("ETERNALCUT_FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("ETERNALCUT_FFPROBE", "ffprobe")


def quadros_brancos(caminho, idx=0):
    """Horarios (s, como o arquivo diz) dos quadros brancos (brilho medio alto)."""
    # dentro de '...' no filtro: barras normais, ':' escapado com UMA barra (C\:/...) e apostrofo fechando as aspas
    esc = caminho.replace("\\", "/").replace(":", "\\:").replace("'", "'\\''")
    cmd = [FFPROBE, "-v", "error", "-f", "lavfi", "-i", "movie='%s':si=%d,signalstats" % (esc, idx),
           "-show_entries", "frame=pts_time,best_effort_timestamp_time:frame_tags=lavfi.signalstats.YAVG",
           "-of", "json"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace"))
    j = json.loads(p.stdout.decode("utf-8", "replace"))
    tempos = []
    for fr in j.get("frames", []):
        y = float((fr.get("tags") or {}).get("lavfi.signalstats.YAVG", 0))
        t = fr.get("pts_time", fr.get("best_effort_timestamp_time"))
        if y > 200 and t is not None:
            tempos.append(float(t))
    return tempos


def bipes(caminho, pos=0, sr=48000):
    """Horarios (s) do inicio de cada bipe da faixa de audio `pos` (amostra 0 = tempo 0 do arquivo)."""
    cmd = [FFMPEG, "-hide_banner", "-v", "error", "-nostdin", "-copyts", "-i", caminho, "-map", "0:a:%d" % pos,
           "-af", "aresample=async=1:first_pts=0", "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace"))
    x = np.abs(np.frombuffer(p.stdout, dtype="<f4"))
    alto = x > 0.4
    tempos, ultimo = [], -10 * sr
    for i in np.flatnonzero(alto):
        if i - ultimo > sr // 2:
            tempos.append(i / sr)
        ultimo = i
    return tempos


def desvios(caminho, idx_video=0, pos_audio=0):
    """Para cada quadro branco, a distancia (ms) ate o bipe mais perto: deve ser ~0 num arquivo sincronizado."""
    qs = quadros_brancos(caminho, idx_video)
    bs = bipes(caminho, pos_audio)
    saida = []
    for q in qs:
        if not bs:
            break
        b = min(bs, key=lambda x: abs(x - q))
        if abs(b - q) < 0.4:
            saida.append((q, (b - q) * 1000.0))
    return saida
