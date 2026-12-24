# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Testes da janela, sem tela (QT_QPA_PLATFORM=offscreen) e com uma placa de som falsa. Precisam do FFmpeg.
Abrem um filme de teste, esperam a onda, marcam um trecho como a pessoa faria, conferem o que a janela mostra,
andam quadro a quadro, tocam e salvam.
"""
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from fractions import Fraction

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtMultimedia import QAudio
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

import EternalCut_core as core
import EternalCut_gui as gui
from tests import midia

APP = QApplication.instance() or QApplication([])
FERR = core.Ferramentas(ffmpeg=os.environ.get("ETERNALCUT_FFMPEG", "ffmpeg"),
                        ffprobe=os.environ.get("ETERNALCUT_FFPROBE", "ffprobe"))
TEM = core.ffmpeg_ok(FERR)


class SaidaFalsa:
    """Imita o QAudioSink: 'toca' os bytes em tempo real, sem placa de som."""

    def __init__(self):
        self.bps = gui.ReprodutorAudio.BYTES_POR_SEGUNDO
        self.capacidade = self.bps // 4
        self.escrito, self.t0, self.dados, self.parou, self.volume = 0, None, bytearray(), False, 1.0

    def setVolume(self, v):
        self.volume = v

    def start(self):
        self.t0 = time.monotonic()
        return self

    def write(self, b):
        self.dados += b
        self.escrito += len(b)
        return len(b)

    def _consumido(self):
        return min(self.escrito, int((time.monotonic() - self.t0) * self.bps)) if self.t0 else 0

    def bytesFree(self):
        return self.capacidade - (self.escrito - self._consumido())

    def processedUSecs(self):
        return int(self._consumido() / self.bps * 1e6)

    def state(self):
        return QAudio.State.IdleState if self._consumido() >= self.escrito else QAudio.State.ActiveState

    def stop(self):
        self.parou = True


def esperar(cond, limite=40.0):
    fim = time.monotonic() + limite
    while time.monotonic() < fim:
        APP.processEvents()
        if cond():
            return True
        time.sleep(0.01)
    return False


def clicar(w, x, y, botao=Qt.MouseButton.LeftButton, arrastar_ate=None):
    def ev(tipo, px, botoes):
        return QMouseEvent(tipo, QPointF(px, y), QPointF(w.mapToGlobal(QPoint(int(px), int(y)))), botao, botoes,
                           Qt.KeyboardModifier.NoModifier)
    from PySide6.QtCore import QEvent
    APP.sendEvent(w, ev(QEvent.Type.MouseButtonPress, x, botao))
    if arrastar_ate is not None:
        for k in range(1, 6):
            APP.sendEvent(w, ev(QEvent.Type.MouseMove, x + (arrastar_ate - x) * k / 5, botao))
        x = arrastar_ate
    APP.sendEvent(w, ev(QEvent.Type.MouseButtonRelease, x, Qt.MouseButton.NoButton))


@unittest.skipUnless(TEM, "precisa do FFmpeg")
class TestJanela(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pasta = os.environ.get("ETERNALCUT_MIDIA") or os.path.join(tempfile.gettempdir(), "eternalcut-midia-teste")
        cls.arq = midia.gerar(cls.pasta, so={"h264_aberto.mkv", "vhs_ffv1.mkv", "mpeg2_dvd.mkv"})
        cls.saidas = tempfile.mkdtemp(prefix="eternalcut-gui-")
        cls.cache_antigo = core.CACHE_DIR
        core.CACHE_DIR = core.Path(cls.saidas) / "cache"

    @classmethod
    def tearDownClass(cls):
        core.CACHE_DIR = cls.cache_antigo
        shutil.rmtree(cls.saidas, ignore_errors=True)

    def setUp(self):
        self.j = gui.Janela()
        self.j.ferr = FERR
        self.j.leitor.ferr = FERR
        self.j.indice.ferr = FERR
        self.j.player._fabrica = SaidaFalsa
        self.j.resize(1300, 850)
        self.j.show()
        APP.processEvents()

    def tearDown(self):
        self.j.close()
        APP.processEvents()

    def abrir(self, nome="h264_aberto.mkv"):
        self.j.abrir(self.arq[nome])
        self.assertIsNotNone(self.j.filme)
        self.assertTrue(esperar(lambda: self.j.onda.env is not None and self.j.onda.lido_ate is None),
                        "a onda nao terminou de carregar")

    def test_abrir_e_onda(self):
        self.abrir()
        j = self.j
        self.assertEqual(j.cb_onda.count(), 3)
        self.assertEqual(j.lista_faixas.count(), len(j.filme.fluxos))
        n = j.onda.env[2]
        self.assertAlmostEqual(n / core.PONTOS_POR_S, j.filme.duracao, delta=0.2)
        # a segunda vez vem do cache (na hora)
        j.abrir(self.arq["h264_aberto.mkv"])
        t = time.monotonic()
        self.assertTrue(esperar(lambda: j.onda.env is not None and j.onda.lido_ate is None, 5))
        self.assertLess(time.monotonic() - t, 3)

    def test_marcar_arrastando_e_plano(self):
        self.abrir()
        j, o = self.j, self.j.onda
        o.ver(10.0, 20.0)
        self.assertTrue(esperar(lambda: 0 in j.blocos, 30), "a lista de quadros nao chegou")
        APP.processEvents()
        y = o.TOPO + 40
        clicar(o, o._x(12.3), y, arrastar_ate=o._x(17.7))
        self.assertIsNotNone(j.sel)
        s, e = j.sel
        # grudou nos quadros: o inicio e o comeco de um quadro de verdade
        ts = j.blocos[0][0]
        self.assertTrue(np.any(np.abs(ts - float(s)) < 1e-6), float(s))
        self.assertTrue(np.any(np.abs(ts - float(e)) < 1e-6), float(e))
        self.assertTrue(esperar(lambda: j.plano is not None, 30), j.lb_plano.toolTip())
        p = j.plano
        self.assertLessEqual(p.v0, s)
        self.assertGreaterEqual(p.vfim, e)
        self.assertIn("Vídeo:", j.lb_plano.toolTip())
        self.assertIsNotNone(o.corte)
        self.assertTrue(j.b_salvar.isEnabled())

    def test_digitar_tempo_e_quadros(self):
        self.abrir()
        j = self.j
        j.ed_inicio.setText("0:00:12,3")
        j._digitou(0)
        j.ed_fim.setText("17.7")
        j._digitou(1)
        self.assertTrue(esperar(lambda: j.plano is not None and not j._sel_aproximada, 30))
        s, e = j.sel
        fps = Fraction(24000, 1001)
        self.assertLessEqual(float(s), 12.3)
        self.assertGreater(float(s) + float(1 / fps), 12.3)               # o quadro que estava na tela em 12,3 s
        self.assertGreaterEqual(float(e), 17.7)
        self.assertLess(float(e) - float(1 / fps), 17.7)
        # andar quadro a quadro e pular para o quadro-chave
        j.mover_cabeca(float(s))
        t0 = j._cabeca()
        j.passo_quadro(1)
        self.assertAlmostEqual(j._cabeca() - t0, float(1 / fps), delta=0.0015)
        j.passo_chave(-1)
        self.assertTrue(esperar(lambda: j.quadro_de(j._cabeca()) is not None, 10))
        ts, ks = j._quadros_em_volta(j._cabeca())
        i = int(np.searchsorted(ts, j._cabeca()))
        self.assertTrue(ks[i], "nao parou num quadro-chave")
        # a imagem do quadro aparece
        self.assertTrue(esperar(lambda: j.previa._img is not None and not j.previa._img.isNull(), 20))

    def test_tocar(self):
        self.abrir()
        j = self.j
        j.mover_cabeca(5.0)
        j.acao_tocar()
        self.assertTrue(j.player.tocando())
        self.assertTrue(esperar(lambda: j._cabeca() > 5.4, 10))
        self.assertTrue(esperar(lambda: j.previa._img is not None, 10))
        j.acao_tocar()                                       # para
        self.assertFalse(j.player.tocando())
        # ouvir o trecho para sozinho no fim
        j.definir_selecao(8.0, 8.6)
        j.acao_ouvir_trecho()
        self.assertTrue(esperar(lambda: not j.player.tocando(), 10))
        self.assertAlmostEqual(j.player.tempo_atual(), 8.6, delta=0.15)

    def test_salvar(self):
        self.abrir("vhs_ffv1.mkv")
        j = self.j
        j.definir_selecao(Fraction(7007, 1000), Fraction(11011, 1000))
        self.assertTrue(esperar(lambda: j.plano is not None, 30))
        saida = os.path.join(self.saidas, "trecho_gui.mkv")
        orig_dialogo, orig_box = QFileDialog.getSaveFileName, QMessageBox.exec
        QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (saida, ""))
        QMessageBox.exec = lambda self_: 0
        try:
            j.acao_salvar()
            self.assertTrue(esperar(lambda: j.tarefa is None and os.path.isfile(saida), 60))
        finally:
            QFileDialog.getSaveFileName, QMessageBox.exec = orig_dialogo, orig_box
        texto = j.registro.toPlainText()
        self.assertIn("Conferido:", texto)
        self.assertIn("idênticos aos do filme", texto)
        novo = core.sondar(saida, FERR)
        self.assertAlmostEqual(novo.duracao, 4.004, delta=0.05)

    def test_lista(self):
        self.abrir()
        j = self.j
        j.definir_selecao(2.0, 4.0)
        j.acao_adicionar()
        j.definir_selecao(20.0, 22.5)
        j.acao_adicionar()
        self.assertEqual(j.tab_trechos.rowCount(), 2)
        j._carregar_trecho(0)
        self.assertEqual(float(j.sel[0]), 2.0)
        j.tab_trechos.selectRow(0)
        j._remover_trecho()
        self.assertEqual(len(j.trechos), 1)

    def test_salvar_mp4_celular(self):
        self.abrir()
        j = self.j
        j.r_celular.setChecked(True)
        j.cb_altura.setCurrentIndex(j.cb_altura.findData("720"))
        j.definir_selecao(Fraction(12262, 1000), Fraction(14765, 1000))
        self.assertTrue(esperar(lambda: "MP4 para celular" in j.lb_plano.toolTip(), 10), j.lb_plano.toolTip())
        self.assertIn("EXATAMENTE", j.lb_plano.toolTip())
        self.assertFalse(j.caixa_modo.isEnabled())                 # quadro-chave nao importa aqui
        self.assertIn("Dublagem", j.lb_formato.toolTip())             # o audio que esta sendo ouvido
        saida = os.path.join(self.saidas, "trecho_gui_celular.mp4")
        orig_dialogo, orig_box = QFileDialog.getSaveFileName, QMessageBox.exec
        QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (saida, ""))
        QMessageBox.exec = lambda self_: 0
        try:
            j.acao_salvar()
            self.assertTrue(esperar(lambda: j.tarefa is None and os.path.isfile(saida), 120), j.registro.toPlainText())
        finally:
            QFileDialog.getSaveFileName, QMessageBox.exec = orig_dialogo, orig_box
        texto = j.registro.toPlainText()
        self.assertIn("nenhum quadro a mais ou a menos", texto)
        novo = core.sondar(saida, FERR)
        self.assertEqual([f.codec for f in novo.fluxos], ["h264", "aac"])
        j.r_mkv.setChecked(True)

    def test_quadro_exato_e_o_padrao(self):
        # 1.7: quem vinha do 1.6 (modo "anterior" guardado) passa uma vez para o quadro exato
        cfg = self.j.cfg
        cfg.setValue("modo", "anterior")
        cfg.remove("modo_1_7")
        self.j.close()
        self.setUp()
        self.assertTrue(self.j.r_exato.isChecked())
        self.assertEqual(self.j._modo(), "exato")
        # depois disso vale a escolha da pessoa
        self.j.r_anterior.setChecked(True)
        self.j.close()
        self.setUp()
        self.assertTrue(self.j.r_anterior.isChecked())
        self.j.r_exato.setChecked(True)

    def test_salvar_quadro_exato(self):
        self.abrir("mpeg2_dvd.mkv")
        j = self.j
        j.r_mkv.setChecked(True)
        j.r_exato.setChecked(True)
        S, E = Fraction(219 * 1001, 30000), Fraction(461 * 1001, 30000)     # quadros 219 a 460 (o 219 nao e chave)
        j.definir_selecao(S, E)
        self.assertTrue(esperar(lambda: j.plano is not None and "EXATAMENTE" in j.lb_plano.toolTip(), 30),
                        j.lb_plano.toolTip())
        self.assertIn("Recodificados na qualidade máxima", j.lb_plano.toolTip())
        self.assertAlmostEqual(j.onda.corte[0], float(j.sel[0]), places=5)     # o corte cai no que foi marcado
        self.assertAlmostEqual(j.onda.corte[1], float(j.sel[1]), places=5)
        saida = os.path.join(self.saidas, "trecho_gui_exato.mkv")
        orig_dialogo, orig_box = QFileDialog.getSaveFileName, QMessageBox.exec
        QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (saida, ""))
        QMessageBox.exec = lambda self_: 0
        try:
            j.acao_salvar()
            self.assertTrue(esperar(lambda: j.tarefa is None and os.path.isfile(saida), 120), j.registro.toPlainText())
        finally:
            QFileDialog.getSaveFileName, QMessageBox.exec = orig_dialogo, orig_box
        texto = j.registro.toPlainText()
        self.assertIn("Conferido: quadro exato", texto)
        novo = core.sondar(saida, FERR)
        n = int(subprocess.run([FERR.ffprobe, "-v", "error", "-count_packets", "-select_streams", "v",
                                "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", saida],
                               capture_output=True, text=True).stdout.strip().strip(","))
        self.assertEqual(n, int(round(float(j.sel[1] - j.sel[0]) * 30000 / 1001)))   # nem um a mais ou a menos
        self.assertEqual([f.tipo for f in novo.fluxos], ["video", "audio"])

    def test_quadro_exato_indisponivel_avisa(self):
        self.abrir("h264_aberto.mkv")                  # H.264 com quadros B
        j = self.j
        j.r_mkv.setChecked(True)
        j.r_exato.setChecked(True)
        j.definir_selecao(Fraction(5300, 1000), Fraction(9000, 1000))
        self.assertTrue(esperar(lambda: j.plano is not None and "indisponível" in j.lb_plano.toolTip(), 30),
                        j.lb_plano.toolTip())
        self.assertIn("quadros B", j.lb_plano.toolTip())

    def test_mp4_sem_perda_recusa_dvd(self):
        self.abrir("mpeg2_dvd.mkv")
        j = self.j
        j.r_mp4.setChecked(True)
        self.assertIn("mpeg2video", j.lb_formato.toolTip())
        j.r_mkv.setChecked(True)

    def test_onda_le_primeiro_onde_esta_olhando(self):
        core.limpar_cache()
        j = self.j
        j.leitor.segurar()                                   # nada e lido antes de escolher onde olhar
        j.abrir(self.arq["h264_aberto.mkv"])
        j.onda.ver(30.0, 34.0)
        j.mover_cabeca(31.0)
        C = j.leitor.pedaco()
        j.leitor.soltar()
        k = int(31.0 // C)
        o = j.leitor._onda
        self.assertTrue(esperar(lambda: not o.falta(0, k * C * 100, (k + 1) * C * 100), 30))
        # o primeiro pedaco lido foi o da linha azul (e todas as faixas vieram juntas)
        for p in range(len(j.filme.audios)):
            self.assertFalse(o.falta(p, k * C * 100, min(o.n, (k + 1) * C * 100)), p)
        self.assertTrue(esperar(lambda: j.onda.env is not None and j.onda.lido_ate is None, 40))
        t = time.monotonic()
        j.cb_onda.setCurrentIndex(2)                         # outra faixa: ja esta lida
        APP.processEvents()
        self.assertTrue(esperar(lambda: j.onda.env is not None and j.onda.lido_ate is None, 3))
        self.assertLess(time.monotonic() - t, 2)
        # os quadros-chave do filme inteiro vieram do indice do MKV
        self.assertIsNotNone(j.onda.chaves)
        self.assertEqual(len(j.onda.chaves), 20)

    def test_passo_chave_pelo_indice(self):
        self.abrir()
        j = self.j
        j.mover_cabeca(13.0)
        j.passo_chave(1)
        self.assertAlmostEqual(j._cabeca(), 14.014, delta=0.002)
        j.passo_chave(-1)
        self.assertAlmostEqual(j._cabeca(), 12.012, delta=0.002)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(TEM, "precisa do FFmpeg")
class TestSoOShowNaJanela(unittest.TestCase):
    """1.6: a coluna "O que é" e a opção Só o show, com uma lista de intervalos feita à mão."""

    def setUp(self):
        import EternalCut_anuncios as A
        self.A = A
        self.j = gui.Janela()
        self.j.resize(1300, 850)
        self.j.show()
        APP.processEvents()

    def tearDown(self):
        self.j.close()
        APP.processEvents()

    def test_tipo_e_opcao(self):
        A, j = self.A, self.j
        an = A.Analise(caminho="x.mkv", duracao=300.0, fps=29.97)
        an.blocos = [A.Bloco(ini=10.0, fim=40.0, certeza="certo", motivo="2 comerciais"),
                     A.Bloco(ini=250.0, fim=258.0, certeza="provavel", tipo="fora", sub="encerramento",
                             motivo="fora do show"),
                     A.Bloco(ini=258.0, fim=300.0, certeza="provavel", tipo="fora", sub="noticiario",
                             motivo="fora do show")]
        j.analise = an
        j._mostrar_propagandas()
        self.assertEqual(j.tab_cm.columnCount(), 7)
        self.assertEqual(j.tab_cm.item(0, 4).text(), "propaganda")
        self.assertEqual(j.tab_cm.item(2, 4).text(), "noticiário")
        j.cb_so_show.setChecked(True)
        j.cb_so_show.setChecked(False)
        self.assertEqual([b.ativo for b in an.blocos], [True, False, False])
        self.assertEqual(j.tab_cm.item(1, 0).checkState(), Qt.CheckState.Unchecked)
        j.cb_so_show.setChecked(True)
        self.assertEqual([b.ativo for b in an.blocos], [True, True, True])
        self.assertIn("3 intervalos", j.lb_propagandas.toolTip())
