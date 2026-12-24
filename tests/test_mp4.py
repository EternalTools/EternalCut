# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Testes da 1.1: indice do MKV (Cues), onda lida aos pedacos, MP4 sem perda e MP4 para editar no celular.
Precisam do FFmpeg (com libx264; o teste de HDR tambem do libx265 e do zscale).

Como no test_corte, a sincronia do MP4 e medida "de fora": o quadro branco e o bipe de cada segundo (tests/midia.py)
tem de cair no arquivo novo exatamente onde caiam no filme.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from fractions import Fraction

import numpy as np

import EternalCut_core as c
from tests import midia, sincronia

FERR = c.Ferramentas(ffmpeg=os.environ.get("ETERNALCUT_FFMPEG", "ffmpeg"),
                     ffprobe=os.environ.get("ETERNALCUT_FFPROBE", "ffprobe"))
TEM_FFMPEG = c.ffmpeg_ok(FERR)
ARQ = {}
SAIDAS = None


def setUpModule():
    global ARQ, SAIDAS
    if not TEM_FFMPEG:
        return
    pasta = os.environ.get("ETERNALCUT_MIDIA") or os.path.join(tempfile.gettempdir(), "eternalcut-midia-teste")
    ARQ = midia.gerar(pasta)
    SAIDAS = tempfile.mkdtemp(prefix="eternalcut-mp4-")


def tearDownModule():
    if SAIDAS:
        shutil.rmtree(SAIDAS, ignore_errors=True)


def chaves_ffprobe(caminho, idx=0):
    p = subprocess.run([FERR.ffprobe, "-v", "error", "-select_streams", str(idx), "-show_entries",
                        "packet=pts_time,flags", "-of", "csv=p=0", caminho], stdout=subprocess.PIPE)
    out = []
    for l in p.stdout.decode().split():
        t, f = l.split(",")[:2]
        if "K" in f:
            out.append(float(t))
    return np.array(sorted(out))


def tag_do_video(caminho):
    p = subprocess.run([FERR.ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_tag_string,sample_aspect_ratio", "-of", "csv=p=0", caminho],
                       stdout=subprocess.PIPE)
    return p.stdout.decode().strip()


@unittest.skipUnless(TEM_FFMPEG, "precisa do FFmpeg")
class Base(unittest.TestCase):
    def saida(self, nome):
        return os.path.join(SAIDAS, nome)

    def sincronia_externa(self, filme, saida, deslocamento, pos_audio_filme, tol_ms=1.0, minimo=2, imagem=True):
        """
        Os quadros brancos e os bipes do arquivo novo, somados ao `deslocamento` (o tempo do filme que virou o zero),
        tem de cair onde estavam no filme. Cada um e medido decodificando o arquivo inteiro, como um player.
        """
        d = float(deslocamento)
        brancos_f = sincronia.quadros_brancos(filme.caminho, filme.video.idx) if imagem else []
        bipes_f = sincronia.bipes(filme.caminho, pos_audio_filme)
        brancos_n = [t + d for t in sincronia.quadros_brancos(saida, 0)] if imagem else [0] * minimo
        bipes_n = [t + d for t in sincronia.bipes(saida, 0)]
        self.assertGreaterEqual(len(brancos_n), minimo)
        self.assertGreaterEqual(len(bipes_n), minimo)
        for t in (brancos_n if imagem else []):
            perto = min(brancos_f, key=lambda x: abs(x - t))
            self.assertLess(abs(perto - t) * 1000, tol_ms, "quadro branco em %.4f; no filme %.4f" % (t, perto))
        for t in bipes_n[1:]:                           # o 1o bipe pode estar cortado pelo comeco
            perto = min(bipes_f, key=lambda x: abs(x - t))
            self.assertLess(abs(perto - t) * 1000, tol_ms, "bipe em %.4f; no filme %.4f" % (t, perto))


class TestIndiceMKV(Base):
    def test_cues_iguais_aos_quadros_chave(self):
        for nome in ("h264_aberto.mkv", "h264_fechado.mkv", "mpeg2_dvd.mkv", "gop_longo.mkv", "vhs_ffv1.mkv",
                     "hevc.mkv"):
            if nome not in ARQ:
                continue
            f = c.sondar(ARQ[nome], FERR)
            self.assertIsNotNone(f.chaves, nome)
            k = chaves_ffprobe(ARQ[nome], f.video.idx)
            self.assertEqual(len(f.chaves), len(k), nome)
            self.assertTrue(np.allclose(f.chaves, k, atol=1e-6), nome)

    def test_mp4_nao_tem_cues(self):
        f = c.sondar(ARQ["filme.mp4"], FERR)
        self.assertIsNone(f.chaves)

    def test_legendas_pelo_indice(self):
        f = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        srt, ass = f.legendas
        self.assertEqual(list(srt.cues), [9.5, 14.0, 17.8])
        self.assertEqual(list(srt.cues_dur), [3.5, 1.5, 3.2])
        self.assertEqual(list(ass.cues), [10.0, 13.2])
        self.assertAlmostEqual(float(ass.cues_dur[0]), 2.5)    # duas falas juntas: vale a mais comprida

    def test_janela_menor_e_o_mesmo_plano(self):
        """Com o indice a lista de pacotes comeca bem mais perto, e o plano sai IGUAL ao da 1.0."""
        for nome, S, E, modo in (("h264_aberto.mkv", 12.3, 17.7, "anterior"), ("h264_aberto.mkv", 12.3, 17.7,
                                                                                  "seguinte"),
                                 ("gop_longo.mkv", 31.0, 62.0, "anterior"), ("h264_fechado.mkv", 4.6, 9.1, "anterior"),
                                 ("mpeg2_dvd.mkv", 10.0, 16.0, "anterior")):
            f = c.sondar(ARQ[nome], FERR)
            com = c.montar_plano(FERR, f, S, E, modo, com_hash=False)
            sem_f = c.sondar(ARQ[nome], FERR)
            sem_f.chaves = None
            for l in sem_f.legendas:
                l.cues = None
            sem = c.montar_plano(FERR, sem_f, S, E, modo, com_hash=False)
            for a, b in zip(com.fluxos, sem.fluxos):
                self.assertEqual([p.pos for p in a.manter], [p.pos for p in b.manter], "%s %s" % (nome, a.fluxo.rotulo()))
            self.assertEqual((com.v0, com.vfim, com.origem), (sem.v0, sem.vfim, sem.origem), nome)
            if nome != "gop_longo.mkv":
                self.assertGreater(com.janela[0] or 0, S - 15, nome)       # 1.0: S - 30

    def test_previa_igual_ao_plano_com_indice(self):
        f = c.sondar(ARQ["gop_longo.mkv"], FERR)
        previa = c.montar_plano(FERR, f, 31.0, 62.0, previa=True)
        completo = c.montar_plano(FERR, f, 31.0, 62.0, com_hash=False)
        self.assertEqual((previa.v0, previa.vfim, previa.origem), (completo.v0, completo.vfim, completo.origem))

    def test_bloco_do_indice(self):
        f = c.Filme(caminho="x", duracao=6000.0, tamanho=60_000_000_000)     # UHD: 10 MB/s
        self.assertEqual(c.bloco_indice(f), 10.0)
        f = c.Filme(caminho="x", duracao=6000.0, tamanho=4_000_000_000)      # DVD
        self.assertEqual(c.bloco_indice(f), 120.0)


class TestOndaAosPedacos(Base):
    def test_pedaco_igual_a_leitura_inteira(self):
        """A onda lida aos pedacos (em qualquer ordem) e a mesma da leitura do comeco ao fim."""
        f = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        flac = next(a.pos for a in f.audios if a.codec == "flac")
        inteira = c.ler_onda(FERR, f, flac)
        partes = {}
        for T in (14, 0, 28, 7, 21, 35):                     # fora de ordem
            r = c.ler_onda_regiao(FERR, f, [0, 1, flac], T, min(7, 40 - T))
            self.assertEqual(sorted(r), [0, 1, flac])
            partes[T] = r[flac]
        junta = np.concatenate([partes[T] for T in sorted(partes)])
        n = min(len(junta), len(inteira))
        self.assertGreater(n, 3990)
        dif = np.abs(junta[1:n] - inteira[1:n]).max()
        self.assertLess(dif, 0.01)                          # FLAC: igual (sem perda, sem aquecimento)
        # o bipe de cada segundo cai no ponto certo
        pico = np.abs(junta).max(axis=1)
        for s in range(1, 39):
            self.assertGreater(pico[s * 100], 0.5, s)
            self.assertLess(pico[s * 100 - 3], 0.2, s)

    def test_varias_faixas_numa_leitura(self):
        f = c.sondar(ARQ["audios.mkv"], FERR)
        todas = list(range(len(f.audios)))
        juntas = c.ler_onda_regiao(FERR, f, todas, 5, 6)
        for p in todas:
            so = c.ler_onda_regiao(FERR, f, [p], 5, 6)[p]
            self.assertEqual(len(so), 600)
            self.assertLess(np.abs(so - juntas[p]).max(), 1e-6, f.audios[p].codec)

    def test_depois_do_fim_vira_silencio(self):
        f = c.sondar(ARQ["h264_fechado.mkv"], FERR)
        r = c.ler_onda_regiao(FERR, f, [0], 28, 5)            # o filme acaba em 30 s
        self.assertEqual(len(r[0]), 500)
        self.assertGreater(np.abs(r[0][:150]).max(), 0.5)
        self.assertEqual(float(np.abs(r[0][250:]).max()), 0.0)

    def test_cache_aos_pedacos(self):
        antigo = c.CACHE_DIR
        c.CACHE_DIR = c.Path(SAIDAS) / "cache"
        try:
            f = c.sondar(ARQ["h264_fechado.mkv"], FERR)
            o = c.OndaFilme.carregar(f, "ffmpeg X")
            self.assertEqual(o.fracao(0), 0.0)
            r = c.ler_onda_regiao(FERR, f, [0], 10, 5)
            o.gravar(0, 1000, r[0])
            self.assertTrue(o.falta(0, 0, 3000))
            self.assertFalse(o.falta(0, 1000, 1500))
            o.guardar()
            o2 = c.OndaFilme.carregar(f, "ffmpeg X")
            self.assertTrue(np.array_equal(o2.lido, o.lido))
            self.assertLess(np.abs(o2.env[0, 1000:1500].astype(np.float32) - r[0]).max(), 1e-3)
            outro = c.OndaFilme.carregar(f, "ffmpeg Y")           # outro FFmpeg: nao aproveita
            self.assertEqual(outro.fracao(0), 0.0)
        finally:
            c.CACHE_DIR = antigo


class TestMP4SemPerda(Base):
    def test_aac_copiado(self):
        f = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        aac = next(a for a in f.audios if a.codec == "aac")
        saida = self.saida("aac.mp4")
        r = c.cortar(FERR, f, 12.3, 17.7, saida, formato="mp4", opcoes={"audio": aac.pos})
        self.assertIn("idênticos", r.linhas[0])
        n = c.sondar(saida, FERR)
        self.assertEqual([x.codec for x in n.fluxos], ["h264", "aac"])
        self.assertLessEqual(r.plano.v0, Fraction(123, 10))
        self.sincronia_externa(f, saida, r.plano.origem, aac.pos)

    def test_ac3_vira_aac_no_lugar_certo(self):
        f = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        saida = self.saida("ac3.mp4")
        r = c.cortar(FERR, f, 12.3, 17.7, saida, formato="mp4", opcoes={"audio": 0})
        n = c.sondar(saida, FERR)
        self.assertEqual([x.codec for x in n.fluxos], ["h264", "aac"])
        self.assertEqual(n.audios[0].canais, 2)
        self.assertTrue(any("som (ac3)" in l for l in r.linhas), r.linhas)
        self.assertAlmostEqual(n.audios[0].duracao, float(r.plano.vfim - r.plano.v0), delta=0.03)
        self.sincronia_externa(f, saida, r.plano.origem, 0)

    def test_hevc_marcado_hvc1(self):
        if "hevc.mkv" not in ARQ:
            self.skipTest("sem libx265")
        f = c.sondar(ARQ["hevc.mkv"], FERR)
        saida = self.saida("hevc.mp4")
        c.cortar(FERR, f, 5.2, 13.0, saida, formato="mp4")
        self.assertTrue(tag_do_video(saida).startswith("hvc1"), tag_do_video(saida))

    def test_mpeg2_nao_vai_copiado(self):
        f = c.sondar(ARQ["mpeg2_dvd.mkv"], FERR)
        with self.assertRaises(c.ErroCorte) as e:
            c.cortar(FERR, f, 10.0, 16.0, self.saida("dvd.mp4"), formato="mp4")
        self.assertIn("celular", str(e.exception))

    def test_sem_audio(self):
        f = c.sondar(ARQ["h264_fechado.mkv"], FERR)
        saida = self.saida("mudo.mp4")
        c.cortar(FERR, f, 4.6, 9.1, saida, formato="mp4", opcoes={"audio": -1})
        self.assertEqual([x.tipo for x in c.sondar(saida, FERR).fluxos], ["video"])


class TestCelular(Base):
    def test_quadro_exato_e_sincronia(self):
        f = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        saida = self.saida("celular.mp4")
        r = c.cortar(FERR, f, 12.3, 17.7, saida, formato="celular", opcoes={"audio": 0, "altura": "720"})
        self.assertEqual(r.plano, None)
        # o primeiro quadro e o que estava na tela em 12,3 s; o ultimo, o que estava na tela em 17,7 s
        q = sorted(p.pts for p in c.ler_pacotes(FERR, f.caminho, 10, 20, fluxo=0)[0])
        s1 = max(t for t in q if t <= 12300)
        e1 = min(t for t in q if t >= 17700)
        self.assertEqual((r.v0, r.vfim), (Fraction(s1, 1000), Fraction(e1, 1000)))
        n = c.sondar(saida, FERR)
        self.assertEqual((n.video.codec, n.video.largura, n.video.altura), ("h264", 640, 360))
        self.assertEqual(r.quadros, len([t for t in q if s1 <= t < e1]))
        self.assertTrue(any("nenhum quadro a mais" in l for l in r.linhas), r.linhas)
        self.assertTrue(any("decodifica inteiro" in l for l in r.linhas), r.linhas)
        self.sincronia_externa(f, saida, r.v0, 0)

    def test_dvd_4x3_pixel_quadrado(self):
        f = c.sondar(ARQ["mpeg2_dvd.mkv"], FERR)
        saida = self.saida("dvd_celular.mp4")
        c.cortar(FERR, f, 10.0, 16.0, saida, formato="celular", opcoes={"bordas": False})
        n = c.sondar(saida, FERR)
        self.assertEqual((n.video.largura, n.video.altura), (640, 480))
        self.assertIn(tag_do_video(saida).split(",")[-1], ("1:1", "N/A", "0:1"))

    def test_barras_pretas(self):
        f = c.sondar(ARQ["barras.mkv"], FERR)
        saida = self.saida("barras_celular.mp4")
        r = c.cortar(FERR, f, 2.0, 8.0, saida, formato="celular", opcoes={"bordas": True, "altura": "1080"})
        n = c.sondar(saida, FERR)
        self.assertEqual((n.video.largura, n.video.altura), (1280, 536))
        self.sincronia_externa(f, saida, r.v0, 0, imagem=False)    # com as barras o quadro branco nao e tao branco
        mantidas = self.saida("barras_mantidas.mp4")
        c.cortar(FERR, f, 2.0, 8.0, mantidas, formato="celular", opcoes={"bordas": False, "altura": "720"})
        n = c.sondar(mantidas, FERR)
        self.assertEqual((n.video.largura, n.video.altura), (1280, 720))

    def test_hdr_vira_sdr(self):
        if "hdr.mkv" not in ARQ or not c.tem_filtro(FERR, "zscale"):
            self.skipTest("sem libx265 ou zscale")
        f = c.sondar(ARQ["hdr.mkv"], FERR)
        self.assertTrue(f.video.hdr())
        saida = self.saida("hdr_celular.mp4")
        c.cortar(FERR, f, 3.0, 7.0, saida, formato="celular", opcoes={"altura": "720"})
        n = c.sondar(saida, FERR)
        self.assertEqual((n.video.codec, n.video.pix_fmt, n.video.cor_transferencia, n.video.cor_primarias),
                         ("h264", "yuv420p", "bt709", "bt709"))
        self.assertFalse(n.video.hdr())

    def test_conferencia_pega_quadro_e_som_fora_do_lugar(self):
        f = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        pc = c.planejar_celular(FERR, f, 12.3, 17.7, {"altura": "720", "audio": 0})
        import copy
        errado = copy.copy(pc)
        errado.s1, errado.e1 = pc.s1 + pc.fd, pc.e1 + pc.fd          # um quadro depois
        arq = self.saida("um_quadro_depois.mp4")
        c.executar(c.comando_celular(FERR, f, errado, arq))
        with self.assertRaises(c.ErroConferencia) as e:
            c.conferir_celular(FERR, f, pc, arq)
        self.assertIn("+1 quadro", str(e.exception))
        arq = self.saida("som_5ms.mp4")
        cmd = c.comando_celular(FERR, f, pc, arq)
        i = cmd.index("-filter_complex")
        n = int(round(float(pc.e1 - pc.s1) * 48000))
        cmd[i + 1] = cmd[i + 1].replace("[a]", ",adelay=delays=5:all=1,atrim=end_sample=%d[a]" % n)
        c.executar(cmd)
        with self.assertRaises(c.ErroConferencia) as e:
            c.conferir_celular(FERR, f, pc, arq)
        self.assertIn("+5.0 ms", str(e.exception))

    def test_tamanho_saida(self):
        self.assertEqual(c.tamanho_saida(720, 480, Fraction(8, 9), (1920, 1080)), (640, 480))     # DVD 4:3
        self.assertEqual(c.tamanho_saida(720, 480, Fraction(32, 27), (1920, 1080)), (854, 480))   # DVD 16:9
        self.assertEqual(c.tamanho_saida(3840, 1608, None, (1920, 1080)), (1920, 804))           # UHD 2,39
        self.assertEqual(c.tamanho_saida(3840, 2160, None, (1280, 720)), (1280, 720))
        self.assertEqual(c.tamanho_saida(3840, 2160, None, None), (3840, 2160))
        self.assertEqual(c.tamanho_saida(1080, 1920, None, (1920, 1080)), (1080, 1920))          # em pe

    def test_comparar_alinhamento(self):
        rng = np.random.default_rng(1)
        ref = rng.uniform(0, 255, (16, 36, 64)).astype(np.float32)
        tr = [(k - 4) * 0.04 for k in range(16)]
        saida = ref[4:12] + rng.normal(0, 2, (8, 36, 64)).astype(np.float32)
        ts = [k * 0.04 for k in range(8)]
        self.assertEqual(c.comparar_alinhamento(saida, ref, ts, tr, 0.04), (0, True))
        self.assertEqual(c.comparar_alinhamento(ref[5:13], ref, ts, tr, 0.04), (1, True))
        parado = np.repeat(ref[:1], 16, axis=0)
        self.assertEqual(c.comparar_alinhamento(parado[:8], parado, ts, tr, 0.04)[1], False)


if __name__ == "__main__":
    unittest.main()
