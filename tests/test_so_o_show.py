# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Testes do EternalCut 1.6: "Só o show" (tirar o que nao e o show, alem das propagandas).

A "gravacao" (um MKV, como o que o proprio EternalCut grava "sem propagandas") e gerada pelo FFmpeg:
  show 60 s (escuro, mexendo, musica) + um still claro de 25 s COM musica no meio do show (uma luz de palco:
  nao pode sair) + show 60 s + tela preta 1,5 s + vinheta parada em silencio 6 s + cartao branco com locutor
  15 s + cartao creme com locutor 7 s + "jornal" (estudio parado, cinza, com locutor) 30 s.
Tem de sair, no quadro exato, tudo a partir do 1o quadro preto; nada do show (nem a luz de palco) sai; cada
pedaco ganha um tipo; e o arquivo gravado fica so com os quadros do show.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from fractions import Fraction

import numpy as np

import EternalCut_core as c
import EternalCut_anuncios as A

FERR = c.Ferramentas(ffmpeg=os.environ.get("ETERNALCUT_FFMPEG", "ffmpeg"),
                     ffprobe=os.environ.get("ETERNALCUT_FFPROBE", "ffprobe"))
TEM_FFMPEG = c.ffmpeg_ok(FERR)
FPS = Fraction(30000, 1001)
PLANO = [("show", 1800), ("palco", 750), ("show", 1800), ("preto", 45), ("vinheta", 180), ("cartao", 450),
         ("cartao2", 210), ("jornal", 900)]
N_SHOW = sum(n for k, n in PLANO[:3])          # quadros que ficam (o show, com a luz de palco)
N_PALCO = 750
PASTA = None


def _seg(tipo, n):
    d = float(n / FPS) + 0.5
    r = "30000/1001"
    som_fala = "aevalsrc='0.4*sin(2*PI*220*t)*gt(sin(2*PI*2.3*t)\\,0.2)':s=48000:d=%f" % d
    mudo = "anullsrc=r=48000:cl=stereo:d=%f" % d
    if tipo == "show":
        return ("testsrc2=s=720x480:r=%s:d=%f,eq=brightness=-0.42" % (r, d),
                "aevalsrc='0.3*sin(2*PI*440*t)*(0.6+0.4*sin(2*PI*0.7*t))':s=48000:d=%f" % d)
    cores = {"palco": "0xB0B0B0", "preto": "black", "vinheta": "0x808890", "cartao": "white", "cartao2": "0xE8E0C0",
             "jornal": "0x9090A0"}
    v = "color=c=%s:s=720x480:r=%s:d=%f" % (cores[tipo], r, d)
    if tipo == "palco":
        return v, "aevalsrc='0.3*sin(2*PI*330*t)':s=48000:d=%f" % d
    return v, (mudo if tipo in ("preto", "vinheta") else som_fala)


def gerar(saida, codec="mpeg2video", chuvisco=False):
    ent, filt = [], []
    ruido = ",noise=alls=14:allf=t+u" if chuvisco else ""
    for i, (tipo, n) in enumerate(PLANO):
        v, a = _seg(tipo, n)
        ent += ["-f", "lavfi", "-i", v, "-f", "lavfi", "-i", a]
        filt.append(("[%d:v]trim=end_frame=%d,setpts=N/FRAME_RATE/TB,format=yuv420p" + ruido + "[v%d];"
                     "[%d:a]aformat=channel_layouts=stereo,atrim=end_sample=%d,asetpts=N/SR/TB[a%d]")
                    % (2 * i, n, i, 2 * i + 1, int(round(float(n / FPS) * 48000)), i))
    k = len(PLANO)
    filt.append("".join("[v%d][a%d]" % (i, i) for i in range(k)) + "concat=n=%d:v=1:a=1[vc][a];[vc]setfield=tff[v]" % k)
    cmd = [FERR.ffmpeg, "-hide_banner", "-v", "error", "-y"] + ent + \
          ["-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]"]
    if codec == "h264":
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-profile:v", "baseline",
                "-x264-params", "keyint=30:min-keyint=30:scenecut=0:bframes=0", "-c:a", "aac", "-b:a", "128k"]
    else:
        cmd += ["-c:v", "mpeg2video", "-b:v", "5M", "-maxrate", "8M", "-bufsize", "1835k", "-g", "15", "-bf", "2",
                "-flags", "+ilme+ildct", "-aspect", "4:3", "-c:a", "ac3", "-b:a", "192k"]
    subprocess.run(cmd + [saida], check=True)


def setUpModule():
    global PASTA
    if TEM_FFMPEG:
        PASTA = tempfile.mkdtemp(prefix="eternalcut-soshow-")


def tearDownModule():
    if PASTA:
        shutil.rmtree(PASTA, ignore_errors=True)


@unittest.skipUnless(TEM_FFMPEG, "precisa do FFmpeg")
class TestSoOShow(unittest.TestCase):
    CODEC = "mpeg2video"
    NOME = "show mpeg2 - sem propagandas.mkv"
    CHUVISCO = False

    @classmethod
    def setUpClass(cls):
        arq = os.path.join(PASTA, cls.NOME)
        gerar(arq, cls.CODEC, cls.CHUVISCO)
        cls.filme = c.sondar(arq, FERR)
        cls.an = A.analisar(FERR, cls.filme, usar_cache=False)
        cls.fd = float(1 / FPS)

    def _ativos(self):
        return sorted(self.an.ativos(), key=lambda b: b.ini)

    def test_tira_a_moldura_no_quadro_exato(self):
        bl = self._ativos()
        self.assertTrue(bl, "nada achado")
        preto = float(self.an.quadros_t[N_SHOW])
        self.assertAlmostEqual(bl[0].ini, preto, delta=self.fd / 4,
                               msg=[(b.ini, b.fim, b.tipo, b.sub) for b in bl])
        # sem buracos ate o fim do arquivo
        fim = float(self.an.quadros_t[-1]) + self.fd
        cur = bl[0].ini
        for b in bl:
            self.assertLessEqual(b.ini, cur + 1e-6, "buraco antes de %s" % b.ini)
            cur = max(cur, b.fim)
        self.assertGreaterEqual(cur, fim - 1e-6)

    def test_nada_do_show_sai(self):
        preto = float(self.an.quadros_t[N_SHOW])
        for b in self.an.blocos:
            if b.ativo:
                self.assertGreaterEqual(b.ini, preto - self.fd / 4, "saiu um pedaço do show: %s" % b.motivo)

    def test_tipos(self):
        fora = [b for b in self.an.blocos if b.tipo == "fora"]
        tipos = {b.sub for b in fora}
        self.assertIn("noticiario", tipos)
        self.assertIn("encerramento", tipos)
        for b in fora:
            self.assertEqual(b.certeza, "provavel")
            self.assertIn("fora do show", b.motivo)
            self.assertIn(b.sub, A.TIPOS_FORA)

    def test_grava_so_o_show(self):
        ok, motivo = A.pode_juntar(self.filme, self.an)
        self.assertTrue(ok, motivo)
        saida = os.path.join(PASTA, "so o show %s.mkv" % self.CODEC)
        plano = A.planejar_juncao(self.an, self.filme, A.trechos_do_show(self.an), "exato")
        A.gravar(FERR, self.filme, self.an, plano, saida)
        p = subprocess.run([FERR.ffmpeg, "-v", "error", "-i", saida, "-map", "0:v", "-vf",
                            "scale=90:60,format=gray", "-f", "rawvideo", "pipe:1"], stdout=subprocess.PIPE, check=True)
        q = np.frombuffer(p.stdout, np.uint8).reshape(-1, 60, 90).astype(np.float32)
        self.assertEqual(len(q), N_SHOW)
        if not self.CHUVISCO:
            lisos = q.std(axis=(1, 2)) < 3
            self.assertEqual(int(lisos.sum()), N_PALCO, "a luz de palco tem de ficar, e nada da moldura")


@unittest.skipUnless(TEM_FFMPEG and c.tem_encoder(FERR, "libx264"), "precisa do FFmpeg com libx264")
class TestSoOShowH264(TestSoOShow):
    """O mesmo, em H.264 sem quadros B num MKV (como uma copia de 1080p 'sem propagandas')."""
    CODEC = "h264"
    NOME = "show h264 - sem propagandas.mkv"


@unittest.skipUnless(TEM_FFMPEG, "precisa do FFmpeg")
class TestSoOShowComChuvisco(TestSoOShow):
    """
    1.6.1: gravação de TV com chuvisco em tudo (como a NNN original). O chuvisco fazia o estúdio parado parecer
    "mexendo" e o noticiário ficava; a diferença entre quadros em blocos 4x4 (dif_suave) não vê o chuvisco.
    """
    NOME = "show mpeg2 com chuvisco.mkv"
    CHUVISCO = True

    def test_chuvisco_engana_a_diferenca_comum(self):
        # confere que o teste e de verdade: na diferenca comum, o jornal parado mexe tanto quanto o show
        t = self.an.quadros_t
        i_show = slice(int(np.searchsorted(t, 10.0)), int(np.searchsorted(t, 50.0)))
        i_jornal = slice(int(np.searchsorted(t, float(t[-1]) - 25.0)), len(t) - 5)
        self.assertGreater(float(np.median(self.an.dif[i_jornal])), 0.35 * float(np.median(self.an.dif[i_show])))
        self.assertLess(float(np.median(self.an.dif_suave[i_jornal])),
                        0.35 * float(np.median(self.an.dif_suave[i_show])))


class TestBlocoAntigo(unittest.TestCase):
    def test_bloco_sem_tipo_e_propaganda(self):
        b = A.Bloco(ini=1.0, fim=2.0, certeza="manual", motivo="marcado à mão")
        self.assertEqual(b.tipo, "propaganda")
        self.assertEqual(b.sub, "")


if __name__ == "__main__":
    unittest.main()
