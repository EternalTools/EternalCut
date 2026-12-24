# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Testes do corte com arquivos de verdade (gerados pelo FFmpeg em tests/midia.py). Precisam do FFmpeg.

Alem da conferencia que o proprio EternalCut faz, aqui a sincronia e medida "de fora": decodificando o trecho como
um player faria, o quadro branco e o bipe de cada segundo tem de ficar exatamente como no filme.

Para usar outro FFmpeg:  ETERNALCUT_FFMPEG=/caminho/ffmpeg  (o ffprobe vem de ETERNALCUT_FFPROBE).
Para reaproveitar os arquivos gerados entre uma rodada e outra: ETERNALCUT_MIDIA=/uma/pasta
"""
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from fractions import Fraction

import numpy as np

import EternalCut_core as c
from tests import midia, sincronia

FERR = c.Ferramentas(ffmpeg=os.environ.get("ETERNALCUT_FFMPEG", "ffmpeg"),
                     ffprobe=os.environ.get("ETERNALCUT_FFPROBE", "ffprobe"))
TEM_FFMPEG = c.ffmpeg_ok(FERR)
PASTA = None
ARQ = {}
SAIDAS = None


def setUpModule():
    global PASTA, ARQ, SAIDAS
    if not TEM_FFMPEG:
        return
    PASTA = os.environ.get("ETERNALCUT_MIDIA") or os.path.join(tempfile.gettempdir(), "eternalcut-midia-teste")
    ARQ = midia.gerar(PASTA)
    SAIDAS = tempfile.mkdtemp(prefix="eternalcut-cortes-")


def tearDownModule():
    if SAIDAS:
        shutil.rmtree(SAIDAS, ignore_errors=True)


def ffprobe_json(caminho, *args):
    p = subprocess.run([FERR.ffprobe, "-v", "error", *args, "-of", "json", caminho], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    return json.loads(p.stdout.decode("utf-8", "replace") or "{}")


@unittest.skipUnless(TEM_FFMPEG, "precisa do FFmpeg")
class Base(unittest.TestCase):
    def cortar(self, nome, S, E, modo="anterior", incluir=None, **kw):
        filme = c.sondar(ARQ[nome], FERR)
        saida = os.path.join(SAIDAS, "%s_%s_%s_%s.mkv" % (os.path.splitext(nome)[0], S, E, modo))
        r = c.cortar(FERR, filme, S, E, saida, modo=modo, incluir=incluir, **kw)
        self.assertTrue(os.path.isfile(saida))
        self.assertFalse(os.path.exists(c.nome_parcial(saida)))
        return filme, r

    def erros_filme(self, filme, fluxo, ate):
        """{pts: arredondamento (ms)} dos pacotes de audio do filme, do comeco ate `ate` s (None se nao da para saber)."""
        pk = c.ler_pacotes(FERR, filme.caminho, None, ate, fluxo=fluxo.idx).get(fluxo.idx, [])
        fase = c.erros_de_arredondamento(pk, fluxo.taxa, fluxo.tb)
        if not fase or fase[1] > fluxo.tb / 2:
            return None            # todos os pacotes tem o mesmo arredondamento (ex.: AC3 de 32 ms): nao muda nada
        return {p.pts: float(e) * 1000 for p, e in zip(pk, fase[0])}

    def conferir_sincronia(self, filme, r, pos_audio=0, minimo=2):
        """
        O quadro branco e o bipe tem de manter a mesma distancia que tinham no filme (decodificando os dois do
        comeco, como um player). A unica diferenca possivel vem do arredondamento dos horarios do MKV (ms): o som e
        ancorado no horario do 1o pacote. O arredondamento do 1o pacote do filme e do trecho e calculado pelos
        horarios do proprio filme, e a diferenca medida tem de ser exatamente essa.
        pos_audio: a faixa de audio do TRECHO (0 = a primeira).
        """
        pf = [pf for pf in r.plano.fluxos if pf.fluxo.tipo == "audio"][pos_audio]
        fa = pf.fluxo                                         # a mesma faixa, no filme
        orig = sincronia.desvios(filme.caminho, filme.video.idx, fa.pos)
        novo = c.sondar(r.saida, FERR)
        trecho = sincronia.desvios(r.saida, novo.video.idx, pos_audio)
        inicio_audio = float(pf.ini - r.plano.origem)
        exato = all((f.tb * 1000).denominator == 1 for f in (fa, filme.video))
        previsto, tolerancia = 0.0, 0.05
        if not exato:
            tolerancia = 1.0       # MP4/TS -> MKV: cada horario vira milissegundo (o audio e o video arredondam)
        else:
            erros = self.erros_filme(filme, fa, float(pf.ini) + 2.0)
            if erros:
                primeiro = c.ler_pacotes(FERR, filme.caminho, None, 1.0, fluxo=fa.idx)[fa.idx][0].pts
                previsto = erros[pf.manter[0].pts] - erros[primeiro]
                self.assertLessEqual(abs(erros[pf.manter[0].pts]), 0.5 + 1e-6, fa.codec)
        conferidos = 0
        for q, d in trecho:
            if q < inicio_audio + 0.1:                         # o 1o pacote de audio e so "aquecimento"
                continue
            t_filme = q + float(r.plano.origem)
            par = [x for x in orig if abs(x[0] - t_filme) < 0.0006]
            self.assertTrue(par, "quadro branco em %.3f (filme %.3f) nao existe no filme" % (q, t_filme))
            self.assertAlmostEqual(d - par[0][1], previsto, delta=tolerancia,
                                   msg="%s: sincronia mudou em %.3f s: filme %.3f ms, trecho %.3f ms (previsto %+.3f)"
                                   % (fa.codec, q, par[0][1], d, previsto))
            conferidos += 1
        self.assertGreaterEqual(conferidos, minimo)
        return conferidos

    def conferir_cobertura(self, r):
        """Nada do que foi marcado ficou de fora (no modo 'anterior')."""
        p = r.plano
        if p.modo == "anterior":
            self.assertLessEqual(p.v0, p.S)
        self.assertTrue(p.vfim >= p.E or p.vfim >= Fraction(c.sondar(p.ref and r.saida or r.saida, FERR).duracao))


class TestH264(Base):
    def test_gop_aberto_completo(self):
        filme, r = self.cortar("h264_aberto.mkv", 12.3, 17.7)
        p = r.plano
        self.assertLessEqual(p.v0, Fraction(123, 10))
        self.assertGreaterEqual(p.vfim, Fraction(177, 10))
        for pos in range(3):                                   # AC3, AAC e FLAC
            self.conferir_sincronia(filme, r, pos)
        novo = c.sondar(r.saida, FERR)
        # as mesmas faixas, na mesma ordem, com os mesmos idiomas, titulos e marcas
        self.assertEqual([(f.tipo, f.codec) for f in novo.fluxos], [(f.tipo, f.codec) for f in filme.fluxos])
        for a, b in zip(filme.fluxos, novo.fluxos):
            self.assertEqual(a.idioma, b.idioma)
            self.assertEqual(a.titulo, b.titulo)
            for k in ("default", "forced", "comment"):
                self.assertEqual(a.disposicao.get(k, 0), b.disposicao.get(k, 0), (a.rotulo(), k))
        # etiquetas de estatistica do filme (que mentiriam no trecho) foram apagadas
        tags_v = {k.upper() for k in novo.video.tags}
        self.assertNotIn("BPS", tags_v)
        self.assertNotIn("NUMBER_OF_FRAMES", tags_v)
        self.assertEqual(novo.tags.get("ETERNALCUT_INICIO"), c.fmt_tempo(p.origem))
        # capitulos que caem no trecho, no horario novo
        caps = novo.capitulos
        self.assertEqual([t for _, _, t in caps], ["Cena da música", "Final"])
        self.assertAlmostEqual(caps[0][0], 0.0, places=3)
        self.assertAlmostEqual(caps[1][0], 16.0 - float(p.origem), places=3)
        # legendas: a fala que ja estava na tela entra no primeiro quadro; a ASS que ja tinha saido nao entra
        srt = subprocess.run([FERR.ffmpeg, "-v", "error", "-i", r.saida, "-map", "0:s:0", "-f", "srt", "-"],
                             stdout=subprocess.PIPE).stdout.decode("utf-8")
        self.assertIn("Fala que já está na tela", srt)
        self.assertIn("Fala no meio do trecho", srt)
        self.assertIn("Fala que passa do fim", srt)
        def hora_srt(x):
            ms = int(round(float(x) * 1000))
            return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
        primeira = srt.split("\n")[1]
        self.assertEqual(primeira, "%s --> %s" % (hora_srt(p.v0 - p.origem), hora_srt(13 - p.origem)))
        ass = subprocess.run([FERR.ffmpeg, "-v", "error", "-i", r.saida, "-map", "0:s:1", "-f", "ass", "-"],
                             stdout=subprocess.PIPE).stdout.decode("utf-8")
        self.assertIn("Duas falas que começam juntas", ass)
        self.assertNotIn("esta termina antes do trecho", ass)
        self.assertIn("No meio", ass)
        # o anexo (fonte) veio junto
        self.assertEqual([f.nome_anexo for f in novo.anexos], ["fonte.ttf"])

    def test_imagem_inteira_identica(self):
        """Todos os quadros do trecho, decodificados, sao identicos aos do filme."""
        filme, r = self.cortar("h264_aberto.mkv", 20.5, 26.0)
        p = r.plano
        orig = c._hashes_quadros(FERR, filme.caminho, 0, p.v0, p.vfim)
        novo = c._hashes_quadros(FERR, r.saida, 0, p.v0 - p.origem, p.vfim - p.origem)
        self.assertEqual(len(orig), p.quadros)
        self.assertEqual(orig, novo)

    def test_comeco_do_arquivo_com_horario_negativo(self):
        filme, r = self.cortar("h264_aberto.mkv", 0.0, 3.0)
        self.assertLess(r.plano.origem, 0)                     # o AAC comeca em -21 ms no filme
        self.assertEqual(r.plano.v0, 0)
        self.conferir_sincronia(filme, r, 0)
        self.conferir_sincronia(filme, r, 1)

    def test_fim_do_arquivo(self):
        filme, r = self.cortar("h264_aberto.mkv", 36.5, 99.0)
        self.assertGreaterEqual(float(r.plano.vfim), filme.duracao - 0.05)
        self.conferir_sincronia(filme, r, 0)

    def test_modo_seguinte(self):
        filme, r = self.cortar("h264_aberto.mkv", 12.3, 17.7, "seguinte")
        self.assertGreaterEqual(r.plano.v0, Fraction(123, 10))
        self.assertTrue(any("DEPOIS do início" in l for l in r.plano.linhas()))
        self.conferir_sincronia(filme, r, 0)

    def test_gop_fechado_pcm(self):
        filme, r = self.cortar("h264_fechado.mkv", 5.5, 9.25)
        pa = r.plano.fluxos[1]
        self.assertGreater(pa.ini + Fraction(1, 10), r.plano.v0)      # PCM nao precisa do pacote de aquecimento
        self.conferir_sincronia(filme, r, 0)

    def test_so_algumas_faixas(self):
        filme = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        filme_, r = self.cortar("h264_aberto.mkv", 12.3, 17.7, incluir=[0, 2])
        novo = c.sondar(r.saida, FERR)
        self.assertEqual([f.codec for f in novo.fluxos], ["h264", "aac"])
        self.conferir_sincronia(filme, r, 0)

    def test_gop_longo(self):
        filme, r = self.cortar("gop_longo.mkv", 45.0, 52.0)
        self.assertLessEqual(r.plano.v0, 45)
        self.assertGreater(r.plano.quadros_antes, 100)            # o quadro-chave fica a ~5 s
        self.conferir_sincronia(filme, r, 0)


class TestOutrosFormatos(Base):
    def test_mpeg2_dvd_entrelacado(self):
        filme, r = self.cortar("mpeg2_dvd.mkv", 10.1, 14.9)
        self.assertTrue(filme.video.entrelacado)
        self.conferir_sincronia(filme, r, 0)

    def test_hevc(self):
        if "hevc.mkv" not in ARQ:
            self.skipTest("FFmpeg sem libx265")
        filme, r = self.cortar("hevc.mkv", 10.1, 14.9)
        self.conferir_sincronia(filme, r, 0)

    def test_vhs_ffv1_exato(self):
        """Video so de quadros completos: o corte comeca e termina exatamente onde foi marcado."""
        filme, r = self.cortar("vhs_ffv1.mkv", Fraction(7007, 1000), Fraction(11011, 1000))
        self.assertEqual(r.plano.v0, Fraction(7007, 1000))
        self.assertEqual(r.plano.quadros_antes, 0)
        self.assertEqual(r.plano.quadros_depois, 0)
        self.assertEqual(r.plano.quadros, 120)
        self.conferir_sincronia(filme, r, 0)

    def test_audios_variados(self):
        filme, r = self.cortar("audios.mkv", 6.2, 12.9)
        for pos, a in enumerate(filme.audios):
            self.conferir_sincronia(filme, r, pos)
        if any(a.codec == "truehd" for a in filme.audios):
            pf = next(pf for pf in r.plano.fluxos if pf.fluxo.codec == "truehd")
            self.assertTrue(pf.manter[0].chave)

    def test_mp4(self):
        filme, r = self.cortar("filme.mp4", 6.2, 12.9)
        self.assertTrue(any("precisão diferente de 1 ms" in a for a in r.plano.avisos))
        self.conferir_sincronia(filme, r, 0)


class TestSeguranca(Base):
    def test_conferencia_pega_deslocamento_errado(self):
        """Se o FFmpeg gravasse os horarios errados, o arquivo nao seria entregue."""
        filme = c.sondar(ARQ["h264_fechado.mkv"], FERR)
        saida = os.path.join(SAIDAS, "errado.mkv")
        original = c.comando_corte

        def estragado(*a, **k):
            cmd = original(*a, **k)
            i = cmd.index("-output_ts_offset")
            cmd[i + 1] = c._dec(Fraction(cmd[i + 1]) + Fraction(40, 1000))     # 40 ms a mais em tudo
            return cmd
        c.comando_corte = estragado
        try:
            with self.assertRaises(c.ErroConferencia) as e:
                c.cortar(FERR, filme, 5.0, 8.0, saida)
        finally:
            c.comando_corte = original
        self.assertFalse(os.path.exists(saida))
        self.assertTrue(os.path.isfile(c.nome_falhou(saida)))
        self.assertIn("sincronia", str(e.exception))

    def test_nao_grava_por_cima_do_filme(self):
        filme = c.sondar(ARQ["h264_fechado.mkv"], FERR)
        with self.assertRaises(c.ErroCorte):
            c.cortar(FERR, filme, 1.0, 2.0, filme.caminho)

    def test_cancelar(self):
        filme = c.sondar(ARQ["gop_longo.mkv"], FERR)
        saida = os.path.join(SAIDAS, "cancelado.mkv")
        cancelar = threading.Event()
        cancelar.set()
        with self.assertRaises(c.Cancelado):
            c.cortar(FERR, filme, 10.0, 60.0, saida, cancelar=cancelar)
        self.assertFalse(os.path.exists(saida))
        self.assertFalse(os.path.exists(c.nome_parcial(saida)))

    def test_recursos(self):
        self.assertEqual(c.checar_recursos(FERR), [])


class TestPrevias(Base):
    def test_previa_do_plano_igual_ao_corte(self):
        filme = c.sondar(ARQ["gop_longo.mkv"], FERR)
        previa = c.montar_plano(FERR, filme, 31.0, 62.0, previa=True)
        completo = c.montar_plano(FERR, filme, 31.0, 62.0, com_hash=False)
        self.assertFalse(previa.completo)
        self.assertEqual((previa.v0, previa.vfim, previa.origem), (completo.v0, completo.vfim, completo.origem))

    def test_onda(self):
        filme = c.sondar(ARQ["h264_fechado.mkv"], FERR)
        env = c.ler_onda(FERR, filme, 0)
        self.assertAlmostEqual(len(env) / c.PONTOS_POR_S, filme.duracao, delta=0.1)
        pico = np.abs(env).max(axis=1)
        for s in range(1, 29):                       # o bipe de cada segundo cai no ponto certo (10 ms)
            self.assertGreater(pico[s * 100], 0.5, s)
            self.assertLess(pico[s * 100 - 3], 0.2, s)
        parte = c.ler_onda(FERR, filme, 0, inicio=12.0)    # continuar do meio: o mesmo tempo
        self.assertGreater(np.abs(parte[0]).max(), 0.5)
        self.assertLess(np.abs(parte[3]).max(), 0.2)

    def test_quadro_png(self):
        filme = c.sondar(ARQ["mpeg2_dvd.mkv"], FERR)
        png = c.quadro_png(FERR, filme, 10.010, 320)
        self.assertTrue(png.startswith(b"\x89PNG"))
        largura = int.from_bytes(png[16:20], "big")
        altura = int.from_bytes(png[20:24], "big")
        self.assertEqual((largura, altura), (320, 240))       # DVD 720x480 com proporcao 4:3

    def test_indice_video(self):
        filme = c.sondar(ARQ["h264_aberto.mkv"], FERR)
        pk = c.indice_video(FERR, filme.caminho, 0, 10.0, 20.0)
        chaves = sorted(p.pts for p in pk if p.chave)
        self.assertTrue(chaves)
        self.assertTrue(all((b - a) in (2002, 2003, 2001) for a, b in zip(chaves, chaves[1:])), chaves)


if __name__ == "__main__":
    unittest.main()
