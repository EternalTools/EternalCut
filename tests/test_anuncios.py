# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Testes do EternalCut 1.2: achar os intervalos comerciais numa gravacao de TV e gravar o show sem eles.

A "gravacao" e gerada pelo FFmpeg (MPEG-2 entrelacado 720x480 29,97 + AC3, MPEG-PS como um gravador de DVD):
40 s de show (imagem em movimento, escura; som continuo), 3 comerciais de 15 s (450 quadros cada, cores claras,
com silencio no comeco e no fim de cada um) e mais 40 s de show. O intervalo tem de ser achado no quadro exato e o
show gravado sem nenhum quadro de comercial, com a conferencia do proprio EternalCut passando.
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
SHOW = 1200                 # quadros de show antes e depois (40 s)
CM = 450                    # quadros de cada comercial (15,015 s)
CORES = ("0xE8E070", "0x3050C8", "0xF0A0C8")
PASTA = None
ARQ = None


def gerar(saida, codec="mpeg2video"):
    d_show = SHOW / FPS
    d_cm = CM / FPS
    ent, filt = [], []
    n = 0

    def show(i):
        ent.extend(["-f", "lavfi", "-i", "testsrc2=s=720x480:r=30000/1001:d=%.6f" % float(d_show),
                    "-f", "lavfi", "-i", "aevalsrc='0.3*sin(2*PI*440*t)*(0.6+0.4*sin(2*PI*0.7*t))':s=48000:d=%.6f"
                    % float(d_show)])
        filt.append("[%d:v]eq=brightness=-0.28,trim=end_frame=%d,setpts=N/FRAME_RATE/TB[v%d];"
                    "[%d:a]atrim=end_sample=%d[a%d]" % (2 * i, SHOW, i, 2 * i + 1,
                                                         int(round(d_show * 48000)), i))

    def cm(i, cor):
        ent.extend(["-f", "lavfi", "-i", "color=c=%s:s=720x480:r=30000/1001:d=%.6f" % (cor, float(d_cm) + 1),
                    "-f", "lavfi", "-i", "aevalsrc='if(between(t\\,0.3\\,%.3f)\\,0.5*sin(2*PI*880*t)\\,0)'"
                                         ":s=48000:d=%.6f" % (float(d_cm) - 0.3, float(d_cm))])
        filt.append("[%d:v]trim=end_frame=%d,setpts=N/FRAME_RATE/TB[v%d];[%d:a]atrim=end_sample=%d[a%d]"
                    % (2 * i, CM, i, 2 * i + 1, int(round(d_cm * 48000)), i))
    show(0)
    for k, cor in enumerate(CORES):
        cm(k + 1, cor)
    show(4)
    n = 5
    filt.append("".join("[v%d][a%d]" % (i, i) for i in range(n)) + "concat=n=%d:v=1:a=1[vc][a];[vc]setfield=tff[v]" % n)
    if codec == "h264":
        cmd = [FERR.ffmpeg, "-hide_banner", "-v", "error", "-y"] + ent + \
              ["-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset",
               "veryfast", "-profile:v", "baseline", "-x264-params", "keyint=30:min-keyint=30:scenecut=0:bframes=0",
               "-c:a", "aac", "-b:a", "128k", saida]
        subprocess.run(cmd, check=True)
        return
    cmd = [FERR.ffmpeg, "-hide_banner", "-v", "error", "-y"] + ent + \
          ["-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]",
           "-c:v", "mpeg2video", "-b:v", "5M", "-maxrate", "8M", "-bufsize", "1835k", "-g", "15", "-bf", "2",
           "-flags", "+ilme+ildct", "-aspect", "4:3",
           "-c:a", "ac3", "-b:a", "192k", "-f", "vob", saida]
    subprocess.run(cmd, check=True)


def setUpModule():
    global PASTA, ARQ
    if not TEM_FFMPEG:
        return
    PASTA = tempfile.mkdtemp(prefix="eternalcut-tv-")
    ARQ = os.path.join(PASTA, "gravacao de tv.mpg")
    gerar(ARQ)


def tearDownModule():
    if PASTA:
        shutil.rmtree(PASTA, ignore_errors=True)


@unittest.skipUnless(TEM_FFMPEG, "precisa do FFmpeg")
class TestGravacaoDeTV(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.filme = c.sondar(ARQ, FERR)
        cls.an = A.analisar(FERR, cls.filme, usar_cache=False)
        cls.fd = float(1 / FPS)
        cls.t0 = float(cls.an.quadros_t[0])

    def test_acha_o_intervalo_no_quadro_exato(self):
        certos = [b for b in self.an.blocos if b.certeza == "certo"]
        self.assertEqual(len(certos), 1, [(b.ini, b.fim, b.certeza) for b in self.an.blocos])
        b = certos[0]
        ini = float(self.an.quadros_t[SHOW])
        fim = float(self.an.quadros_t[SHOW + 3 * CM])
        self.assertAlmostEqual(b.ini, ini, delta=self.fd / 4)
        self.assertAlmostEqual(b.fim, fim, delta=self.fd / 4)
        self.assertFalse(b.meio_ini or b.meio_fim)
        self.assertIn("3 comerciais", b.motivo)

    def test_trechos_do_show(self):
        tr = A.trechos_do_show(self.an)
        self.assertEqual(len(tr), 2)
        self.assertAlmostEqual(tr[0][1], float(self.an.quadros_t[SHOW]), delta=1e-6)
        self.assertAlmostEqual(tr[1][0], float(self.an.quadros_t[SHOW + 3 * CM]), delta=1e-6)

    def _gravar(self, modo):
        saida = os.path.join(PASTA, "show %s.mkv" % modo)
        plano = A.planejar_juncao(self.an, self.filme, A.trechos_do_show(self.an), modo)
        linhas = A.gravar(FERR, self.filme, self.an, plano, saida)
        self.assertTrue(os.path.isfile(saida))
        return saida, plano, linhas

    def _brilhos(self, caminho):
        p = subprocess.run([FERR.ffmpeg, "-v", "error", "-i", caminho, "-map", "0:v", "-vf", "scale=90:60,format=gray",
                            "-f", "rawvideo", "pipe:1"], stdout=subprocess.PIPE, check=True)
        q = np.frombuffer(p.stdout, np.uint8).reshape(-1, 60, 90).astype(np.float32)
        return q.mean(axis=(1, 2)), q.std(axis=(1, 2))

    def test_grava_no_quadro_exato(self):
        saida, plano, linhas = self._gravar("exato")
        self.assertEqual(sum(len(t.quadros) for t in plano.trechos), 2 * SHOW)
        lum, std = self._brilhos(saida)
        self.assertEqual(len(lum), 2 * SHOW)
        # nenhum quadro de comercial (cor lisa, clara) no arquivo novo
        self.assertFalse(np.any(std < 3), "sobrou quadro de comercial")
        self.assertTrue(any("idênticos" in l for l in linhas))

    def test_grava_sem_recodificar(self):
        saida, plano, linhas = self._gravar("copia")
        self.assertEqual(plano.quadros_recodificados(), 0)
        lum, std = self._brilhos(saida)
        # pode sobrar no maximo meio segundo de comercial em cada emenda, e nada do show some
        sobra = int(np.sum(std < 3))
        self.assertLessEqual(sobra, 2 * 16)
        self.assertGreaterEqual(len(lum), 2 * SHOW)


@unittest.skipUnless(TEM_FFMPEG and c.tem_encoder(FERR, "libx264"), "precisa do FFmpeg com libx264")
class TestGravacaoH264(TestGravacaoDeTV):
    """O mesmo show, em H.264 (perfil Baseline, sem quadros B, quadro-chave a cada 1 s) + AAC num MP4."""
    @classmethod
    def setUpClass(cls):
        arq = os.path.join(PASTA, "gravacao h264.mp4")
        if not os.path.isfile(arq):
            gerar(arq, "h264")
        cls.filme = c.sondar(arq, FERR)
        cls.an = A.analisar(FERR, cls.filme, usar_cache=False)
        cls.fd = float(1 / FPS)
        cls.t0 = float(cls.an.quadros_t[0])

    def _gravar(self, modo):
        saida = os.path.join(PASTA, "show h264 %s.mkv" % modo)
        plano = A.planejar_juncao(self.an, self.filme, A.trechos_do_show(self.an), modo)
        linhas = A.gravar(FERR, self.filme, self.an, plano, saida)
        self.assertTrue(os.path.isfile(saida))
        return saida, plano, linhas

    def test_pode_juntar(self):
        self.assertEqual(A.pode_juntar(self.filme, self.an), (True, ""))
        self.assertFalse(A.tem_quadros_b(self.an))


class TestPecas(unittest.TestCase):
    def test_tipos_ibbp(self):
        # ordem do arquivo: I0 P3 B1 B2 P6 B4 B5 I9 B7 B8
        pts = [0, 3, 1, 2, 6, 4, 5, 9, 7, 8]
        P = np.array([[i, p, 1, 10, 1 if p in (0, 9) else 0] for i, p in enumerate(pts)], np.int64)
        self.assertEqual(list(A._tipos(P)), [True, True, False, False, True, False, False, True, False, False])

    def test_consertar_campos(self):
        w, h = 8, 4
        y = np.array([[10] * w, [200] * w, [30] * w, [220] * w], np.uint8)       # campo de cima 10/30, de baixo 200/220
        uv = np.array([[50] * (w // 2), [150] * (w // 2)], np.uint8)
        q = y.tobytes() + uv.tobytes() + uv.tobytes()
        fica_cima = A._consertar_campos(q, w, h, manter_primeiro=True, tff=True)
        yy = np.frombuffer(fica_cima[:w * h], np.uint8).reshape(h, w)
        self.assertEqual(list(yy[:, 0]), [10, 20, 30, 30])
        fica_baixo = A._consertar_campos(q, w, h, manter_primeiro=False, tff=True)
        yy = np.frombuffer(fica_baixo[:w * h], np.uint8).reshape(h, w)
        self.assertEqual(list(yy[:, 0]), [200, 200, 210, 220])
        u = np.frombuffer(fica_baixo[w * h:w * h + w * h // 4], np.uint8).reshape(h // 2, w // 2)
        self.assertEqual(list(u[:, 0]), [150, 150])

    def test_complemento_com_campos(self):
        an = A.Analise(caminho="x", duracao=100.0, fps=29.97, quadros_t=np.arange(0, 100, 0.5))
        an.blocos = [A.Bloco(ini=10.0, fim=20.0, meio_ini=True), A.Bloco(ini=50.0, fim=60.0, meio_fim=True),
                     A.Bloco(ini=70.0, fim=80.0, ativo=False)]
        tr = A.trechos_do_show(an)
        self.assertEqual([(a, b) for a, b, _, _ in tr], [(0.0, 10.0), (20.0, 50.0), (60.0, 100.0 - 0.5 + 1 / 29.97)])
        self.assertEqual([(x, y) for _, _, x, y in tr], [(False, True), (False, False), (True, False)])

    def test_grade(self):
        self.assertEqual(A._na_grade(30.03)[0], 30.0)
        self.assertLess(A._na_grade(14.985)[1], 0.01)
        self.assertGreater(A._na_grade(22.0)[1], 1.0)


if __name__ == "__main__":
    unittest.main()
