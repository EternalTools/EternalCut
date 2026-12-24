# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Arquivos de teste gerados com o FFmpeg (nada de midia de verdade no repositorio).

Cada arquivo tem uma "assinatura" para conferir a sincronia de fora, sem confiar nos horarios do proprio arquivo:
um quadro BRANCO no comeco de cada segundo inteiro do video e um BIPE de 10 ms no comeco de cada segundo inteiro do
audio. Depois do corte, o quadro branco e o bipe tem de continuar juntos (diferenca menor que 1 ms).
"""
import os
import shutil
import subprocess
from fractions import Fraction

FFMPEG = os.environ.get("ETERNALCUT_FFMPEG", "ffmpeg")

# o primeiro quadro de cada segundo inteiro fica branco (a condicao vale para um quadro so por segundo)
PISCA = "drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='lt(mod(t\\,1)\\,%.6f)'"
BIPE = "aevalsrc='if(lt(mod(t\\,1)\\,0.010)\\,0.8*sin(2*PI*1000*t)\\,0.05*sin(2*PI*220*t))':s=%d:d=%s"

SRT = """1
00:00:09,500 --> 00:00:13,000
Fala que já está na tela quando o trecho começa

2
00:00:14,000 --> 00:00:15,500
Fala no meio do trecho

3
00:00:17,800 --> 00:00:21,000
Fala que passa do fim
"""

ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 640
PlayResY: 360

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,28,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:10.00,0:00:12.50,Default,,0,0,0,,Duas falas que começam juntas
Dialogue: 0,0:00:10.00,0:00:11.00,Default,,0,0,0,,(esta termina antes do trecho)
Dialogue: 0,0:00:13.20,0:00:14.00,Default,,0,0,0,,No meio
"""

CAPITULOS = """;FFMETADATA1
title=Filme de teste
[CHAPTER]
TIMEBASE=1/1000
START=0
END=8000
title=Abertura
[CHAPTER]
TIMEBASE=1/1000
START=8000
END=16000
title=Cena da música
[CHAPTER]
TIMEBASE=1/1000
START=16000
END=40000
title=Final
"""


def ffmpeg(*args):
    cmd = [FFMPEG, "-hide_banner", "-v", "error", "-nostdin", "-y"] + [str(a) for a in args]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError("ffmpeg falhou:\n%s\n%s" % (" ".join(cmd), p.stderr.decode("utf-8", "replace")))


def tem_encoder(nome):
    p = subprocess.run([FFMPEG, "-hide_banner", "-encoders"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return (" %s " % nome) in p.stdout.decode("utf-8", "replace")


def _video(dur, tam="640x360", fps="24000/1001"):
    quadro = 1.0 / float(Fraction(fps))
    return ["-f", "lavfi", "-i", "testsrc2=size=%s:rate=%s:duration=%s,%s" % (tam, fps, dur, PISCA % (quadro - 1e-4))]


def _audio(dur, sr=48000):
    return ["-f", "lavfi", "-i", BIPE % (sr, dur)]


def gerar(pasta, so=None):
    """Gera os arquivos de teste em `pasta` (uma vez so; os que ja existem sao reaproveitados)."""
    os.makedirs(pasta, exist_ok=True)
    arqs = {}

    def fazer(nome, fn):
        caminho = os.path.join(pasta, nome)
        if so is not None and nome not in so:
            return
        if not os.path.isfile(caminho):
            tmp = caminho + ".tmp.mkv" if caminho.endswith(".mkv") else caminho + ".tmp" + os.path.splitext(caminho)[1]
            fn(tmp)
            os.replace(tmp, caminho)
        arqs[nome] = caminho

    srt = os.path.join(pasta, "falas.srt")
    ass = os.path.join(pasta, "falas.ass")
    cap = os.path.join(pasta, "capitulos.txt")
    with open(srt, "w", encoding="utf-8") as f:
        f.write(SRT)
    with open(ass, "w", encoding="utf-8") as f:
        f.write(ASS)
    with open(cap, "w", encoding="utf-8") as f:
        f.write(CAPITULOS)
    fonte = os.path.join(pasta, "fonte.ttf")
    with open(fonte, "wb") as f:
        f.write(b"\x00\x01\x00\x00" + b"fonte de teste " * 64)

    # 1) H.264 com quadros B em piramide e GOP ABERTO (o caso mais dificil), varias faixas, capitulos e anexo.
    def h264_aberto(saida):
        ffmpeg(*_video(40), *_audio(40), *_audio(40), *_audio(40), "-i", srt, "-i", ass, "-f", "ffmetadata",
               "-i", cap, "-map", 0, "-map", 1, "-map", 2, "-map", 3, "-map", 4, "-map", 5, "-map_chapters", 6,
               "-c:v", "libx264", "-preset", "veryfast",
               "-x264-params", "bframes=3:b-pyramid=normal:keyint=48:min-keyint=48:open-gop=1:scenecut=0",
               "-c:a:0", "ac3", "-b:a:0", "192k", "-c:a:1", "aac", "-b:a:1", "128k", "-c:a:2", "flac",
               "-c:s:0", "srt", "-c:s:1", "ass",
               "-attach", fonte, "-metadata:s:t", "mimetype=application/x-truetype-font",
               "-metadata:s:a:0", "language=por", "-metadata:s:a:0", "title=Dublagem",
               "-metadata:s:a:1", "language=eng", "-metadata:s:a:2", "language=eng", "-metadata:s:a:2",
               "title=Comentário", "-disposition:a:2", "comment", "-metadata:s:s:0", "language=por",
               "-disposition:s:0", "default", "-metadata:s:v", "BPS=99999", "-metadata:s:v",
               "NUMBER_OF_FRAMES=123", saida)

    # 2) H.264 com GOP fechado (IDR a cada 2 s) e audio PCM (sem pre-roll).
    def h264_fechado(saida):
        ffmpeg(*_video(30), *_audio(30), "-map", 0, "-map", 1, "-c:v", "libx264", "-preset", "veryfast",
               "-x264-params", "bframes=2:keyint=48:min-keyint=48:scenecut=0", "-c:a", "pcm_s16le", saida)

    # 3) MPEG-2 entrelacado (como DVD), GOP aberto de 15 quadros, AC3.
    def mpeg2_dvd(saida):
        ffmpeg(*_video(30, "720x480", "30000/1001"), *_audio(30), "-map", 0, "-map", 1, "-c:v", "mpeg2video",
               "-b:v", "6M", "-g", 15, "-bf", 2, "-vf", "setfield=tff", "-flags", "+ilme+ildct", "-aspect", "4:3",
               "-c:a", "ac3", "-b:a", "192k", saida)

    # 4) HEVC (x265 tem GOP aberto por padrao: quadros CRA) com E-AC3.
    def hevc(saida):
        ffmpeg(*_video(30, "640x360", "24"), *_audio(30), "-map", 0, "-map", 1, "-c:v", "libx265", "-preset",
               "ultrafast", "-x265-params", "keyint=48:min-keyint=48:bframes=4:open-gop=1:scenecut=0:log-level=0",
               "-c:a", "eac3", "-b:a", "192k", saida)

    # 5) Captura de VHS: FFV1 (todo quadro e completo) e PCM 24 bits. O corte e exato em qualquer quadro.
    def vhs_ffv1(saida):
        ffmpeg(*_video(20, "720x480", "30000/1001"), *_audio(20), "-map", 0, "-map", 1, "-c:v", "ffv1",
               "-level", 3, "-g", 1, "-c:a", "pcm_s24le", saida)

    # 6) GOP longo (10 s), como muitos videos da internet: o quadro-chave fica longe.
    def gop_longo(saida):
        ffmpeg(*_video(70), *_audio(70), "-map", 0, "-map", 1, "-c:v", "libx264", "-preset", "ultrafast",
               "-x264-params", "keyint=240:min-keyint=240:scenecut=0:bframes=3", "-c:a", "aac", saida)

    # 7) Audios variados (Opus, MP3, DTS, TrueHD) num MKV.
    def audios(saida):
        extra = []
        mapas = ["-map", 0, "-map", 1, "-map", 2, "-map", 3]
        cods = ["-c:a:0", "libopus", "-b:a:0", "96k", "-c:a:1", "libmp3lame", "-b:a:1", "192k",
                "-c:a:2", "dca", "-strict", "-2"]
        if tem_encoder("truehd"):
            extra = _audio(20)
            mapas += ["-map", 4]
            cods += ["-c:a:3", "truehd"]
        ffmpeg(*_video(20), *_audio(20), *_audio(20), *_audio(20), *extra, *mapas, "-c:v", "libx264",
               "-preset", "ultrafast", "-x264-params", "keyint=24:bframes=2", *cods, saida)

    # 8) MP4 (horarios em 1/12288 e 1/48000, nao em milissegundos).
    def mp4(saida):
        ffmpeg(*_video(20), *_audio(20), "-map", 0, "-map", 1, "-c:v", "libx264", "-preset", "ultrafast",
               "-x264-params", "keyint=48:bframes=2", "-c:a", "aac", "-video_track_timescale", 12288, saida)

    # 9) "HDR": HEVC 10 bits marcado como PQ/BT.2020 (como um UHD), para o MP4 do celular converter para SDR.
    def hdr(saida):
        ffmpeg(*_video(12, "1280x720", "24000/1001"), *_audio(12), "-map", 0, "-map", 1, "-vf", "format=yuv420p10le",
               "-c:v", "libx265", "-preset", "ultrafast",
               "-x265-params", "log-level=0:keyint=24:colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc",
               "-color_primaries", "bt2020", "-color_trc", "smpte2084", "-colorspace", "bt2020nc",
               "-c:a", "ac3", saida)

    # 10) Filme 2,39:1 com barras pretas em cima e embaixo (1280x720, imagem de 1280x536).
    def barras(saida):
        quadro = 1.0 / float(Fraction("24000/1001"))
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=1280x536:rate=24000/1001:duration=12,%s,pad=1280:720:0:92:black"
               % (PISCA % (quadro - 1e-4)), *_audio(12), "-map", 0, "-map", 1, "-c:v", "libx264", "-preset",
               "ultrafast", "-x264-params", "keyint=48:bframes=2", "-c:a", "eac3", saida)

    fazer("h264_aberto.mkv", h264_aberto)
    fazer("h264_fechado.mkv", h264_fechado)
    fazer("mpeg2_dvd.mkv", mpeg2_dvd)
    if tem_encoder("libx265"):
        fazer("hevc.mkv", hevc)
    fazer("vhs_ffv1.mkv", vhs_ffv1)
    fazer("gop_longo.mkv", gop_longo)
    fazer("audios.mkv", audios)
    fazer("filme.mp4", mp4)
    if tem_encoder("libx265"):
        fazer("hdr.mkv", hdr)
    fazer("barras.mkv", barras)
    return arqs


if __name__ == "__main__":
    import sys
    pasta = sys.argv[1] if len(sys.argv) > 1 else "midia_teste"
    for k, v in gerar(pasta).items():
        print(k, v)
    if shutil.which("ffprobe"):
        print("ok")
