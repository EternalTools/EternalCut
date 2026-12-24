# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
1.7: o corte no QUADRO EXATO da aba principal (anuncios.cortar_exato), o modo padrao.

Para cada video que da para emendar (MPEG-2 em MKV, MPEG-2 em MPEG-PS/VOB, H.264 sem quadros B):
  - o arquivo novo tem exatamente os quadros de [S, E): nem um a mais, nem um a menos;
  - cada quadro e o MESMO do filme (decodificado nos mesmos horarios): os copiados identicos, os recodificados das
    pontas parecidos com o certo (>= 45 dB) e bem mais parecidos com ele do que com o vizinho (nao andou um quadro);
  - o som continua junto da imagem (quadro branco x bipe);
  - a peca de trabalho e apagada.
E os que nao dao (H.264 com quadros B, HEVC) saem do quadro-chave anterior, sem recodificar, com o aviso.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from fractions import Fraction

import numpy as np

import EternalCut_anuncios as an
import EternalCut_core as c
from tests import midia, sincronia

FERR = c.Ferramentas(ffmpeg=os.environ.get("ETERNALCUT_FFMPEG", "ffmpeg"),
                     ffprobe=os.environ.get("ETERNALCUT_FFPROBE", "ffprobe"))
TEM = c.ffmpeg_ok(FERR)
PASTA = os.path.join(tempfile.gettempdir(), "eternalcut-testes")


def _cinza(cmd, w, h):
    b = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, h, w)


def _psnr(a, b):
    e = float(((a.astype(np.float32) - b.astype(np.float32)) ** 2).mean())
    return 99.0 if e == 0 else 10 * np.log10(255.0 ** 2 / e)


@unittest.skipUnless(TEM, "precisa do FFmpeg")
class TestQuadroExato(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.arqs = midia.gerar(PASTA, so={"mpeg2_dvd.mkv", "h264_aberto.mkv"})
        cls.tmp = tempfile.mkdtemp(prefix="eternalcut-exato-")
        # H.264 sem quadros B (captura, celular, webcam)
        cls.semb = os.path.join(PASTA, "h264_sem_b.mp4")
        if not os.path.isfile(cls.semb):
            midia.ffmpeg(*midia._video(20), *midia._audio(20), "-map", 0, "-map", 1, "-c:v", "libx264",
                         "-preset", "veryfast", "-profile:v", "main", "-x264-params",
                         "keyint=60:min-keyint=60:scenecut=0:bframes=0", "-c:a", "aac", cls.semb)
        # MPEG-PS como um VOB de DVD (GOP aberto, quadros B, pacotes sem horario)
        cls.vob = os.path.join(PASTA, "dvd.vob")
        if not os.path.isfile(cls.vob):
            midia.ffmpeg(*midia._video(24, "720x576", "25"), *midia._audio(24), "-map", 0, "-map", 1,
                         "-target", "pal-dvd", "-b:v", "6M", "-c:a", "ac3", "-f", "vob", cls.vob)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def conferir(self, caminho, S, E, nome, recodificados_max=None, folga_som=1.0):
        filme = c.sondar(caminho, FERR)
        self.assertEqual(an.motivo_sem_exato(filme), "", nome)
        saida = os.path.join(self.tmp, nome + ".mkv")
        r = an.cortar_exato(FERR, filme, S, E, saida)
        self.assertTrue(r.linhas[0].startswith("Conferido: quadro exato"), r.linhas[0])
        self.assertEqual([x for x in os.listdir(self.tmp) if x.startswith(".eternalcut-peca")], [])
        v0, vfim = r.inicio_fim()
        fps = float(filme.video.fps)
        w, h = filme.video.largura, filme.video.altura
        sai = _cinza([FERR.ffmpeg, "-v", "error", "-i", saida, "-map", "0:v", "-f", "rawvideo", "-pix_fmt", "gray",
                      "-"], w, h)
        # os quadros do filme a partir de S, decodificados do comeco (como um player), nos horarios do arquivo
        ref = _cinza([FERR.ffmpeg, "-v", "error", "-copyts", "-i", caminho, "-map", "0:v:0", "-vf",
                      "select=gte(t\\,%.6f)" % (float(S) - 0.25 / fps), "-fps_mode", "passthrough", "-frames:v",
                      str(len(sai) + 1), "-f", "rawvideo", "-pix_fmt", "gray", "-"], w, h)
        self.assertEqual(len(sai), int(round((float(E) - float(S)) * fps)), nome)
        self.assertAlmostEqual(float(v0), float(S), delta=0.5 / fps)
        iguais, rec = 0, []
        for k in range(len(sai)):
            p = _psnr(ref[k], sai[k])
            if p >= 99:
                iguais += 1
                continue
            rec.append(p)
            vizinho = max(_psnr(ref[k + 1], sai[k]) if k + 1 < len(ref) else 0,
                          _psnr(ref[k - 1], sai[k]) if k else 0)
            self.assertGreater(p, vizinho + 6, "%s: quadro %d parece o vizinho" % (nome, k))
        self.assertTrue(rec == [] or min(rec) >= 45, "%s: recodificado a %.1f dB" % (nome, min(rec or [99])))
        if recodificados_max is not None:
            self.assertLessEqual(len(rec), recodificados_max)
        self.assertGreater(iguais, len(sai) // 2)
        # som junto da imagem
        novo = c.sondar(saida, FERR)
        self.assertEqual([f.tipo for f in novo.fluxos], ["video", "audio"])
        # (a distancia quadro branco x bipe de cada segundo tem de ser a MESMA do filme no mesmo ponto; so o
        # arredondamento do MKV em milissegundos pode mudar alguma coisa)
        orig = sincronia.desvios(caminho, filme.video.idx, 0)
        d = sincronia.desvios(saida, novo.video.idx, 0)
        self.assertGreaterEqual(len(d), 2, nome)
        for q, x in d:
            t = q + float(v0)
            qo, xo = min(orig, key=lambda o: abs(o[0] - t))
            self.assertLess(abs(qo - t), 0.5 / fps, "%s: quadro branco em %.3f nao achado no filme" % (nome, t))
            self.assertLessEqual(abs(x - xo), folga_som, "%s: em %.3f o som andou %.2f ms" % (nome, t, x - xo))
        return r

    def test_mpeg2_mkv(self):
        self.conferir(self.arqs["mpeg2_dvd.mkv"], Fraction(7140, 1001), Fraction(15382, 1001), "mpeg2", 20)

    def test_mpeg2_vob(self):
        self.conferir(self.vob, Fraction(974, 100), Fraction(1774, 100), "vob", 20)

    def test_h264_sem_b(self):
        self.conferir(self.semb, Fraction(3378, 1000), Fraction(11011, 1000), "h264")

    def test_comeca_num_quadro_chave(self):
        # o inicio marcado ja e quadro-chave (MPEG-2 GOP 15 a 29,97: o quadro 15 = 0,5005 s): nada no comeco
        r = self.conferir(self.arqs["mpeg2_dvd.mkv"], Fraction(15015, 1000), Fraction(20020, 1000), "chave", 4)
        self.assertIn("(0 no começo", r.linhas[0])

    def test_vob_so_as_faixas_marcadas(self):
        # um VOB com dois audios (ex.: dublagem e original): so o marcado vai para o arquivo
        vob2 = os.path.join(PASTA, "dvd_2audios.vob")
        if not os.path.isfile(vob2):
            midia.ffmpeg(*midia._video(16, "720x576", "25"), *midia._audio(16), "-f", "lavfi", "-i",
                         "sine=frequency=440:sample_rate=48000:duration=16", "-map", 0, "-map", 1, "-map", 2,
                         "-target", "pal-dvd", "-b:v", "6M", "-c:a", "ac3", "-f", "vob", vob2)
        filme = c.sondar(vob2, FERR)
        self.assertEqual(len(filme.audios), 2)
        saida = os.path.join(self.tmp, "vob2.mkv")
        an.cortar_exato(FERR, filme, Fraction(474, 100), Fraction(1174, 100), saida,
                        incluir=[filme.video.idx, filme.audios[1].idx])
        novo = c.sondar(saida, FERR)
        self.assertEqual([f.tipo for f in novo.fluxos], ["video", "audio"])
        # a faixa que ficou e a do tom continuo (sem os bipes da 1a)
        self.assertEqual(sincronia.desvios(saida, novo.video.idx, 0), [])

    def test_lpcm_do_dvd(self):
        """1.8.1: VOB com som LPCM (pcm_dvd), como muitos DVDs de clipes e shows: o som vai como PCM comum, as mesmas
        amostras do disco."""
        # LPCM de 24 bits mono: os blocos de amostras ficam divididos entre pacotes, e o FFmpeg so decodifica certo
        # comecando do inicio do fluxo (do meio sai ruido). O som tem de ser desembalado do arquivo inteiro.
        vob = os.path.join(PASTA, "dvd_lpcm24.vob")
        if not os.path.isfile(vob):
            midia.ffmpeg(*midia._video(24, "720x576", "25"), *midia._audio(24), "-map", 0, "-map", 1,
                         "-target", "pal-dvd", "-b:v", "6M", "-c:a", "pcm_dvd", "-sample_fmt", "s32", "-ac", "1",
                         "-f", "vob", vob)
        # o VOB escrito pelo FFmpeg tem horarios de pacote que andam ate ~3,5 ms das amostras (artefato do muxer de
        # teste); o corte poe cada pacote no horario do proprio arquivo (o que a conferencia interna confirma)
        self.conferir(vob, Fraction(974, 100), Fraction(1774, 100), "lpcm", 20, folga_som=4.0)
        saida = os.path.join(self.tmp, "lpcm.mkv")
        self.assertEqual(c.sondar(saida, FERR).audios[0].codec, "pcm_s24le")

        def am(arq):
            return subprocess.run([FERR.ffmpeg, "-v", "error", "-i", arq, "-map", "0:a", "-c:a", "pcm_s32le",
                                   "-f", "s32le", "pipe:1"], capture_output=True).stdout
        a, o = am(saida), am(vob)                        # o original decodificado do comeco (o jeito certo)
        self.assertTrue(a[len(a) // 2:len(a) // 2 + 48000 * 4] in o, "o som virou outra coisa (ruído?)")

    def test_lpcm_do_bluray_corte_comum(self):
        """1.8.1: corte no quadro-chave (core.cortar) de um .m2ts com LPCM de Blu-ray, 16 e 24 bits."""
        for fmt, pcm in (("s16", "pcm_s16le"), ("s32", "pcm_s24le")):
            m2ts = os.path.join(PASTA, "bd_lpcm_%s.m2ts" % fmt)
            if not os.path.isfile(m2ts):
                subprocess.run([FERR.ffmpeg, "-v", "error", "-y", "-f", "lavfi", "-i",
                                "testsrc2=s=720x480:r=30000/1001:d=14", "-f", "lavfi", "-i", "sine=f=440:r=48000:d=14",
                                "-c:v", "mpeg2video", "-b:v", "8M", "-g", "15", "-bf", "2", "-c:a", "pcm_bluray",
                                "-sample_fmt", fmt, "-f", "mpegts", "-mpegts_m2ts_mode", "1", m2ts], check=True)
            filme = c.sondar(m2ts, FERR)
            self.assertEqual(c.pcm_para_mkv(filme.audios[0]), pcm)
            saida = os.path.join(self.tmp, "bd_%s.mkv" % fmt)
            r = c.cortar(FERR, filme, Fraction(4), Fraction(10), saida, "anterior")
            self.assertTrue(any("mesmas amostras" in l or "same samples" in l for l in r.linhas), r.linhas)
            self.assertEqual(c.sondar(saida, FERR).audios[0].codec, pcm)

            def am(arq):
                return subprocess.run([FERR.ffmpeg, "-v", "error", "-i", arq, "-map", "0:a", "-c:a", "pcm_s32le",
                                       "-f", "s32le", "pipe:1"], capture_output=True).stdout
            a, o = am(saida), am(m2ts)
            self.assertTrue(a[len(a) // 3:len(a) // 3 + 48000 * 4 * 2] in o, "amostras diferentes")

    def test_h264_com_b_cai_no_anterior(self):
        filme = c.sondar(self.arqs["h264_aberto.mkv"], FERR)
        self.assertIn("quadros B", an.motivo_sem_exato(filme))
        saida = os.path.join(self.tmp, "comb.mkv")
        msgs = []
        r = an.cortar_exato(FERR, filme, Fraction(5300, 1000), Fraction(12100, 1000), saida, msg=msgs.append)
        self.assertIn("Quadro exato indisponível", r.linhas[0])
        self.assertIsNotNone(r.plano)                   # gravado pelo corte normal (quadro-chave anterior)
        self.assertLessEqual(r.plano.v0, Fraction(5300, 1000))
        self.assertTrue(any("indisponível" in m for m in msgs))


if __name__ == "__main__":
    unittest.main()
