# SPDX-License-Identifier: MIT
# EternalCut - Copyright (C) 2026 Moguel0818 e colaboradores / and contributors
# -*- coding: utf-8 -*-
"""
EternalCut - salvar trechos de filmes (MKV) sem perder nenhuma qualidade. Programa irmao do EternalDub.

Janela:
  * esquerda ...... a imagem do filme no ponto escolhido (o quadro exato) ou enquanto toca
  * direita ....... o trecho (inicio e fim com milissegundos, onde o corte vai cair de verdade), as faixas que
                    entram, a lista de trechos e o registro
  * embaixo ....... a onda do filme inteiro: roda do mouse = zoom; arrastar = marcar um trecho; arrastar as bordas
                    amarelas = ajustar; clicar = escolher o ponto (linha azul); Espaco = ouvir dali.
                    Com zoom, aparecem os quadros (tracinhos) e os quadros-chave (laranja).

O corte e feito no EternalCut_core.py (copia dos pacotes, sem recodificar, e conferencia pacote por pacote).
Requisitos: Python 3.9+, numpy, PySide6, FFmpeg.
"""
import html
import math
import os
import queue
import re
import subprocess
import sys
import threading
import time
import traceback
from collections import deque
from fractions import Fraction
from pathlib import Path
from EternalCut_idioma import _t, seletor_de_idioma

try:
    from PySide6.QtCore import Qt, QObject, QPoint, QRect, QSettings, QSize, QThread, QTimer, QUrl, Signal
    from PySide6.QtGui import (QAction, QBrush, QColor, QDesktopServices, QFont, QIcon, QImage, QKeySequence, QPainter,
                               QPixmap,
                               QPalette, QPen, QPolygon)
    from PySide6.QtWidgets import (QAbstractItemView, QApplication, QButtonGroup, QCheckBox, QComboBox, QDialog,
                                   QDialogButtonBox, QFileDialog, QFormLayout, QGridLayout, QGroupBox, QHBoxLayout,
                                   QHeaderView, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
                                   QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QRadioButton, QScrollArea,
                                   QSizePolicy, QSpinBox, QSplitter, QStyle, QTableWidget, QTableWidgetItem,
                                   QTabWidget, QToolBar, QToolButton, QVBoxLayout, QWidget)
except ImportError:
    print(_t("Falta o PySide6:   python -m pip install PySide6 numpy"))
    sys.exit(1)

try:                                    # tocar o som (se este Qt nao tiver audio, o resto funciona)
    from PySide6.QtMultimedia import QAudio, QAudioFormat, QAudioSink, QMediaDevices
    TEM_AUDIO = True
except Exception:
    TEM_AUDIO = False

import numpy as np

VERSAO = "1.8.1"
NOME_APP = "EternalCut"
URL_PROJETO = "https://github.com/EternalTools/EternalCut"
AUTOR = "Moguel0818"
LICENCA = "MIT"

try:
    import EternalCut_core as core
    ERRO_ARQUIVOS = None if getattr(core, "VERSAO_NUCLEO", None) == VERSAO else (
        _t("EternalCut_core.py (versão %s) e EternalCut_gui.py (versão %s) não combinam: %s")
        % (getattr(core, "VERSAO_NUCLEO", "?"), VERSAO, getattr(core, "__file__", "?")))
except ModuleNotFoundError as _e:
    core = None
    ERRO_ARQUIVOS = _t("Falta o arquivo EternalCut_core.py ao lado do EternalCut_gui.py (%s).") % _e

try:                                    # tirar as propagandas (1.2)
    import EternalCut_anuncios as anuncios
except ModuleNotFoundError as _e:
    anuncios = None
    if ERRO_ARQUIVOS is None:
        ERRO_ARQUIVOS = _t("Falta o arquivo EternalCut_anuncios.py ao lado do EternalCut_gui.py (%s).") % _e


# ---------- textos minimos (igual em todos os apps EternalTools): rotulo curto na tela, detalhe no hover
def ui_dica(texto):
    """Tooltip que quebra linha: o Qt so quebra texto rico."""
    t = texto or ""
    if not t or re.search(r"<(b|br|i|span|p|h\d|a|div|qt|table)\b", t):
        return t
    return "<qt>%s</qt>" % html.escape(t, quote=False).replace("\n", "<br>")


def ui_curto(w, texto, detalhe=""):
    """Texto curto no widget; o texto completo vai para o hover e para o leitor de tela."""
    (w.setTitle if hasattr(w, "setTitle") else w.setText)(texto)
    w.setToolTip(ui_dica(detalhe))
    w.setAccessibleName(re.sub(r"<[^>]+>", " ", detalhe).strip() if detalhe else "")
    return w


def ui_rotulo(texto, detalhe=""):
    """Rotulo de formulario (QLabel) curto, com o completo no hover."""
    return ui_curto(QLabel(), texto, detalhe)


def ui_opcao(cb, texto, dado=None, detalhe=""):
    """Item curto num QComboBox, com o completo no hover do item."""
    cb.addItem(texto, dado)
    if detalhe:
        cb.setItemData(cb.count() - 1, ui_dica(detalhe), Qt.ItemDataRole.ToolTipRole)


def ui_info(detalhe):
    """O lugar de um paragrafo de explicacao: so um "i" com o texto no hover."""
    lb = ui_curto(QLabel(), "ⓘ", detalhe)
    lb.setStyleSheet("color:#9aa0b4;")
    return lb


def aba_registro(abas, indice, log, nome=_t("Registro")):
    """A aba do registro mostra quantas linhas tem (o texto todo fica dentro dela)."""
    def conta(*_):
        n = 0 if log.document().isEmpty() else log.document().blockCount()
        abas.setTabText(indice, "%s · %d" % (nome, n) if n else nome)
    log.document().blockCountChanged.connect(conta)
    conta()


def registro_compacto(log, nome=_t("Registro")):
    """Registro de uma janela: contador + ultima linha; a seta abre tudo e o ⧉ copia. Abre sozinho num erro."""
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    abre = QToolButton()
    abre.setAutoRaise(True)
    abre.setCheckable(True)
    abre.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    ultima = QLabel()
    ultima.setStyleSheet("color:#9aa0b4;")
    ultima.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    copia = QToolButton()
    copia.setAutoRaise(True)
    ui_curto(copia, "⧉", _t("Copiar o registro"))
    copia.clicked.connect(lambda: QApplication.clipboard().setText(log.toPlainText()))
    h.addWidget(abre)
    h.addWidget(ultima, 1)
    h.addWidget(copia)

    def atualiza(*_):
        doc = log.document()
        n = 0 if doc.isEmpty() else doc.blockCount()
        texto = doc.lastBlock().text().strip() if n else ""
        ui_curto(abre, "%s · %d" % (nome, n) if n else nome, _t("Abrir ou fechar o registro"))
        ultima.setText("" if abre.isChecked() else texto)
        ultima.setToolTip(ui_dica(texto))
        copia.setEnabled(n > 0)
        if not abre.isChecked() and re.search(r"ERRO|FALHOU|Traceback", texto):
            abre.setChecked(True)

    def alterna(sim):
        abre.setArrowType(Qt.ArrowType.DownArrow if sim else Qt.ArrowType.RightArrow)
        log.setVisible(sim)
        atualiza()
    abre.toggled.connect(alterna)
    log.textChanged.connect(atualiza)
    alterna(False)
    return w


def fmt(t):
    return core.fmt_tempo(t)


def fmt_curto(t):
    """Para a regua: 1:02:03 (ou 1:02:03.5 com muito zoom)."""
    t = float(t)
    sinal = "-" if t < 0 else ""
    t = abs(t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    if abs(s - round(s)) > 1e-6:
        txt = "%d:%02d:%06.3f" % (h, m, s)
        txt = txt.rstrip("0").rstrip(".")
    else:
        txt = "%d:%02d:%02d" % (h, m, round(s))
    return sinal + txt


# ============================================================ tarefas em segundo plano
class Tarefa(QThread):
    """Roda fn(msg, prog, cancelar) numa linha de execucao propria (o corte)."""
    ok = Signal(object)
    erro = Signal(str)
    msg = Signal(str)
    prog = Signal(int)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn
        self.cancelar = threading.Event()

    def run(self):
        try:
            self.ok.emit(self.fn(self.msg.emit, self.prog.emit, self.cancelar))
        except core.Cancelado:
            self.erro.emit("__cancelado__")
        except core.ErroConferencia as e:
            self.erro.emit("__conferencia__" + str(e))
        except core.ErroCorte as e:
            self.erro.emit("__corte__" + str(e))
        except Exception:
            self.erro.emit(traceback.format_exc())


class Ultimo(QObject):
    """
    Roda um pedido de cada vez numa linha de execucao; se chegarem varios enquanto um roda, so o ULTIMO e feito
    depois (a previa do quadro e a do plano mudam a cada movimento do mouse; so a mais recente interessa).
    """
    pronto = Signal(int, object)
    falhou = Signal(int, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cond = threading.Condition()
        self._pedido = None
        self._n = 0
        self._fim = False
        self._cancelar = threading.Event()
        threading.Thread(target=self._trabalhar, daemon=True).start()

    def pedir(self, fn):
        """fn(cancelar) -> resultado. Devolve o numero do pedido (o resultado chega com ele)."""
        with self._cond:
            self._n += 1
            self._pedido = (self._n, fn)
            self._cancelar.set()                    # o que esta rodando nao interessa mais
            self._cond.notify()
            return self._n

    def encerrar(self):
        with self._cond:
            self._fim = True
            self._cancelar.set()
            self._cond.notify()

    def _trabalhar(self):
        while True:
            with self._cond:
                while self._pedido is None and not self._fim:
                    self._cond.wait()
                if self._fim:
                    return
                n, fn = self._pedido
                self._pedido = None
                self._cancelar = cancelar = threading.Event()
            try:
                r = fn(cancelar)
                if not cancelar.is_set():
                    self.pronto.emit(n, r)
            except core.Cancelado:
                pass
            except Exception as e:
                if not cancelar.is_set():
                    self.falhou.emit(n, str(e) or traceback.format_exc())


class LeitorOnda(QObject):
    """
    Le a onda do filme AOS PEDACOS numa linha de execucao propria, nesta ordem:
      1. o pedaco da linha azul e os que estao na tela (a onda de onde a pessoa esta olhando aparece logo);
      2. num arquivo grande (> 8 GB), um "esboco" do filme inteiro: 2 s a cada tanto;
      3. o resto, em ordem, a partir de onde a pessoa esta (ler em ordem e o mais rapido para o disco).
    Todas as faixas de audio (ate 8) saem da mesma leitura: trocar a faixa da onda nao le o arquivo de novo.
    O que ja foi lido fica no cache, aos pedacos: fechar e abrir de novo continua de onde parou.
    segurar()/soltar(): espera entre um pedaco e outro (enquanto le os quadros ou mostra uma previa);
    pausar()/continuar(): para na hora (o disco fica so para o corte).
    """
    mudou = Signal(str)                 # caminho: chegou um pedaco
    falhou = Signal(str, str)           # caminho, erro
    GRANDE = 8e9

    def __init__(self, ferr, parent=None):
        super().__init__(parent)
        self.ferr = ferr
        self._cond = threading.Condition()
        self._filme = self._onda = None
        self._pos = 0
        self._foco = None                       # (a, b, cabeca)
        self._segurar = 0
        self._parado = False
        self._fim = False
        self._multi = True
        self._falhos = set()
        self._seq = 0
        self._cancelar = threading.Event()
        self._salvo = time.monotonic()
        self._ocioso = True
        threading.Thread(target=self._trabalhar, daemon=True).start()

    # ---- da janela
    def abrir(self, filme, pos=0):
        self.parar()
        onda = core.OndaFilme.carregar(filme, core.identidade_ffmpeg(self.ferr)) if filme.audios else None
        with self._cond:
            self._filme, self._onda, self._pos = filme, onda, pos
            self._multi, self._falhos, self._seq, self._foco = True, set(), 0, None
            C = self.pedaco()
            self._esboco = []
            if filme.tamanho > self.GRANDE and onda is not None:
                n = max(1, int(math.ceil(filme.fim() / C)))
                passo = max(1, int(math.ceil(n / 120.0)))
                self._esboco = [(c * C + C / 2.0 - 1.0, 2.0) for c in range(0, n, passo)]
            self._cond.notify_all()

    def pedaco(self):
        """Segundos por pedaco: ~150 MB de arquivo (20 s num UHD, 5 min num arquivo pequeno)."""
        f = self._filme
        if f is None:
            return 60.0
        return float(min(300, max(20, int(150e6 / max(1.0, f.bytes_por_s())))))

    def faixa(self, pos):
        with self._cond:
            self._pos = pos
            self._cond.notify_all()

    def focar(self, a, b, cabeca):
        with self._cond:
            self._foco = (float(a), float(b), float(cabeca))
            self._cond.notify_all()

    def onda(self, pos):
        o = self._onda
        if o is None or pos >= o.k:
            return None
        return o.de(pos)

    def fracao(self, pos):
        o = self._onda
        return o.fracao(pos) if o is not None and pos < o.k else 1.0

    def lendo(self):
        return not self._ocioso

    def segurar(self):
        with self._cond:
            self._segurar += 1

    def soltar(self):
        with self._cond:
            self._segurar = max(0, self._segurar - 1)
            self._cond.notify_all()

    def pausar(self):
        with self._cond:
            self._parado = True
            self._cancelar.set()

    def continuar(self):
        with self._cond:
            self._parado = False
            self._cond.notify_all()

    def parar(self):
        """Fecha o filme (guarda o que ja leu)."""
        with self._cond:
            onda = self._onda
            self._filme = self._onda = None
            self._cancelar.set()
        if onda is not None:
            onda.guardar()

    def encerrar(self):
        self.parar()
        with self._cond:
            self._fim = True
            self._cond.notify_all()

    # ---- a ordem de leitura
    def _proximo(self):
        f, o = self._filme, self._onda
        if f is None or o is None:
            return None
        pos = min(self._pos, o.k - 1)
        C = self.pedaco()
        fim = f.fim()
        n = max(1, int(math.ceil(fim / C)))
        posicoes = core.faixas_onda(f, pos) if self._multi else [pos]

        def falta(T, D):
            return (T, D) not in self._falhos and o.falta(pos, T * core.PONTOS_POR_S, (T + D) * core.PONTOS_POR_S)

        def pedaco(c):
            T = c * C
            return (T, min(C, math.ceil(round((fim - T) * core.PONTOS_POR_S, 6)) / core.PONTOS_POR_S))
        alvo = []
        if self._foco is not None:
            a, b, cab = self._foco
            alvo.append(int(max(0.0, cab) // C))
            if b - a <= 10 * C:                      # so quando a tela mostra um pedaco do filme (com zoom)
                meio = (a + b) / 2
                vis = range(max(0, int(a // C)), min(n, int(b // C) + 1))
                alvo += sorted(vis, key=lambda c: abs((c + 0.5) * C - meio))
        for c in alvo:
            if 0 <= c < n and falta(*pedaco(c)):
                return pedaco(c) + (posicoes,)
        for T, D in self._esboco:
            if T + D <= fim and falta(T, D):
                return (T, D, posicoes)
        if self._foco is not None:
            self._seq = max(0, min(n - 1, int(max(0.0, self._foco[2]) // C)))
        for k in range(n):
            c = (self._seq + k) % n
            if falta(*pedaco(c)):
                return pedaco(c) + (posicoes,)
        return None

    def _trabalhar(self):
        while True:
            with self._cond:
                while True:
                    if self._fim:
                        return
                    job = None
                    if not self._parado and not self._segurar:
                        job = self._proximo()
                    if job is not None:
                        break
                    self._ocioso = True
                    if self._onda is not None and self._onda.mudou and time.monotonic() - self._salvo > 2:
                        self._onda.guardar()
                        self._salvo = time.monotonic()
                    self._cond.wait(0.5)
                self._ocioso = False
                filme, onda = self._filme, self._onda
                self._cancelar = cancelar = threading.Event()
            T, D, posicoes = job
            try:
                r = core.ler_onda_regiao(self.ferr, filme, posicoes, T, D, cancelar)
            except core.Cancelado:
                continue
            except Exception as e:
                with self._cond:
                    if self._onda is onda:
                        if self._multi and len(posicoes) > 1:
                            self._multi = False          # uma faixa estranha: le so a escolhida, uma de cada vez
                        else:
                            self._falhos.add((T, D))
                            self.falhou.emit(filme.caminho, str(e))
                continue
            with self._cond:
                if self._onda is not onda:
                    continue
                for p, env in r.items():
                    onda.gravar(p, int(round(T * core.PONTOS_POR_S)), env)
                if time.monotonic() - self._salvo > 15 or onda.completa(min(self._pos, onda.k - 1)):
                    onda.guardar()
                    self._salvo = time.monotonic()
            self.mudou.emit(filme.caminho)


class LeitorIndice(QObject):
    """Le a lista de quadros (com os quadros-chave) em blocos de 30 s, conforme a pessoa da zoom."""
    bloco_pronto = Signal(str, int, object, object)     # caminho, bloco, tempos (s), chave (bool)
    ocupado = Signal(bool)                              # comecou / terminou de ler (a onda pausa enquanto isso)
    BLOCO = 30.0

    def __init__(self, ferr, parent=None):
        super().__init__(parent)
        self.ferr = ferr
        self._fila = deque()
        self._cond = threading.Condition()
        self._pedidos = set()
        self._fim = False
        threading.Thread(target=self._trabalhar, daemon=True).start()

    def pedir(self, filme, blocos, urgente=False):
        if filme is None or filme.video is None:
            return
        with self._cond:
            for b in (reversed(list(blocos)) if urgente else blocos):     # urgente: o 1o da lista e lido primeiro
                k = (filme.caminho, b)
                if k in self._pedidos:
                    if urgente:
                        try:
                            self._fila.remove((filme, b))
                            self._fila.appendleft((filme, b))
                        except ValueError:
                            pass
                    continue
                self._pedidos.add(k)
                (self._fila.appendleft if urgente else self._fila.append)((filme, b))
            self._cond.notify()

    def esquecer(self):
        with self._cond:
            self._fila.clear()
            self._pedidos.clear()

    def encerrar(self):
        with self._cond:
            self._fim = True
            self._cond.notify()

    def _trabalhar(self):
        lendo = False
        while True:
            with self._cond:
                if not self._fila and lendo:
                    lendo = False
                    self.ocupado.emit(False)
                while not self._fila and not self._fim:
                    self._cond.wait()
                if self._fim:
                    return
                filme, b = self._fila.popleft()
            if not lendo:
                lendo = True
                self.ocupado.emit(True)
            t0, t1 = b * self.BLOCO, (b + 1) * self.BLOCO
            try:
                # o ffprobe comeca no quadro-chave antes de t0: todo quadro que aparece depois dele vem depois na
                # ordem do arquivo; 3 s depois do fim cobrem os quadros B que vem depois de um P
                pk = core.indice_video(self.ferr, filme.caminho, filme.video.idx, max(0.0, t0 - 1), t1 + 3)
                tb = float(filme.video.tb)
                ts = np.array([p.pts * tb for p in pk if p.pts is not None], np.float64)
                ks = np.array([p.chave for p in pk if p.pts is not None], bool)
                dentro = (ts >= t0) & (ts < t1)
                ordem = np.argsort(ts[dentro], kind="stable")
                self.bloco_pronto.emit(filme.caminho, b, ts[dentro][ordem], ks[dentro][ordem])
            except Exception:
                with self._cond:
                    self._pedidos.discard((filme.caminho, b))


# ============================================================ tocar o som (e a imagem junto)
class ReprodutorAudio(QObject):
    """
    Toca o som do filme a partir de um ponto, em tempo real. Uma linha de execucao roda o FFmpeg e poe o som numa
    fila; um temporizador passa para a placa de som. A posicao mostrada e o que a placa JA tocou.
    `fabrica_saida` existe para os testes (uma saida falsa, sem placa de som).
    """
    posicao = Signal(float)
    terminou = Signal()
    falhou = Signal(str)
    mudou = Signal(bool)

    TAXA = 48000
    BYTES_POR_SEGUNDO = TAXA * 2 * 2

    def __init__(self, fabrica_saida=None, parent=None):
        super().__init__(parent)
        self._fabrica = fabrica_saida or self._saida_qt
        self._volume = 1.0
        self._saida = self._io = self._cancelar = self._fila = None
        self._t_ini = 0.0
        self._pendente = b""
        self._gravados = 0
        self._fim = False
        self._timer = QTimer(self)
        self._timer.setInterval(15)
        self._timer.timeout.connect(self._bombear)

    def _saida_qt(self):
        if not TEM_AUDIO:
            raise RuntimeError(_t("Esta instalação do Qt não tem suporte a áudio (QtMultimedia)."))
        disp = QMediaDevices.defaultAudioOutput()
        if disp.isNull():
            raise RuntimeError(_t("Não encontrei nenhuma saída de áudio."))
        f = QAudioFormat()
        f.setSampleRate(self.TAXA)
        f.setChannelCount(2)
        f.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not disp.isFormatSupported(f):
            raise RuntimeError(_t("A saída de áudio não aceita 48 kHz estéreo de 16 bits."))
        s = QAudioSink(disp, f)
        s.setBufferSize(self.BYTES_POR_SEGUNDO // 4)
        return s

    def tocando(self):
        return self._saida is not None

    def tempo_atual(self):
        if self._saida is None:
            return self._t_ini
        return self._t_ini + self._saida.processedUSecs() / 1e6

    def definir_volume(self, v):
        self._volume = max(0.0, min(1.0, float(v)))
        if self._saida is not None:
            self._saida.setVolume(self._volume)

    def tocar(self, comando, t_ini, t_fim=None):
        """comando: FFmpeg que solta PCM 16 bits estereo 48 kHz a partir de t_ini. Para em t_fim (se dado)."""
        self.parar(silencioso=True)
        self._t_ini, self._pendente, self._gravados, self._fim = float(t_ini), b"", 0, False
        try:
            self._saida = self._fabrica()
            self._saida.setVolume(self._volume)
            self._io = self._saida.start()
        except Exception as e:
            self._saida = self._io = None
            self.falhou.emit(str(e))
            return False
        cancelar, fila = threading.Event(), queue.Queue(maxsize=40)
        self._cancelar, self._fila = cancelar, fila
        limite = None if t_fim is None else max(0, int((t_fim - t_ini) * self.TAXA)) * 4

        def produzir():
            def colocar(item):
                while not cancelar.is_set():
                    try:
                        fila.put(item, timeout=0.1)
                        return True
                    except queue.Full:
                        continue
                return False
            try:
                p = subprocess.Popen(comando, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     stdin=subprocess.DEVNULL, creationflags=core.CRIAR_SEM_JANELA)
            except Exception as e:
                colocar(("erro", str(e)))
                return
            enviados = 0
            try:
                while not cancelar.is_set():
                    dados = p.stdout.read(self.BYTES_POR_SEGUNDO // 10)
                    if not dados:
                        break
                    if limite is not None and enviados + len(dados) >= limite:
                        dados = dados[:max(0, limite - enviados) // 4 * 4]
                        colocar(("pcm", dados))
                        break
                    enviados += len(dados)
                    if not colocar(("pcm", dados)):
                        break
                colocar(("fim", None))
            finally:
                core.matar(p)
                p.wait()
                try:
                    p.stdout.close()
                except Exception:
                    pass
        threading.Thread(target=produzir, daemon=True).start()
        self._timer.start()
        self.mudou.emit(True)
        return True

    def parar(self, silencioso=False):
        t = self.tempo_atual()
        self._timer.stop()
        if self._cancelar is not None:
            self._cancelar.set()
        if self._saida is not None:
            try:
                self._saida.stop()
            except Exception:
                pass
        estava = self._saida is not None
        self._saida = self._io = self._fila = self._cancelar = None
        self._t_ini = t
        if estava and not silencioso:
            self.mudou.emit(False)
        return t

    def _bombear(self):
        if self._saida is None:
            return
        while True:
            if not self._pendente:
                try:
                    tipo, dado = self._fila.get_nowait()
                except queue.Empty:
                    break
                if tipo == "erro":
                    self.parar()
                    self.falhou.emit(dado)
                    return
                if tipo == "fim":
                    self._fim = True
                    break
                self._pendente = dado
            livre = int(self._saida.bytesFree())
            livre -= livre % 4
            if livre <= 0:
                break
            n = self._io.write(self._pendente[:livre])
            n = int(n) if n and n > 0 else 0
            self._gravados += n
            self._pendente = self._pendente[n:]
            if n == 0:
                break
        tocado = self._saida.processedUSecs() / 1e6
        self.posicao.emit(self._t_ini + tocado)
        if self._fim and not self._pendente and self._fila.empty():
            if tocado >= self._gravados / self.BYTES_POR_SEGUNDO - 0.02 or \
                    self._saida.state() == QAudio.State.IdleState:
                self.parar(silencioso=True)
                self.mudou.emit(False)
                self.terminou.emit()


class ImagemAoTocar:
    """Enquanto o som toca, o FFmpeg decodifica a imagem pequena (12 quadros/s) para acompanhar."""

    def __init__(self):
        self._fila = None
        self._cancelar = None
        self._prox = None

    def iniciar(self, ferr, filme, t, largura=480, fps=12):
        self.parar()
        if filme is None or filme.video is None:
            return
        cmd, (w, h) = core.comando_video_previa(ferr, filme, t, largura, fps)
        fila, cancelar = queue.Queue(maxsize=fps * 2), threading.Event()
        self._fila, self._cancelar, self._prox = fila, cancelar, None
        tam = w * h * 3

        def ler():
            try:
                p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     stdin=subprocess.DEVNULL, creationflags=core.CRIAR_SEM_JANELA)
            except Exception:
                return
            i = 0
            try:
                while not cancelar.is_set():
                    dados = p.stdout.read(tam)
                    if len(dados) < tam:
                        break
                    img = QImage(dados, w, h, w * 3, QImage.Format.Format_RGB888).copy()
                    item = (t + i / fps, img)
                    i += 1
                    while not cancelar.is_set():
                        try:
                            fila.put(item, timeout=0.1)
                            break
                        except queue.Full:
                            continue
            finally:
                core.matar(p)
                p.wait()
                try:
                    p.stdout.close()
                except Exception:
                    pass
                if i == 0 and not cancelar.is_set() and "-hwaccel" in cmd:
                    core.hwaccel_falhou(ferr)            # nenhuma imagem com a placa: a proxima vai sem ela
        threading.Thread(target=ler, daemon=True).start()

    def quadro_para(self, t):
        """A imagem mais recente com horario <= t (None se nao houver nova)."""
        if self._fila is None:
            return None
        ultimo = None
        while True:
            if self._prox is None:
                try:
                    self._prox = self._fila.get_nowait()
                except queue.Empty:
                    break
            if self._prox[0] <= t + 0.02:
                ultimo, self._prox = self._prox, None
            else:
                break
        return ultimo[1] if ultimo else None

    def parar(self):
        if self._cancelar is not None:
            self._cancelar.set()
        self._fila = self._cancelar = self._prox = None


# ============================================================ linha do tempo (onda)
class LinhaTempo(QWidget):
    """
    A onda do filme inteiro, com a regua, o trecho marcado, onde o corte cai de verdade, os quadros e os
    quadros-chave (com zoom) e uma miniatura do filme todo embaixo (clique para ir).
    """
    cabeca_movida = Signal(float)                 # tempo (s) clicado
    selecao_mudou = Signal(float, float, bool)    # inicio, fim, terminou (soltou o mouse)
    visao_mudou = Signal(float, float)            # tempos visiveis (para ler os quadros)
    tocar_pedido = Signal()
    TOPO = 22
    MINI = 26
    MARGEM = 7

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(190)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.duracao = 0.0
        self.env = None                 # (vmin, vmax, n) da onda
        self.escala = 1.0
        self.lido_ate = None            # s ja lidos (onda parcial)
        self.t0 = 0.0
        self.pps = 1.0                  # pixels por segundo
        self.cabeca = 0.0
        self.sel = None                 # (inicio, fim)
        self.corte = None               # (v0, vfim) onde o corte cai de verdade
        self.quadros_t = np.zeros(0)    # inicio de cada quadro conhecido (s), em ordem
        self.quadros_k = np.zeros(0, bool)
        self.chaves = None              # quadros-chave do filme inteiro (indice do MKV)
        self.lido = None                # pontos da onda ja lidos (None = todos)
        self.fracao = 1.0
        self.encaixar = None            # funcao(t, borda) -> t no quadro certo (dada pela janela)
        self.rotulo = ""
        self._arraste = None
        self._mouse_x = None
        self._mini_cache = None
        self.zonas = []                 # propagandas achadas: [(inicio, fim, marcada)]

    # ---- dados
    def set_zonas(self, zonas):
        self.zonas = [(float(a), float(b), bool(m)) for a, b, m in (zonas or [])]
        self.update()

    def set_duracao(self, d):
        self.duracao = max(0.0, float(d))
        self.ver_tudo()

    def set_onda(self, env, lido=None, rotulo=None):
        """env (n, 2); lido (n,) bool com o que ja foi lido (None = tudo). Pedacos nao lidos ficam mais escuros."""
        if env is None or len(env) == 0:
            self.env = None
            self.lido = None
            self.fracao = 0.0
        else:
            completo = lido is None or bool(lido.all())
            amostra = np.abs(env) if completo else np.abs(env[lido])
            p = float(np.percentile(amostra, 99.5)) if len(amostra) > 10 else 0.0
            if p > 0 or completo:
                self.escala = min(40.0, 0.95 / p) if p > 0 else 1.0
            self.env = (np.append(env[:, 0], env[-1, 0]).astype(np.float32),
                        np.append(env[:, 1], env[-1, 1]).astype(np.float32), len(env))
            self.lido = None if completo else np.append(lido, lido[-1]).astype(np.uint8)
            self.fracao = 1.0 if completo else float(lido.mean())
        self.lido_ate = None if self.lido is None else self.fracao * self.duracao
        if rotulo is not None:
            self.rotulo = rotulo
        self._mini_cache = None
        self.update()

    def set_chaves(self, chaves):
        self.chaves = chaves
        self.update()

    def set_quadros(self, ts, ks):
        self.quadros_t, self.quadros_k = ts, ks
        self.update()

    def set_selecao(self, sel):
        self.sel = None if sel is None else (float(sel[0]), float(sel[1]))
        self.update()

    def set_corte(self, corte):
        self.corte = None if corte is None else (float(corte[0]), float(corte[1]))
        self.update()

    def set_cabeca(self, t, seguir=False):
        self.cabeca = max(0.0, float(t))
        if seguir:
            x = self._x(self.cabeca)
            if x < 0 or x > self.width() * 0.9:
                self.t0 = self.cabeca - 0.1 * self.width() / self.pps
                self._limitar()
                self._avisar_visao()
        self.update()

    # ---- visao
    def _x(self, t):
        return (t - self.t0) * self.pps

    def _t(self, x):
        return self.t0 + x / self.pps

    def visiveis(self):
        return self.t0, self.t0 + self.width() / self.pps

    def _limitar(self):
        larg = self.width() / self.pps
        if self.duracao > 0:
            self.t0 = min(max(self.t0, -0.02 * larg), self.duracao - 0.98 * larg) if larg < self.duracao \
                else -(larg - self.duracao) / 2

    def _avisar_visao(self):
        a, b = self.visiveis()
        self.visao_mudou.emit(a, b)

    def ver_tudo(self):
        self.pps = max(self.width(), 300) / max(self.duracao, 1.0)
        self.t0 = 0.0
        self._limitar()
        self._avisar_visao()
        self.update()

    def ver(self, a, b, margem=0.08):
        a, b = float(a), float(b)
        if b <= a:
            b = a + 1
        larg = (b - a) * (1 + 2 * margem)
        self.pps = min(2000.0, max(self.width(), 300) / larg)
        self.t0 = a - margem * (b - a)
        self._limitar()
        self._avisar_visao()
        self.update()

    def centralizar(self, t):
        self.t0 = t - 0.5 * self.width() / self.pps
        self._limitar()
        self._avisar_visao()
        self.update()

    def zoom(self, fator, x=None):
        x = self.width() / 2 if x is None else x
        t = self._t(x)
        minimo = max(self.width(), 300) / max(self.duracao, 1.0) * 0.9
        self.pps = min(2000.0, max(minimo, self.pps * fator))
        self.t0 = t - x / self.pps
        self._limitar()
        self._avisar_visao()
        self.update()

    def resizeEvent(self, ev):
        self._mini_cache = None
        super().resizeEvent(ev)
        self._limitar()
        self._avisar_visao()

    # ---- desenho
    def _alturas(self):
        h = self.height()
        return self.TOPO, h - self.MINI - self.TOPO       # y da onda, altura da onda

    def _extremos(self, w):
        vmin, vmax, n = self.env
        xs = np.arange(w + 1, dtype=np.float64)
        s = (self.t0 + xs / self.pps) * core.PONTOS_POR_S
        idx = np.floor(s).astype(np.int64)
        a = idx[:-1]
        b = np.maximum(idx[1:], a + 1)
        ok = (b > 0) & (a < n)
        a = np.clip(a, 0, n - 1)
        b = np.clip(np.maximum(b, a + 1), 1, n)
        inter = np.empty(2 * w, np.int64)
        inter[0::2] = a
        inter[1::2] = b
        mn = np.minimum.reduceat(vmin, inter)[0::2]
        mx = np.maximum.reduceat(vmax, inter)[0::2]
        if self.lido is not None:
            ok = ok & (np.maximum.reduceat(self.lido, inter)[0::2] > 0)
        return mn, mx, ok

    def _regua(self, p, w):
        p.fillRect(0, 0, w, self.TOPO, QColor(36, 36, 38))
        passos = [0.01, 0.02, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600]
        alvo = 95.0 / self.pps
        passo = next((x for x in passos if x >= alvo), passos[-1])
        t = math.floor(self.t0 / passo) * passo
        fim = self.t0 + w / self.pps + passo
        while t <= fim:
            x = int(self._x(t))
            p.setPen(QColor(110, 110, 110))
            p.drawLine(x, self.TOPO - 6, x, self.TOPO)
            p.setPen(QColor(205, 205, 205))
            p.drawText(x + 3, self.TOPO - 7, fmt_curto(t))
            t += passo

    def _miniatura(self, p, w, y0):
        h = self.MINI
        p.fillRect(0, y0, w, h, QColor(28, 28, 30))
        if self.duracao <= 0:
            return
        if self.env is not None:
            if self._mini_cache is None or self._mini_cache[0] != w:
                vmin, vmax, n = self.env
                lim = np.linspace(0, n, w + 1).astype(np.int64)
                lim = np.clip(lim, 0, n)
                amp = np.zeros(w, np.float32)
                for i in range(w):
                    a, b = lim[i], max(lim[i + 1], lim[i] + 1)
                    if a < n:
                        amp[i] = max(float(vmax[a:b].max()), -float(vmin[a:b].min()))
                fator = self.duracao * core.PONTOS_POR_S / max(1, n)
                self._mini_cache = (w, amp, fator)
            _, amp, fator = self._mini_cache
            p.setPen(QColor(60, 120, 80))
            esc = min(self.escala, 20.0) * (h - 6)
            for x in range(w):
                xx = int(x / fator) if fator > 1 else x
                if xx < w:
                    v = int(min(h - 6, amp[x] * esc))
                    p.drawLine(xx, y0 + h - 3, xx, y0 + h - 3 - max(1, v))
        k = w / self.duracao
        for za, zb, zm in self.zonas:
            p.fillRect(int(za * k), y0, max(2, int((zb - za) * k)), h,
                       QColor(220, 50, 50, 150) if zm else QColor(140, 140, 140, 90))
        if self.sel:
            a, b = self.sel
            p.fillRect(int(a * k), y0, max(2, int((b - a) * k)), h, QColor(255, 215, 60, 110))
        a, b = self.visiveis()
        p.setPen(QColor(200, 200, 200))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(int(max(0, a) * k), y0 + 1, max(3, int((min(b, self.duracao) - max(0, a)) * k)), h - 3)
        p.setPen(QColor(0, 200, 255))
        x = int(self.cabeca * k)
        p.drawLine(x, y0, x, y0 + h)

    def paintEvent(self, ev):
        p = QPainter(self)
        w, h = self.width(), self.height()
        y0, fh = self._alturas()
        p.fillRect(0, 0, w, h, QColor(18, 18, 18))
        p.fillRect(0, y0, w, fh, QColor(22, 22, 22))
        meio = y0 + fh / 2.0
        # fora do filme
        xa, xb = int(self._x(0)), int(self._x(self.duracao))
        if xa > 0:
            p.fillRect(0, y0, xa, fh, QColor(12, 12, 12))
        if xb < w:
            p.fillRect(max(0, xb), y0, w - max(0, xb), fh, QColor(12, 12, 12))
        # trecho marcado
        if self.sel:
            a, b = int(self._x(self.sel[0])), int(self._x(self.sel[1]))
            p.fillRect(a, y0, max(1, b - a), fh, QColor(0, 110, 200, 70))
        # o que entra de verdade alem do marcado (inicio no quadro-chave, quadros para decodificar)
        if self.corte and self.sel:
            v0, vf = self.corte
            p.setBrush(QColor(255, 150, 40, 60))
            p.setPen(Qt.PenStyle.NoPen)
            for a, b in ((v0, self.sel[0]), (self.sel[1], vf)):
                if b > a:
                    xa_, xb_ = int(self._x(a)), int(self._x(b))
                    p.drawRect(xa_, y0, max(1, xb_ - xa_), fh)
            p.setBrush(Qt.BrushStyle.NoBrush)
        # onda
        if self.env is not None:
            mn, mx, ok = self._extremos(w)
            amp = fh / 2.0 - 4
            if self.lido is not None:                # o que ainda nao foi lido: faixa escura
                dentro = (np.arange(w) >= xa) & (np.arange(w) < xb)
                falta = dentro & ~ok
                x = 0
                while x < w:
                    if falta[x]:
                        x2 = x
                        while x2 < w and falta[x2]:
                            x2 += 1
                        p.fillRect(x, y0, x2 - x, fh, QColor(30, 30, 33))
                        p.setPen(QColor(48, 48, 52))
                        p.drawLine(x, int(meio), x2, int(meio))
                        x = x2
                    else:
                        x += 1
            p.setPen(QColor(70, 190, 110))
            esc = self.escala
            for x in range(w):
                if ok[x]:
                    ya = int(meio - float(mx[x]) * esc * amp)
                    yb = int(meio - float(mn[x]) * esc * amp)
                    p.drawLine(x, ya, x, max(yb, ya + 1))
        # propagandas (vermelho: sai do arquivo; cinza riscado: achada, mas desmarcada)
        for za, zb, zm in self.zonas:
            xa_, xb_ = int(self._x(za)), int(self._x(zb))
            if xb_ < 0 or xa_ > w:
                continue
            if zm:
                p.fillRect(xa_, y0, max(2, xb_ - xa_), fh, QColor(210, 40, 40, 75))
                p.fillRect(xa_, y0, max(2, xb_ - xa_), 4, QColor(230, 60, 60))
            else:
                p.fillRect(xa_, y0, max(2, xb_ - xa_), fh, QBrush(QColor(150, 150, 150, 60), Qt.BrushStyle.BDiagPattern))
            p.setPen(QColor(230, 70, 70) if zm else QColor(140, 140, 140))
            p.drawLine(xa_, y0, xa_, y0 + fh)
            p.drawLine(xb_, y0, xb_, y0 + fh)
        p.setPen(QColor(150, 150, 150))
        if self.env is None:
            p.drawText(12, int(meio), "♪ …" if self.duracao else
                       _t("Abra um filme"))
        elif self.lido is not None:
            texto = "♪ %d%%" % int(100 * self.fracao)
            caixa = p.fontMetrics().boundingRect(texto)
            p.fillRect(w - caixa.width() - 18, y0 + 8, caixa.width() + 12, caixa.height() + 6, QColor(0, 0, 0, 150))
            p.setPen(QColor(190, 190, 190))
            p.drawText(w - caixa.width() - 12, y0 + 8 + caixa.height(), texto)
        # quadros e quadros-chave (os quadros-chave do filme inteiro vem do indice do MKV, sem ler nada)
        a, b = self.visiveis()
        chaves_idx = np.zeros(0)
        if self.chaves is not None and len(self.chaves):
            j0, j1 = np.searchsorted(self.chaves, [a, b])
            chaves_idx = self.chaves[j0:j1]
        if len(self.quadros_t) or len(chaves_idx):
            i0, i1 = np.searchsorted(self.quadros_t, [a, b])
            ts, ks = self.quadros_t[i0:i1], self.quadros_k[i0:i1]
            if self.pps >= 40 and len(ts) < 4000:
                p.setPen(QColor(120, 120, 120))
                for t in ts[~ks]:
                    x = int(self._x(t))
                    p.drawLine(x, y0 + fh - 7, x, y0 + fh - 1)
            chaves = np.union1d(ts[ks], np.round(chaves_idx, 6)) if len(chaves_idx) else ts[ks]
            if len(chaves) and len(chaves) < w / 16:           # quadros-chave: onde um corte pode comecar
                p.setPen(QPen(QColor(255, 150, 40, 70), 1, Qt.PenStyle.DotLine))
                for t in chaves:
                    x = int(self._x(t))
                    p.drawLine(x, y0 + 10, x, y0 + fh - 18)
            p.setPen(QPen(QColor(255, 150, 40), 2 if self.pps >= 40 else 1))
            for t in chaves:
                x = int(self._x(t))
                p.drawLine(x, y0 + fh - 16, x, y0 + fh - 1)
                if self.pps >= 40:
                    p.drawText(x + 3, y0 + fh - 5, "K")
        # barra do corte real
        if self.corte:
            v0, vf = self.corte
            a, b = int(self._x(v0)), int(self._x(vf))
            p.fillRect(a, y0 + 2, max(2, b - a), 5, QColor(255, 150, 40))
            p.setPen(QPen(QColor(255, 150, 40), 1, Qt.PenStyle.DashLine))
            p.drawLine(a, y0, a, y0 + fh)
            p.drawLine(b, y0, b, y0 + fh)
        # bordas do trecho
        if self.sel:
            for i, t in enumerate(self.sel):
                x = int(self._x(t))
                if -10 <= x <= w + 10:
                    p.setPen(QPen(QColor(255, 215, 60), 2))
                    p.drawLine(x, y0, x, y0 + fh)
                    p.setBrush(QColor(255, 215, 60))
                    pts = [QPoint(x, y0), QPoint(x + (9 if i == 0 else -9), y0), QPoint(x, y0 + 12)]
                    p.drawPolygon(QPolygon(pts))
                    p.setBrush(Qt.BrushStyle.NoBrush)
        self._regua(p, w)
        # cabeca (ponto escolhido)
        x = int(self._x(self.cabeca))
        if -10 <= x <= w + 10:
            p.setPen(QPen(QColor(0, 200, 255), 1))
            p.drawLine(x, 0, x, y0 + fh)
            p.setBrush(QColor(0, 200, 255))
            p.drawPolygon(QPolygon([QPoint(x - 6, 0), QPoint(x + 6, 0), QPoint(x, 9)]))
            p.setBrush(Qt.BrushStyle.NoBrush)
        if self._mouse_x is not None and y0 <= (self._mouse_y or 0) <= y0 + fh:
            p.setPen(QColor(255, 255, 255, 140))
            xm = int(self._mouse_x)
            p.drawLine(xm, y0, xm, y0 + fh)
            p.setPen(QColor(230, 230, 230))
            p.drawText(min(xm + 6, w - 95), y0 + fh - 20, fmt(self._t(xm)))
        if self.rotulo:
            caixa = p.fontMetrics().boundingRect(self.rotulo)
            p.fillRect(4, y0 + 10, caixa.width() + 10, caixa.height() + 4, QColor(0, 0, 0, 150))
            p.setPen(QColor(210, 210, 210))
            p.drawText(9, y0 + 10 + caixa.height(), self.rotulo)
        self._miniatura(p, w, y0 + fh)
        p.end()

    # ---- mouse
    _mouse_y = None

    def _borda_em(self, x):
        if not self.sel:
            return None
        da, db = abs(self._x(self.sel[0]) - x), abs(self._x(self.sel[1]) - x)
        if min(da, db) <= self.MARGEM:
            return 0 if da <= db else 1
        return None

    def _enc(self, t, borda):
        t = min(max(0.0, t), self.duracao) if self.duracao else max(0.0, t)
        return self.encaixar(t, borda) if self.encaixar else t

    def mousePressEvent(self, ev):
        self.setFocus()
        x, y = ev.position().x(), ev.position().y()
        y0, fh = self._alturas()
        if ev.button() in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton):
            self._arraste = {"modo": "pan", "x0": x, "t0": self.t0}
            return
        if ev.button() != Qt.MouseButton.LeftButton:
            return
        if y >= y0 + fh:                                          # miniatura: vai para la
            self._arraste = {"modo": "mini"}
            self._mini(x)
            return
        borda = self._borda_em(x) if y > self.TOPO else None
        if borda is not None:
            self._arraste = {"modo": "borda", "i": borda}
            return
        self._arraste = {"modo": "clique", "x0": x, "t": self._t(x)}
        self.cabeca = self._enc(self._t(x), "ponto")
        self.cabeca_movida.emit(self.cabeca)
        self.update()

    def _mini(self, x):
        if self.duracao > 0:
            self.centralizar(x / max(1, self.width()) * self.duracao)

    def mouseMoveEvent(self, ev):
        x, y = ev.position().x(), ev.position().y()
        self._mouse_x, self._mouse_y = x, y
        a = self._arraste
        if a:
            modo = a["modo"]
            if modo == "pan":
                self.t0 = a["t0"] - (x - a["x0"]) / self.pps
                self._limitar()
                self._avisar_visao()
            elif modo == "mini":
                self._mini(x)
            elif modo == "borda":
                s, e = self.sel
                t = self._t(x)
                if a["i"] == 0:
                    s = self._enc(min(t, e - 0.001), "inicio")
                else:
                    e = self._enc(max(t, s + 0.001), "fim")
                if e > s:
                    self.sel = (s, e)
                    self.selecao_mudou.emit(s, e, False)
            elif modo in ("clique", "marcar") and (modo == "marcar" or abs(x - a["x0"]) > 4):
                a["modo"] = "marcar"
                t1, t2 = sorted((a["t"], self._t(x)))
                s, e = self._enc(t1, "inicio"), self._enc(t2, "fim")
                if e > s:
                    self.sel = (s, e)
                    self.selecao_mudou.emit(s, e, False)
        else:
            y0, fh = self._alturas()
            borda = self._borda_em(x) if self.TOPO < y < y0 + fh else None
            self.setCursor(Qt.CursorShape.SizeHorCursor if borda is not None else
                           (Qt.CursorShape.PointingHandCursor if y >= y0 + fh else Qt.CursorShape.ArrowCursor))
        self.update()

    def mouseReleaseEvent(self, ev):
        a, self._arraste = self._arraste, None
        if a and a["modo"] in ("borda", "marcar") and self.sel:
            self.selecao_mudou.emit(self.sel[0], self.sel[1], True)

    def leaveEvent(self, ev):
        self._mouse_x = self._mouse_y = None
        self.update()

    def wheelEvent(self, ev):
        d = ev.angleDelta()
        if ev.modifiers() & Qt.KeyboardModifier.ShiftModifier or abs(d.x()) > abs(d.y()):
            passo = (d.x() or d.y()) / 120.0
            self.t0 -= passo * 0.12 * self.width() / self.pps
            self._limitar()
            self._avisar_visao()
            self.update()
            return
        self.zoom(1.3 if d.y() > 0 else 1 / 1.3, ev.position().x())

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key.Key_Space:
            self.tocar_pedido.emit()
            ev.accept()
            return
        super().keyPressEvent(ev)


# ============================================================ imagem
class Previa(QLabel):
    """A imagem do filme, sempre na proporcao certa, com o tempo por cima."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 180)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("background:#000; color:#888;")
        self._img = None
        self.legenda = ""
        self.setText(_t("Abra um filme"))

    def mostrar(self, img, legenda=None):
        self._img = img
        if legenda is not None:
            self.legenda = legenda
        self.update()

    def paintEvent(self, ev):
        if self._img is None or self._img.isNull():
            return super().paintEvent(ev)
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0))
        r = self.rect()
        iw, ih = self._img.width(), self._img.height()
        k = min(r.width() / iw, r.height() / ih)
        w, h = int(iw * k), int(ih * k)
        alvo = QRect(r.x() + (r.width() - w) // 2, r.y() + (r.height() - h) // 2, w, h)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.drawImage(alvo, self._img)
        if self.legenda:
            f = QFont(self.font())
            f.setPointSize(max(9, f.pointSize()))
            f.setBold(True)
            p.setFont(f)
            caixa = p.fontMetrics().boundingRect(self.legenda)
            fundo = QRect(alvo.x() + 6, alvo.y() + 6, caixa.width() + 14, caixa.height() + 8)
            p.fillRect(fundo, QColor(0, 0, 0, 170))
            p.setPen(QColor(240, 240, 240))
            p.drawText(fundo, Qt.AlignmentFlag.AlignCenter, self.legenda)
        p.end()


# ============================================================ opcoes
class Opcoes(QDialog):
    def __init__(self, cfg, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_t("Opções"))
        self.cfg = cfg
        lay = QFormLayout(self)
        filme = getattr(parent, "filme", None)
        lay.addRow("Idioma / Language:", seletor_de_idioma(
            parent, antes=self._ok, argumentos=lambda: [filme.caminho] if filme is not None else []))
        self.ed_ffmpeg = QLineEdit(cfg.value("ffmpeg", "") or "")
        self.ed_ffprobe = QLineEdit(cfg.value("ffprobe", "") or "")
        for ed, nome in ((self.ed_ffmpeg, "ffmpeg"), (self.ed_ffprobe, "ffprobe")):
            ed.setPlaceholderText(_t("automático"))
            linha = QHBoxLayout()
            linha.addWidget(ed)
            b = QPushButton(_t("Procurar…"))
            b.clicked.connect(lambda _=False, ed=ed, nome=nome: self._procurar(ed, nome))
            linha.addWidget(b)
            lay.addRow("%s:" % nome, linha)
        self.cb_conferir = ui_curto(QCheckBox(""), _t("Conferir imagens"), _t("Conferir também as imagens do começo e do fim (decodifica os dois arquivos)"))
        self.cb_conferir.setChecked(cfg.value("conferir_imagem", "1") != "0")
        lay.addRow(self.cb_conferir)
        self.cb_hw = ui_curto(QCheckBox(""), _t("Placa de vídeo"), _t("Usar a placa de vídeo para decodificar (prévias e MP4 para celular; bem mais rápido "
                               "em 4K/HDR)"))
        self.cb_hw.setToolTip(ui_dica((_t("Usar a placa de vídeo para decodificar (prévias e MP4 para celular; bem mais rápido "
                               "em 4K/HDR)")) + "\n" + (_t("Se a placa falhar, o EternalCut tenta de novo sem ela, sozinho."))))
        self.cb_hw.setChecked(cfg.value("hwaccel", "1") != "0")
        lay.addRow(self.cb_hw)
        self.sp_crf = QSpinBox()
        self.sp_crf.setRange(12, 28)
        self.sp_crf.setValue(int(cfg.value("crf", 18)))
        self.sp_crf.setToolTip(ui_dica(_t("Qualidade do H.264 (CRF): menor = melhor e maior. 18 = praticamente igual ao "
                               "original; 23 = padrão do FFmpeg.")))
        self.cb_preset = QComboBox()
        for texto, valor in ((_t("rápido"), "faster"), (_t("normal"), "medium"), (_t("lento"), "slow")):
            self.cb_preset.addItem(texto, valor)
        self.cb_preset.setCurrentIndex(max(0, self.cb_preset.findData(cfg.value("preset", "medium"))))
        linha_mp4 = QHBoxLayout()
        linha_mp4.addWidget(QLabel("CRF"))
        linha_mp4.addWidget(self.sp_crf)
        linha_mp4.addSpacing(16)
        linha_mp4.addWidget(QLabel(_t("velocidade")))
        linha_mp4.addWidget(self.cb_preset)
        linha_mp4.addStretch(1)
        lay.addRow(ui_rotulo(_t("Celular:"), _t("MP4 para celular")), linha_mp4)
        b_cache = ui_curto(QPushButton(""), _t("Limpar ondas"), _t("Apagar as ondas guardadas"))
        b_cache.clicked.connect(self._limpar)
        lay.addRow("Cache:", b_cache)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self._ok)
        bb.rejected.connect(self.reject)
        lay.addRow(bb)
        self.resize(640, 0)

    def _procurar(self, ed, nome):
        c, _ = QFileDialog.getOpenFileName(self, _t("Onde está o %s?") % nome, "",
                                           "%s (%s*)" % (nome, nome) + _t(";;Todos (*)"))
        if c:
            ed.setText(os.path.normpath(c))

    def _limpar(self):
        n = core.limpar_cache()
        QMessageBox.information(self, NOME_APP, _t("%d arquivo(s) de onda apagado(s). As ondas são lidas de novo quando "
                                                "precisar.") % n)

    def _ok(self):
        self.cfg.setValue("ffmpeg", self.ed_ffmpeg.text().strip())
        self.cfg.setValue("ffprobe", self.ed_ffprobe.text().strip())
        self.cfg.setValue("conferir_imagem", "1" if self.cb_conferir.isChecked() else "0")
        self.cfg.setValue("hwaccel", "1" if self.cb_hw.isChecked() else "0")
        self.cfg.setValue("crf", self.sp_crf.value())
        self.cfg.setValue("preset", self.cb_preset.currentData() or "medium")
        self.accept()


# ============================================================ janela
class Janela(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("%s %s" % (NOME_APP, VERSAO))
        self.setAcceptDrops(True)
        self.cfg = QSettings(NOME_APP, NOME_APP)
        self.ferr = core.achar_ferramentas({"ffmpeg": self.cfg.value("ffmpeg", ""),
                                            "ffprobe": self.cfg.value("ffprobe", "")})
        self.filme = None
        self.onda_pos = 0
        self.sel = None                   # (inicio, fim) em Fraction
        self.plano = None                 # previa do plano
        self.blocos = {}                  # indice de quadros: bloco -> (tempos, chaves)
        self.trechos = []                 # lista de trechos para salvar
        self.analise = None               # propagandas: a leitura do arquivo e os intervalos achados
        self.tarefa = None
        self._fila_salvar = []
        self.player = ReprodutorAudio(parent=self)
        self.imagem_tocando = ImagemAoTocar()
        self.leitor = LeitorOnda(self.ferr, self)
        self.indice = LeitorIndice(self.ferr, self)
        self.previa_quadro = Ultimo(self)
        self.previa_plano = Ultimo(self)
        self.previa_bordas = Ultimo(self)
        self.previa_lista = Ultimo(self)          # miniaturas da aba Lista
        self.previa_lista.pronto.connect(self._miniaturas_da_lista)
        self._n_bordas = 0
        self._n_quadro = self._n_plano = 0
        self._parar_em = None
        core.PREVIA_HW = self.cfg.value("hwaccel", "1") != "0"
        self._criar_acoes()
        self._criar_tela()
        self._ligar()
        self._atualizar_estado()
        self._info_formato()
        g = self.cfg.value("geometria")
        if g:
            self.restoreGeometry(g)
        else:
            self.resize(1360, 860)
        QTimer.singleShot(200, self._conferir_ffmpeg)

    # ------------------------------------------------ montagem
    def _acao(self, texto, slot, atalho=None, icone=None, dica=None):
        a = QAction(texto, self)
        if atalho:
            a.setShortcuts([QKeySequence(x) for x in (atalho if isinstance(atalho, (list, tuple)) else [atalho])])
        if icone is not None:
            a.setIcon(self.style().standardIcon(icone))
        if dica:
            a.setToolTip(dica)
            a.setStatusTip(dica)
        a.triggered.connect(slot)
        self.addAction(a)
        return a

    def _criar_acoes(self):
        S = QStyle.StandardPixmap
        self.a_abrir = self._acao(_t("Abrir filme..."), self.acao_abrir, "Ctrl+O", S.SP_DialogOpenButton,
                                  _t("Escolher o MKV (ou arraste o arquivo para a janela)"))
        self.a_salvar = self._acao(_t("Salvar trecho..."), self.acao_salvar, "Ctrl+S", S.SP_DialogSaveButton,
                                   _t("Grava o trecho marcado num MKV novo, sem recodificar, e confere o resultado"))
        self.a_tocar = self._acao(_t("Ouvir"), self.acao_tocar, "Space", S.SP_MediaPlay,
                                  _t("Ouvir (e ver) a partir da linha azul — Espaço"))
        self.a_ouvir_trecho = self._acao(_t("Ouvir o trecho"), self.acao_ouvir_trecho, "Shift+Space", S.SP_MediaSeekForward,
                                         _t("Ouvir do início ao fim do trecho marcado — Shift+Espaço"))
        self.a_inicio = self._acao(_t("Marcar início"), lambda: self.marcar(0), "I", None,
                                   _t("O trecho começa no quadro da linha azul — tecla I"))
        self.a_fim = self._acao(_t("Marcar fim"), lambda: self.marcar(1), "O", None,
                                _t("O trecho termina no quadro da linha azul (ele entra) — tecla O"))
        self._acao(_t("Quadro anterior"), lambda: self.passo_quadro(-1), "Left")
        self._acao(_t("Quadro seguinte"), lambda: self.passo_quadro(1), "Right")
        self._acao(_t("Voltar 1 s"), lambda: self.mover_cabeca(self._cabeca() - 1), "Shift+Left")
        self._acao(_t("Avançar 1 s"), lambda: self.mover_cabeca(self._cabeca() + 1), "Shift+Right")
        self._acao(_t("Quadro-chave anterior"), lambda: self.passo_chave(-1), "Ctrl+Left")
        self._acao(_t("Quadro-chave seguinte"), lambda: self.passo_chave(1), "Ctrl+Right")
        self._acao(_t("Ir ao início do trecho"), lambda: self.ir_borda(0), "Home")
        self._acao(_t("Ir ao fim do trecho"), lambda: self.ir_borda(1), "End")
        self.a_zoom_mais = self._acao(_t("Aproximar"), lambda: self.onda.zoom(2.0), ["+", "="], None, _t("Aproximar (+)"))
        self.a_zoom_menos = self._acao(_t("Afastar"), lambda: self.onda.zoom(0.5), "-", None, _t("Afastar (-)"))
        self.a_ver_tudo = self._acao(_t("Filme inteiro"), lambda: self.onda.ver_tudo(), "0", None,
                                     _t("Ver o filme inteiro na onda (0)"))
        self.a_ver_trecho = self._acao(_t("Ver o trecho"), self.ver_trecho, "Z", None, _t("Mostrar o trecho marcado (Z)"))
        self.a_lista = self._acao(_t("Adicionar à lista"), self.acao_adicionar, "Ctrl+L", None,
                                  _t("Guarda este trecho na lista para salvar vários de uma vez"))
        # na barra, so o rotulo minimo (o menu fica com o nome inteiro)
        for a, t in ((self.a_abrir, _t("Abrir")), (self.a_salvar, _t("Salvar")), (self.a_ouvir_trecho, _t("Trecho")),
                     (self.a_inicio, _t("Início")), (self.a_fim, _t("Fim")), (self.a_zoom_mais, "+"), (self.a_zoom_menos, "−"),
                     (self.a_ver_tudo, _t("Tudo")), (self.a_ver_trecho, _t("Seleção"))):
            a.setIconText(t)
        self.a_opcoes = self._acao(_t("Opções..."), self.acao_opcoes, None, None)
        self.a_sobre = self._acao(_t("Sobre o EternalCut"), self.acao_sobre, None, None)

    def _criar_tela(self):
        tb = QToolBar(_t("Principal"))
        tb.setMovable(False)
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        for a in (self.a_abrir, self.a_salvar, None, self.a_tocar, self.a_ouvir_trecho, None, self.a_inicio,
                  self.a_fim, None, self.a_zoom_menos, self.a_zoom_mais, self.a_ver_trecho, self.a_ver_tudo, None,
                  self.a_opcoes):
            tb.addSeparator() if a is None else tb.addAction(a)
        self.addToolBar(tb)
        m = self.menuBar()
        arq = m.addMenu(_t("&Arquivo"))
        for a in (self.a_abrir, self.a_salvar, self.a_lista):
            arq.addAction(a)
        arq.addSeparator()
        arq.addAction(self._acao(_t("Sair"), self.close, "Ctrl+Q"))
        nav = m.addMenu(_t("&Navegar"))
        for a in self.actions():
            if a.text() in (_t("Quadro anterior"), _t("Quadro seguinte"), _t("Voltar 1 s"), _t("Avançar 1 s"),
                            _t("Quadro-chave anterior"), _t("Quadro-chave seguinte"), _t("Ir ao início do trecho"),
                            _t("Ir ao fim do trecho")):
                nav.addAction(a)
        nav.addSeparator()
        for a in (self.a_tocar, self.a_ouvir_trecho, self.a_inicio, self.a_fim, self.a_zoom_mais, self.a_zoom_menos,
                  self.a_ver_trecho, self.a_ver_tudo):
            nav.addAction(a)
        aj = m.addMenu(_t("A&juda"))
        aj.addAction(self.a_opcoes)
        aj.addAction(self.a_sobre)

        # --- imagem + controles do quadro
        self.previa = Previa()
        esq = QWidget()
        le = QVBoxLayout(esq)
        le.setContentsMargins(0, 0, 0, 0)
        le.addWidget(self.previa, 1)
        botoes = QHBoxLayout()
        for texto, fn, det in ((_t("⏮ chave"), lambda: self.passo_chave(-1), _t("Quadro-chave anterior (Ctrl+←)")),
                                (_t("◀ quadro"), lambda: self.passo_quadro(-1), _t("Quadro anterior (←)")),
                                (_t("▶ Ouvir"), self.acao_tocar, _t("Ouvir e ver a partir daqui (Espaço)")),
                                (_t("quadro ▶"), lambda: self.passo_quadro(1), _t("Quadro seguinte (→)")),
                                (_t("chave ⏭"), lambda: self.passo_chave(1), _t("Quadro-chave seguinte (Ctrl+→)"))):
            b = QPushButton(texto)
            b.setToolTip(det)
            b.setAccessibleName(det)
            b.clicked.connect(fn)
            botoes.addWidget(b)
            if texto.startswith("▶"):
                self.b_tocar = b
        self.ed_ir = QLineEdit()
        self.ed_ir.setPlaceholderText("1:02:03.456")
        self.ed_ir.setMaximumWidth(170)
        self.ed_ir.setToolTip(_t("Ir para este tempo (Enter)"))
        self.ed_ir.setAccessibleName(_t("Ir para o tempo"))
        self.ed_ir.returnPressed.connect(self._ir_para)
        botoes.addWidget(self.ed_ir)
        le.addLayout(botoes)
        self.lb_cabeca = QLabel("")
        self.lb_cabeca.setStyleSheet("color:#9cd; font-family:monospace;")
        le.addWidget(self.lb_cabeca)

        # --- painel da direita
        self.abas = QTabWidget()
        rolar = QScrollArea()                          # a aba do trecho rola numa tela baixa (notebook)
        rolar.setWidget(self._painel_trecho())
        rolar.setWidgetResizable(True)
        rolar.setFrameShape(QScrollArea.Shape.NoFrame)
        rolar.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.abas.addTab(rolar, _t("Trecho"))
        self.abas.addTab(self._painel_faixas(), _t("Faixas"))
        self.abas.addTab(self._painel_lista(), _t("Lista"))
        self.abas.addTab(self._painel_propagandas(), _t("Propagandas"))
        self.registro = QPlainTextEdit()
        self.registro.setReadOnly(True)
        self.registro.setMaximumBlockCount(5000)
        self.abas.addTab(self.registro, _t("Registro"))
        aba_registro(self.abas, 4, self.registro)

        cima = QSplitter(Qt.Orientation.Horizontal)
        cima.addWidget(esq)
        cima.addWidget(self.abas)
        cima.setStretchFactor(0, 3)
        cima.setStretchFactor(1, 2)
        cima.setSizes([780, 520])

        self.onda = LinhaTempo()
        self.onda.encaixar = self.encaixar
        baixo = QWidget()
        lb = QVBoxLayout(baixo)
        lb.setContentsMargins(0, 0, 0, 0)
        lb.addWidget(self.onda, 1)
        ajuda = _t("Roda do mouse: zoom\nArrastar na onda: marcar o trecho\nBordas amarelas: ajustar\n" \
                "Clique: escolher o ponto\nBotão direito arrastado: mover\nMiniatura embaixo: ir para\n" \
                "Laranja: quadros-chave")
        self.onda.setAccessibleName(_t("Onda do filme"))
        self.onda.setAccessibleDescription(ajuda)
        self.ajuda_onda = ui_info(ajuda)

        geral = QSplitter(Qt.Orientation.Vertical)
        geral.addWidget(cima)
        geral.addWidget(baixo)
        geral.setStretchFactor(0, 3)
        geral.setStretchFactor(1, 2)
        geral.setSizes([520, 300])
        self.setCentralWidget(geral)

        sb = self.statusBar()
        self.lb_status = QLabel("")
        sb.addWidget(self.lb_status, 1)
        self.barra = QProgressBar()
        self.barra.setMaximumWidth(260)
        self.barra.setVisible(False)
        sb.addPermanentWidget(self.barra)
        self.b_cancelar = QPushButton(_t("Cancelar"))
        self.b_cancelar.setVisible(False)
        self.b_cancelar.clicked.connect(self.acao_cancelar)
        sb.addPermanentWidget(self.b_cancelar)
        sb.addPermanentWidget(self.ajuda_onda)

    def _painel_trecho(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        g = QGridLayout()
        mono = "font-family:monospace; font-size:13pt;"
        self.ed_inicio, self.ed_fim = QLineEdit(), QLineEdit()
        for i, (nome, ed, borda) in enumerate(((_t("Início"), self.ed_inicio, 0), (_t("Fim"), self.ed_fim, 1))):
            ed.setStyleSheet(mono)
            ed.setPlaceholderText("0:00:00.000")
            ed.setToolTip(ui_dica(_t("Digite o tempo exato: 1:02:03.456 (vírgula também vale), 62:03.5, 1h2m3s ou "
                          "hh:mm:ss:quadros. O valor gruda no quadro certo.")))
            ed.editingFinished.connect(lambda borda=borda: self._digitou(borda))
            g.addWidget(QLabel("<b>%s</b>" % nome), i, 0)
            g.addWidget(ed, i, 1)
            b = ui_curto(QPushButton(""), _t("Marcar (%s)") % ("I" if borda == 0 else "O"), _t("Marcar na linha azul (%s)") % ("I" if borda == 0 else "O"))
            b.clicked.connect(lambda _=False, borda=borda: self.marcar(borda))
            g.addWidget(b, i, 2)
            b2 = QPushButton(_t("Ir"))
            b2.setToolTip(_t("Mostrar este quadro"))
            b2.setMaximumWidth(48)
            b2.clicked.connect(lambda _=False, borda=borda: self.ir_borda(borda))
            g.addWidget(b2, i, 3)
        self.lb_duracao = QLabel("")
        g.addWidget(QLabel(_t("Duração")), 2, 0)
        g.addWidget(self.lb_duracao, 2, 1, 1, 3)
        lay.addLayout(g)

        caixa = ui_curto(QGroupBox(""), _t("Corte"), _t("Como cortar o começo e o fim"))
        lc = QVBoxLayout(caixa)
        self.r_exato = ui_curto(QRadioButton(""), _t("Quadro exato"), _t("No QUADRO EXATO: só os quadros das pontas recodificados na qualidade máxima, "
                                    "o resto copiado sem perda (recomendado)"))
        self.r_anterior = ui_curto(QRadioButton(""), _t("Chave ◀"), _t("No quadro-chave ANTERIOR, sem recodificar nada: começa um pouco antes do "
                                       "marcado"))
        self.r_seguinte = ui_curto(QRadioButton(""), _t("Chave ▶"), _t("No quadro-chave SEGUINTE, sem recodificar nada: corta o que vem antes dele"))
        self.r_exato.setToolTip(
            ui_dica((_t("No QUADRO EXATO: só os quadros das pontas recodificados na qualidade máxima, "
                                    "o resto copiado sem perda (recomendado)")) + "\n" + (_t("O arquivo começa e termina EXATAMENTE nos quadros marcados (MKV).\n"
            "Do início marcado até o 1º quadro-chave (e alguns quadros do fim) o vídeo é recodificado na qualidade\n"
            "máxima do próprio formato (MPEG-2 q 1, ~50 dB; H.264 qp 1); todo o resto é copiado byte a byte.\n"
            "Funciona com MPEG-2 (DVD, VOB, gravações de TV) e H.264 sem quadros B. Outros vídeos (HEVC, AV1,\n"
            "H.264 com quadros B) saem do quadro-chave anterior, sem recodificar, e o aviso diz por quê.\n"
            "Vão o vídeo e os áudios; legendas, capítulos e anexos só no modo de quadro-chave."))))
        self.grupo_modo = QButtonGroup(self)
        for r in (self.r_exato, self.r_anterior, self.r_seguinte):
            self.grupo_modo.addButton(r)
            lc.addWidget(r)
        if self.cfg.value("modo_1_7", "") != "1":
            # 1.7: o quadro exato passa a ser o padrao (uma vez; depois vale a escolha da pessoa)
            self.cfg.setValue("modo", "exato")
            self.cfg.setValue("modo_1_7", "1")
        {"seguinte": self.r_seguinte, "anterior": self.r_anterior}.get(
            self.cfg.value("modo", "exato"), self.r_exato).setChecked(True)
        self.grupo_modo.buttonToggled.connect(lambda *_: self._mudou_modo())
        lay.addWidget(caixa)
        self.caixa_modo = caixa

        cf = ui_curto(QGroupBox(""), _t("Formato"), _t("Salvar como"))
        lf = QVBoxLayout(cf)
        self.r_mkv = ui_curto(QRadioButton(""), "MKV", _t("MKV sem perda (todas as faixas; guardar e EternalDub)"))
        self.r_mp4 = ui_curto(QRadioButton(""), "MP4", _t("MP4 sem perda (vídeo copiado; áudio AAC)"))
        self.r_celular = ui_curto(QRadioButton(""), _t("MP4 celular"), _t("MP4 para editar no celular (H.264, quadro exato)"))
        self.r_mkv.setToolTip(ui_dica((_t("MKV sem perda (todas as faixas; guardar e EternalDub)")) + "\n" + (_t("Nada é recodificado: vídeo, todos os áudios, legendas, anexos e capítulos copiados "
                              "byte a byte e conferidos pacote por pacote."))))
        self.r_mp4.setToolTip(ui_dica((_t("MP4 sem perda (vídeo copiado; áudio AAC)")) + "\n" + (_t("O vídeo é copiado byte a byte (H.264, HEVC ou AV1), cortado no quadro-chave como o MKV.\n"
                              "O áudio que você está ouvindo vai junto: copiado se for AAC ou MP3; senão vira AAC "
                              "256 kb/s,\ncortado na amostra exata do primeiro quadro (o celular não garante AC3/DTS)."))))
        self.r_celular.setToolTip(ui_dica((_t("MP4 para editar no celular (H.264, quadro exato)")) + "\n" + (_t("Recodifica em H.264 (qualidade alta, CRF 18) e AAC 256 kb/s: começa e termina no "
                                  "quadro EXATO marcado,\nsem depender de quadro-chave. HDR vira SDR (cores certas no "
                                  "celular), entrelaçado é desentrelaçado,\no pixel fica quadrado e as barras pretas "
                                  "podem sair. Um quadro-chave por segundo: leve para editar."))))
        self.grupo_formato = QButtonGroup(self)
        for r in (self.r_mkv, self.r_mp4, self.r_celular):
            self.grupo_formato.addButton(r)
            lf.addWidget(r)
        lc2 = QHBoxLayout()
        lc2.addSpacing(24)
        lc2.addWidget(QLabel(_t("Tamanho:")))
        self.cb_altura = QComboBox()
        for texto, valor, det in (("1080p", "1080", _t("1080p (cabe em 1920×1080)")), ("720p", "720", _t("720p (arquivo menor)")),
                                  ("480p", "480", _t("480p (bem leve, como o do site)")),
                                  ("original", "original", _t("original (até 4K: pesado)"))):
            ui_opcao(self.cb_altura, texto, valor, det)
        self.cb_altura.setCurrentIndex(max(0, self.cb_altura.findData(self.cfg.value("altura", "1080"))))
        self.cb_altura.currentIndexChanged.connect(lambda *_: self._mudou_formato())
        lc2.addWidget(self.cb_altura)
        self.cb_bordas = ui_curto(QCheckBox(""), _t("Sem barras"), _t("Tirar as barras pretas"))
        self.cb_bordas.setToolTip(ui_dica((_t("Tirar as barras pretas")) + "\n" + (_t("Mede as barras pretas dentro do trecho (cropdetect) e corta só elas."))))
        self.cb_bordas.setChecked(self.cfg.value("bordas", "1") != "0")
        self.cb_bordas.toggled.connect(lambda *_: self._mudou_formato())
        lc2.addWidget(self.cb_bordas)
        lc2.addStretch(1)
        lf.addLayout(lc2)
        self.lb_formato = QLabel("")
        self.lb_formato.setWordWrap(True)
        self.lb_formato.setStyleSheet("color:#aaa;")
        lf.addWidget(self.lb_formato)
        {"mp4": self.r_mp4, "celular": self.r_celular}.get(self.cfg.value("formato", "mkv"), self.r_mkv).setChecked(True)
        self.grupo_formato.buttonToggled.connect(lambda *_: self._mudou_formato())
        lay.addWidget(cf)

        caixa2 = ui_curto(QGroupBox(""), _t("Resultado"), _t("Onde o corte cai de verdade (sem recodificar)"))
        l2 = QVBoxLayout(caixa2)
        self.lb_plano = ui_curto(QLabel(), _t("Marque um trecho"), _t("Marque um trecho arrastando na onda, ou digite o início e o fim."))
        self.lb_plano.setWordWrap(True)
        self.lb_plano.setTextFormat(Qt.TextFormat.RichText)
        self.lb_plano.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        l2.addWidget(self.lb_plano)
        lv = QHBoxLayout()
        self.b_ver_primeiro = ui_curto(QPushButton(""), _t("1º quadro"), _t("Ver o 1º quadro do arquivo"))
        self.b_ver_primeiro.clicked.connect(lambda: self._ver_ponta(0))
        self.b_ver_ultimo = ui_curto(QPushButton(""), _t("Último"), _t("Ver o último quadro"))
        self.b_ver_ultimo.clicked.connect(lambda: self._ver_ponta(1))
        lv.addWidget(self.b_ver_primeiro)
        lv.addWidget(self.b_ver_ultimo)
        l2.addLayout(lv)
        lay.addWidget(caixa2)

        ls = QHBoxLayout()
        self.b_salvar = ui_curto(QPushButton(""), _t("  Salvar…  "), _t("  Salvar trecho...  "))
        self.b_salvar.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        f = self.b_salvar.font()
        f.setBold(True)
        f.setPointSize(f.pointSize() + 1)
        self.b_salvar.setFont(f)
        self.b_salvar.setMinimumHeight(38)
        self.b_salvar.clicked.connect(self.acao_salvar)
        b_lista = ui_curto(QPushButton(""), _t("+ Lista"), _t("Adicionar à lista"))
        b_lista.clicked.connect(self.acao_adicionar)
        ls.addWidget(self.b_salvar, 2)
        ls.addWidget(b_lista, 1)
        lay.addLayout(ls)
        lay.addStretch(1)
        return w

    def _painel_faixas(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(ui_curto(QLabel(""), _t("Faixas"), _t("Faixas que entram no trecho (copiadas sem mudar nada):")))
        self.lista_faixas = QListWidget()
        self.lista_faixas.itemChanged.connect(lambda *_: self._mudou_faixas())
        lay.addWidget(self.lista_faixas, 1)
        linha = QHBoxLayout()
        linha.addWidget(ui_rotulo(_t("Som:"), _t("Onda e som de")))
        self.cb_onda = QComboBox()
        self.cb_onda.currentIndexChanged.connect(self._mudou_onda)
        linha.addWidget(self.cb_onda, 1)
        lay.addLayout(linha)
        self.lb_info = QLabel("")
        self.lb_info.setWordWrap(True)
        self.lb_info.setStyleSheet("color:#aaa;")
        lay.addWidget(self.lb_info)
        return w

    def _painel_lista(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        self.tab_trechos = QTableWidget(0, 5)
        self.tab_trechos.setHorizontalHeaderLabels([_t("Nome"), _t("Início"), _t("Fim"), _t("Duração"), _t("Formato")])
        self.tab_trechos.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tab_trechos.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tab_trechos.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked)
        self.tab_trechos.itemChanged.connect(self._renomeou)
        self.tab_trechos.cellClicked.connect(lambda r, _c: self._carregar_trecho(r))
        lay.addWidget(self.tab_trechos, 1)
        linha = QHBoxLayout()
        for texto, fn in ((_t("Remover"), self._remover_trecho), (_t("Salvar todos…"), self.acao_salvar_todos)):
            b = QPushButton(texto)
            b.clicked.connect(fn)
            linha.addWidget(b)
        lay.addLayout(linha)
        ajuda = _t("Clique num trecho para vê-lo; dois cliques no nome para renomear. Cada trecho vira um arquivo.")
        self.tab_trechos.setToolTip(ajuda)
        self.tab_trechos.setAccessibleDescription(ajuda)
        self.tab_trechos.setIconSize(QSize(64, 36))
        return w

    def _ligar(self):
        self.onda.cabeca_movida.connect(lambda t: self.mover_cabeca(t, de_clique=True))
        self.onda.selecao_mudou.connect(self._selecao_da_onda)
        self.onda.visao_mudou.connect(self._visao_mudou)
        self.onda.tocar_pedido.connect(self.acao_tocar)
        self.leitor.mudou.connect(self._onda_mudou)
        self.leitor.falhou.connect(lambda c, e: self.log(_t("Não consegui ler um pedaço da onda: %s") % e))
        self._t_onda = QTimer(self)
        self._t_onda.setSingleShot(True)
        self._t_onda.setInterval(150)
        self._t_onda.timeout.connect(self._mostrar_onda)
        self.indice.bloco_pronto.connect(self._bloco_pronto)
        self.indice.ocupado.connect(self._indice_ocupado)
        self.previa_quadro.pronto.connect(self._quadro_pronto)
        self.previa_quadro.falhou.connect(lambda n, e: None)
        self.previa_plano.pronto.connect(self._plano_pronto)
        self.previa_bordas.pronto.connect(self._bordas_prontas)
        self.previa_plano.falhou.connect(self._plano_falhou)
        self.player.posicao.connect(self._tocando)
        self.player.mudou.connect(self._tocando_mudou)
        self.player.falhou.connect(lambda e: self.aviso(_t("Não consegui tocar: %s") % e))
        self._t_quadro = QTimer(self)
        self._t_quadro.setSingleShot(True)
        self._t_quadro.setInterval(90)
        self._t_quadro.timeout.connect(self._pedir_quadro)
        self._t_plano = QTimer(self)
        self._t_plano.setSingleShot(True)
        self._t_plano.setInterval(250)
        self._t_plano.timeout.connect(self._pedir_plano)

    # ------------------------------------------------ mensagens
    def log(self, texto):
        self.registro.appendPlainText(texto)

    def aviso(self, texto, segundos=8):
        self.statusBar().showMessage(texto, segundos * 1000)

    def erro(self, titulo, texto, detalhe=None):
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(NOME_APP)
        box.setText(titulo)
        box.setInformativeText(texto)
        if detalhe:
            box.setDetailedText(detalhe)
        box.exec()

    def _conferir_ffmpeg(self):
        if not core.ffmpeg_ok(self.ferr):
            self.erro(_t("O FFmpeg não foi encontrado."),
                      _t("O EternalCut usa o FFmpeg (o mesmo do EternalDub) para ler e copiar os arquivos.\n\n"
                      "Coloque ffmpeg.exe e ffprobe.exe ao lado do EternalCut.exe, ou instale com:\n"
                      "    winget install Gyan.FFmpeg\n\nDepois abra o EternalCut de novo, ou indique o caminho em "
                      "Opções."))
            return
        problemas = core.checar_recursos(self.ferr)
        if problemas:
            self.erro(_t("Este FFmpeg não serve."), "\n".join(problemas))
        self.log("%s %s · %s" % (NOME_APP, VERSAO, core.versao_ffmpeg(self.ferr)))

    def _ocupado(self):
        return self.tarefa is not None

    def _atualizar_estado(self):
        tem = self.filme is not None
        livre = not self._ocupado()
        for a in (self.a_tocar, self.a_ouvir_trecho, self.a_inicio, self.a_fim, self.a_lista,
                  self.a_ver_trecho, self.a_zoom_mais, self.a_zoom_menos, self.a_ver_tudo):
            a.setEnabled(tem)
        pode_salvar = tem and livre and self.sel is not None
        self.a_salvar.setEnabled(pode_salvar)
        self.b_salvar.setEnabled(pode_salvar)
        self.a_abrir.setEnabled(livre)
        self._mostrar_propagandas_botoes()
        tem_ponta = self.plano is not None or (self._formato() == "celular" and self.sel is not None)
        self.b_ver_primeiro.setEnabled(tem_ponta)
        self.b_ver_ultimo.setEnabled(tem_ponta)
        if self.sel:
            self.lb_duracao.setText("%s  (%s)" % (core.fmt_duracao(self.sel[1] - self.sel[0]),
                                                  self._texto_quadros(self.sel)))
        else:
            self.lb_duracao.setText("-")

    # ------------------------------------------------ abrir
    def acao_abrir(self, *_):
        pasta = self.cfg.value("pasta", "")
        c, _ = QFileDialog.getOpenFileName(self, _t("Abrir filme"), pasta,
                                           _t("Vídeos (*.mkv *.mka *.mp4 *.m4v *.mov *.webm *.avi *.ts *.m2ts *.mts *.mpg *.mpeg *.vob);;"
                                           "Todos os arquivos (*)"))
        if c:
            self.abrir(os.path.normpath(c))

    def abrir(self, caminho):
        if self._ocupado():
            return
        try:
            filme = core.sondar(caminho, self.ferr)
        except Exception as e:
            self.erro(_t("Não consegui abrir o arquivo."), str(e))
            return
        if not filme.fluxos:
            self.erro(_t("O arquivo não tem nenhuma faixa."), caminho)
            return
        self.player.parar(silencioso=True)
        self.imagem_tocando.parar()
        self.leitor.parar()
        self.indice.esquecer()
        self.indice.BLOCO = core.bloco_indice(filme)
        self.filme = filme
        self.cfg.setValue("pasta", os.path.dirname(caminho))
        self.blocos = {}
        self.sel = None
        self.plano = None
        self.trechos = []
        self.tab_trechos.setRowCount(0)
        self.analise = None
        self.onda.set_zonas([])
        self._mostrar_propagandas()
        self.onda.set_quadros(np.zeros(0), np.zeros(0, bool))
        self.onda.set_selecao(None)
        self.onda.set_corte(None)
        self.onda.set_onda(None)
        self.onda.set_chaves(filme.chaves)
        self.onda.set_duracao(filme.fim())
        self.ed_inicio.clear()
        self.ed_fim.clear()
        ui_curto(self.lb_plano, _t("Marque um trecho"), _t("Marque um trecho arrastando na onda, ou digite o início e o fim."))
        self.setWindowTitle("%s — %s" % (os.path.basename(caminho), NOME_APP))
        # faixas
        self.lista_faixas.blockSignals(True)
        self.lista_faixas.clear()
        padrao = set(core.fluxos_padrao(filme))
        for f in filme.fluxos:
            it = QListWidgetItem(f.rotulo())
            it.setData(Qt.ItemDataRole.UserRole, f.idx)
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            it.setCheckState(Qt.CheckState.Checked if f.idx in padrao else Qt.CheckState.Unchecked)
            if f.capa():
                it.setToolTip(_t("Capa embutida: não faz parte do filme"))
                it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEnabled)
            self.lista_faixas.addItem(it)
        self.lista_faixas.blockSignals(False)
        self.cb_onda.blockSignals(True)
        self.cb_onda.clear()
        for a in filme.audios:
            self.cb_onda.addItem(a.rotulo())
        padrao_a = next((a.pos for a in filme.audios if a.disposicao.get("default")), 0)
        self.cb_onda.setCurrentIndex(padrao_a if filme.audios else -1)
        self.cb_onda.blockSignals(False)
        self.onda_pos = padrao_a
        self.leitor.abrir(filme, padrao_a)
        self._info_formato()
        v = filme.video
        tam = "%.1f MB" % (filme.tamanho / 1e6) if filme.tamanho < 2e9 else "%.2f GB" % (filme.tamanho / 1e9)
        ui_curto(self.lb_info, "%s · %s" % (fmt(filme.duracao), tam),
                 _t("%s\nDuração %s · %s · %s") % (caminho, fmt(filme.duracao), filme.formato.split(",")[0], tam))
        self.log("")
        self.log(_t("Aberto: %s") % caminho)
        for f in filme.fluxos:
            self.log("  %s" % f.rotulo())
        if not filme.formato.startswith("matroska"):
            self.log(_t("  (o EternalCut foi feito para MKV; este arquivo é %s: o trecho sai em MKV, com os horários "
                     "em milissegundos)") % filme.formato.split(",")[0])
        if v is not None and v.intra():
            self.log(_t("  O vídeo só tem quadros completos (%s): o corte é exato em qualquer quadro.") % v.codec)
        if filme.chaves is not None:
            self.log(_t("  Índice do MKV lido: %d quadros-chave (aparecem na hora; a onda é lida primeiro onde você "
                     "estiver olhando).") % len(filme.chaves))
        if v is not None and v.hdr():
            self.log(_t("  Vídeo HDR (%s): a imagem da prévia é convertida para SDR, para não aparecer lavada.")
                     % v.cor_transferencia)
        self.mover_cabeca(0.0)
        self._ler_onda()
        self._atualizar_estado()

    def _ler_onda(self):
        if self.filme is None or not self.filme.audios:
            self.onda.set_onda(None, rotulo=_t("sem áudio"))
            return
        a = self.filme.audios[self.onda_pos]
        self.onda.rotulo = a.rotulo()
        self.leitor.faixa(self.onda_pos)
        self._mostrar_onda()

    def _mudou_onda(self, i):
        if self.filme is None or i < 0:
            return
        self.onda_pos = i
        self._ler_onda()
        self._info_formato()
        if self.sel and self._formato() != "mkv":
            self.definir_selecao(*self.sel)

    def _onda_mudou(self, caminho):
        if self.filme and caminho == self.filme.caminho and not self._t_onda.isActive():
            self._t_onda.start()

    def _mostrar_onda(self):
        if self.filme is None or not self.filme.audios:
            return
        r = self.leitor.onda(self.onda_pos)
        if r is None:
            self.onda.set_onda(None)
            return
        env, lido = r
        if not lido.any():
            self.onda.set_onda(None)
            return
        self.onda.set_onda(env, lido)

    # ------------------------------------------------ indice de quadros
    def _visao_mudou(self, a, b):
        if self.filme is None:
            return
        self.leitor.focar(a, b, self.onda.cabeca)            # a onda le primeiro o que esta na tela
        if self.filme.video is None:
            return
        # com zoom: le os quadros do que aparece. Com o indice do MKV os quadros-chave ja estao todos na tela; a
        # lista completa (cada quadro) so faz falta quando os quadros aparecem (zoom forte)
        limite = max(10.0, self.onda.width() / 40.0) if self.filme.chaves is not None else 240.0
        if (b - a) <= limite:
            B = self.indice.BLOCO
            blocos = [k for k in range(max(0, int(a // B)), int(b // B) + 1) if k not in self.blocos]
            self.indice.pedir(self.filme, blocos[:12])

    def _pedir_blocos_em(self, t, urgente=True):
        if self.filme is None or self.filme.video is None:
            return
        B = self.indice.BLOCO
        k = int(max(0.0, float(t)) // B)
        falta = [x for x in (k, k - 1, k + 1) if x >= 0 and x not in self.blocos]   # o do ponto primeiro
        if falta:
            self.indice.pedir(self.filme, falta, urgente)

    def _indice_ocupado(self, ocupado):
        """Um disco, um trabalho de cada vez: a leitura da onda espera entre um pedaco e outro enquanto os quadros
        do ponto escolhido sao lidos, e continua depois."""
        if ocupado:
            self.leitor.segurar()
        else:
            self.leitor.soltar()

    def _bloco_pronto(self, caminho, b, ts, ks):
        if self.filme is None or caminho != self.filme.caminho:
            return
        self.blocos[b] = (ts, ks)
        chaves = sorted(self.blocos)
        T = np.concatenate([self.blocos[k][0] for k in chaves]) if chaves else np.zeros(0)
        K = np.concatenate([self.blocos[k][1] for k in chaves]) if chaves else np.zeros(0, bool)
        self.onda.set_quadros(T, K)
        if self.sel is not None and self._sel_aproximada:
            self._reencaixar()

    def _quadros_em_volta(self, t):
        """(tempos, chaves) do bloco de t e dos vizinhos, se ja lidos."""
        B = self.indice.BLOCO
        k = int(max(0.0, float(t)) // B)
        partes = [self.blocos[x] for x in (k - 1, k, k + 1) if x in self.blocos]
        if k not in self.blocos:
            return None
        return np.concatenate([p[0] for p in partes]), np.concatenate([p[1] for p in partes])

    def _dur_quadro(self):
        v = self.filme.video if self.filme else None
        return float(1 / v.fps) if v is not None and v.fps else 0.04

    def quadro_de(self, t):
        """Inicio (s) do quadro que esta na tela no tempo t (None se a lista de quadros ainda nao foi lida)."""
        q = self._quadros_em_volta(t)
        if q is None or not len(q[0]):
            return None
        ts = q[0]
        i = int(np.searchsorted(ts, float(t) + 1e-7, side="right")) - 1
        if i < 0:                                    # o quadro comeca no bloco anterior, ainda nao lido
            return float(ts[0]) if float(t) < float(ts[0]) and float(t) < 1e-3 else None
        return float(ts[i])

    _sel_aproximada = False

    def encaixar(self, t, borda="ponto"):
        """
        Gruda um tempo no quadro certo: 'ponto' e 'inicio' = inicio do quadro que esta na tela em t; 'fim' = fim do
        quadro que esta na tela em t (o primeiro quadro que comeca em t ou depois: um fim no meio de um quadro
        inclui esse quadro).
        """
        if self.filme is None or self.filme.video is None:
            return t
        q = self._quadros_em_volta(t)
        if q is None or not len(q[0]):
            self._pedir_blocos_em(t)
            self._sel_aproximada = True
            return t
        ts = q[0]
        if borda == "fim":
            i = int(np.searchsorted(ts, float(t) - 1e-7, side="left"))
            if i >= len(ts):
                if float(t) >= self.onda.duracao - self._dur_quadro():   # depois do ultimo quadro do filme
                    return min(float(ts[-1]) + self._dur_quadro(), self.onda.duracao) if len(ts) else t
                self._pedir_blocos_em(t + self.indice.BLOCO)
                self._sel_aproximada = True
                return t
            return float(ts[i])
        i = int(np.searchsorted(ts, float(t) + 1e-7, side="right")) - 1
        if i < 0:
            if float(t) < float(ts[0]) and float(t) < 1e-3:
                return float(ts[0])
            self._pedir_blocos_em(t - self.indice.BLOCO)
            self._sel_aproximada = True
            return t
        return float(ts[i])

    def _reencaixar(self):
        self._sel_aproximada = False
        s, e = self.sel
        ns, ne = self.encaixar(float(s), "inicio"), self.encaixar(float(e), "fim")
        if (ns, ne) != (float(s), float(e)) and ne > ns:
            self.definir_selecao(ns, ne)

    # ------------------------------------------------ cabeca (ponto escolhido) e imagem
    def _cabeca(self):
        return self.onda.cabeca

    def mover_cabeca(self, t, de_clique=False):
        if self.filme is None:
            return
        t = min(max(0.0, float(t)), max(0.0, self.onda.duracao))
        if not de_clique:
            t = self.encaixar(t, "ponto")
        if self.player.tocando():
            self.player.parar()
        self.onda.set_cabeca(t, seguir=True)
        self.leitor.focar(*self.onda.visiveis(), t)
        self._pedir_blocos_em(t)
        self._mostrar_cabeca()
        self._t_quadro.start()

    def _mostrar_cabeca(self):
        t = self._cabeca()
        q = self.quadro_de(t)
        texto = _t("Linha azul: %s") % fmt(t)
        if q is not None:
            ts, ks = self._quadros_em_volta(t)
            i = int(np.searchsorted(ts, q))
            chave = bool(ks[i]) if i < len(ks) else False
            texto += _t("   ·   quadro que começa em %s%s") % (fmt(q), _t("  (QUADRO-CHAVE)") if chave else "")
            if self.filme.video and self.filme.video.fps:
                texto += _t("   ·   nº %d") % int(round(q * float(self.filme.video.fps)))
        curto = fmt(t)
        if q is not None:
            if self.filme.video and self.filme.video.fps:
                curto += _t(" · q%d") % int(round(q * float(self.filme.video.fps)))
            curto += _t(" · ◆ chave") if chave else ""
        ui_curto(self.lb_cabeca, curto, texto)

    def _pedir_quadro(self, t=None):
        if self.filme is None or self.filme.video is None:
            return
        t = self._cabeca() if t is None else t
        q = self.quadro_de(t)
        alvo = q if q is not None else t
        largura = max(320, min(1280, int(self.previa.width() * self.devicePixelRatioF()) // 2 * 2))
        ferr, filme, leitor = self.ferr, self.filme, self.leitor

        campo = self._campo_do_show(alvo)

        def fazer(cancelar):
            leitor.segurar()                          # a onda espera: o disco le primeiro a imagem pedida
            try:
                return alvo, core.quadro_png(ferr, filme, alvo, largura, cancelar, campo=campo)
            finally:
                leitor.soltar()
        self._n_quadro = self.previa_quadro.pedir(fazer)

    def _campo_do_show(self, t):
        """Num quadro meio show / meio propaganda (fim de um intervalo), a previa mostra o campo do show."""
        if self.analise is not None:
            fd = self._dur_quadro()
            for b in self.analise.blocos:
                if b.ativo and b.meio_fim and abs(b.fim - t) < fd / 3:
                    return 1
        return 0

    def _quadro_pronto(self, n, r):
        if n != self._n_quadro or self.player.tocando():
            return
        t, png = r
        img = QImage.fromData(png, "PNG") if png else QImage()
        if not img.isNull():
            self.previa.mostrar(img, fmt(t))

    def passo_quadro(self, d):
        if self.filme is None:
            return
        t = self._cabeca()
        q = self._quadros_em_volta(t)
        if q is None:
            self.mover_cabeca(t + d * self._dur_quadro(), de_clique=True)
            return
        ts = q[0]
        atual = self.quadro_de(t)
        if atual is None:
            self.mover_cabeca(t + d * self._dur_quadro(), de_clique=True)
            return
        i = int(np.searchsorted(ts, atual))
        j = min(max(0, i + d), len(ts) - 1)
        self.mover_cabeca(float(ts[j]))

    def passo_chave(self, d):
        if self.filme is None:
            return
        t = self._cabeca()
        if self.filme.chaves is not None:            # pelo indice do MKV: na hora, em qualquer ponto do filme
            atual = self.quadro_de(t)
            atual = t if atual is None else atual
            alvo = core.chave_antes(self.filme, atual - 1e-3) if d < 0 else core.chave_depois(self.filme, atual)
            if alvo is not None:
                self.mover_cabeca(alvo)
                if not (self.onda.visiveis()[0] <= alvo <= self.onda.visiveis()[1]):
                    self.onda.centralizar(alvo)
            return
        q = self._quadros_em_volta(t)
        if q is None:
            self._pedir_blocos_em(t)
            self.aviso(_t("Lendo os quadros-chave daqui... tente de novo num instante."))
            return
        ts, ks = q
        chaves = ts[ks]
        atual = self.quadro_de(t) or t
        if d < 0:
            c = chaves[chaves < atual - 1e-6]
            alvo = float(c[-1]) if len(c) else None
        else:
            c = chaves[chaves > atual + 1e-6]
            alvo = float(c[0]) if len(c) else None
        if alvo is None:                             # fora do que ja foi lido: le o bloco vizinho
            self._pedir_blocos_em(atual + d * self.indice.BLOCO)
            self.aviso(_t("Lendo os quadros-chave do bloco vizinho... tente de novo num instante."))
            return
        self.mover_cabeca(alvo)

    def _ir_para(self):
        try:
            t = core.ler_tempo(self.ed_ir.text(), self.filme.video.fps if self.filme and self.filme.video else None)
        except ValueError as e:
            self.aviso(str(e))
            return
        self.mover_cabeca(float(t))
        self.onda.centralizar(float(t))

    def ir_borda(self, i):
        if self.sel is None:
            return
        t = float(self.sel[i])
        if i == 1:                                   # o ultimo quadro que entra (o fim e exclusivo)
            t = max(float(self.sel[0]), t - 1e-4)
        self.mover_cabeca(t)
        self.onda.centralizar(t)

    # ------------------------------------------------ trecho
    def _texto_quadros(self, sel):
        q = self._quadros_em_volta(sel[0])
        q2 = self._quadros_em_volta(sel[1])
        if self.filme and self.filme.video and self.filme.video.fps:
            n = int(round(float(sel[1] - sel[0]) * float(self.filme.video.fps)))
            return _t("%s%d quadros") % ("" if q is not None and q2 is not None else "~", n)
        return ""

    def definir_selecao(self, s, e, final=True):
        if self.filme is None:
            return
        s, e = max(0.0, float(s)), min(float(e), self.onda.duracao + 1)
        if e <= s:
            return
        self.sel = (core.frac(s), core.frac(e))
        self.onda.set_selecao((s, e))
        self.ed_inicio.setText(fmt(s))
        self.ed_fim.setText(fmt(e))
        self._atualizar_estado()
        if final:
            self.plano = None
            self.onda.set_corte(None)
            ui_curto(self.lb_plano, _t("Calculando…"), _t("Calculando onde o corte cai..."))
            self._t_plano.start()

    def _selecao_da_onda(self, s, e, final):
        self.sel = (core.frac(s), core.frac(e))
        self.ed_inicio.setText(fmt(s))
        self.ed_fim.setText(fmt(e))
        self._atualizar_estado()
        if final:
            self.definir_selecao(s, e)

    def marcar(self, borda):
        if self.filme is None:
            return
        t = self._cabeca()
        if borda == 0:
            s = self.encaixar(t, "inicio")
            e = float(self.sel[1]) if self.sel and float(self.sel[1]) > s else \
                self.encaixar(s + 10.0, "fim")
        else:
            q = self.quadro_de(t)
            e = (q if q is not None else t) + self._dur_quadro() * 0.5
            e = self.encaixar(e, "fim")                  # o quadro da linha azul entra
            s = float(self.sel[0]) if self.sel and float(self.sel[0]) < e else max(0.0, self.encaixar(e - 10, "inicio"))
        self.definir_selecao(s, e)

    def _digitou(self, borda):
        if self.filme is None:
            return
        ed = self.ed_inicio if borda == 0 else self.ed_fim
        texto = ed.text().strip()
        if not texto:
            return
        try:
            t = float(core.ler_tempo(texto, self.filme.video.fps if self.filme.video else None))
        except ValueError as e:
            self.aviso(str(e))
            return
        t = self.encaixar(t, "inicio" if borda == 0 else "fim")
        if borda == 0:
            e = float(self.sel[1]) if self.sel and float(self.sel[1]) > t else self.encaixar(t + 10, "fim")
            novo = (t, e)
        else:
            s = float(self.sel[0]) if self.sel and float(self.sel[0]) < t else max(0.0, self.encaixar(t - 10, "inicio"))
            novo = (s, t)
        if self.sel is None or (core.frac(novo[0]), core.frac(novo[1])) != self.sel:
            self.definir_selecao(*novo)
            self.mover_cabeca(novo[borda] if borda == 0 else max(novo[0], novo[1] - 1e-4))
            if not (self.onda.visiveis()[0] <= novo[borda] <= self.onda.visiveis()[1]):
                self.onda.centralizar(novo[borda])

    def ver_trecho(self):
        if self.sel:
            a, b = float(self.sel[0]), float(self.sel[1])
            if self.plano:
                a, b = min(a, float(self.plano.v0)), max(b, float(self.plano.vfim))
            self.onda.ver(a, b)

    def _modo(self):
        if self.r_exato.isChecked():
            return "exato"
        return "seguinte" if self.r_seguinte.isChecked() else "anterior"

    def _exato_aqui(self, modo=None, formato=None):
        """True se o trecho vai ser gravado no quadro exato (modo exato + MKV + video que da para emendar)."""
        modo = modo or self._modo()
        formato = formato or self._formato()
        return (modo == "exato" and formato == "mkv" and self.filme is not None and anuncios is not None
                and not anuncios.motivo_sem_exato(self.filme))

    def _mudou_modo(self):
        self.cfg.setValue("modo", self._modo())
        if self.sel:
            self.definir_selecao(*self.sel)

    # ------------------------------------------------ formato (MKV / MP4 / MP4 para celular)
    def _formato(self):
        if self.r_celular.isChecked():
            return "celular"
        return "mp4" if self.r_mp4.isChecked() else "mkv"

    def _audio_mp4(self):
        """O audio que vai para o MP4: o que a pessoa esta ouvindo, se estiver marcado nas faixas."""
        if self.filme is None or not self.filme.audios:
            return -1
        incl = set(self._incluir())
        marcados = [a for a in self.filme.audios if a.idx in incl]
        if not marcados:
            return -1
        if any(a.pos == self.onda_pos for a in marcados):
            return self.onda_pos
        return marcados[0].pos

    def _opcoes_formato(self):
        return {"audio": self._audio_mp4(), "altura": self.cb_altura.currentData() or "1080",
                "bordas": self.cb_bordas.isChecked(), "incluir": self._incluir()}

    def _nome_formato(self, formato, opcoes=None):
        if formato == "celular":
            return _t("MP4 celular %s") % ({"original": "original"}.get((opcoes or {}).get("altura"), "%sp" % (
                (opcoes or {}).get("altura") or "1080")))
        return {"mp4": _t("MP4 sem perda")}.get(formato, "MKV")

    def _mudou_formato(self):
        f = self._formato()
        self.cfg.setValue("formato", f)
        self.cfg.setValue("altura", self.cb_altura.currentData() or "1080")
        self.cfg.setValue("bordas", "1" if self.cb_bordas.isChecked() else "0")
        self._info_formato()
        if self.sel:
            self.definir_selecao(*self.sel)

    def _info_formato(self):
        f = self._formato()
        celular = f == "celular"
        self.cb_altura.setEnabled(celular)
        self.cb_bordas.setEnabled(celular)
        self.caixa_modo.setEnabled(not celular)
        ui_curto(self.b_salvar, _t("  Salvar %s…  ") % ("MKV" if f == "mkv" else "MP4"), _t("  Salvar trecho (%s)...  ") % ("MKV" if f == "mkv" else "MP4"))
        texto, cor, curto = "", "#aaa", ""
        if self.filme is not None:
            v = self.filme.video
            if f == "mp4" and (v is None or v.codec not in core.MP4_VIDEO_COPIA):
                texto, cor = (_t("O vídeo deste arquivo é %s: o MP4 sem perda só leva H.264, HEVC ou AV1. Use o MP4 "
                              "para celular (recodifica) ou o MKV.") % (v.codec if v else _t("nenhum"))), "#f88"
                curto = _t("✗ MP4 não leva %s") % (v.codec if v else _t("este arquivo"))
            elif f in ("mp4", "celular"):
                pos = self._audio_mp4()
                if pos < 0:
                    texto = _t("O MP4 vai sem áudio (nenhuma faixa de áudio marcada na aba Faixas).")
                    curto = _t("⚠ sem áudio")
                else:
                    a = self.filme.audios[pos]
                    vira = _t("copiado") if f == "mp4" and a.codec in core.MP4_AUDIO_COPIA else \
                        _t("convertido para AAC %d kb/s estéreo") % core.AAC_KBPS
                    texto = (_t("O MP4 leva 1 áudio — o que você está ouvindo (aba Faixas → \"Onda e som de\"): %s, %s.")
                             % (a.rotulo(), vira))
                    curto = "♪ %s · %s" % (a.titulo or a.idioma or a.codec, _t("copiado") if vira == _t("copiado") else "AAC %d" % core.AAC_KBPS)
                if celular and v is not None and v.hdr():
                    texto += _t(" A imagem HDR vira SDR (cores certas no celular).")
                    curto += " · HDR→SDR"
                if f == "mp4" and v is not None and v.hdr():
                    texto += (_t(" Atenção: o vídeo continua HDR (%s) — muitos editores de celular mostram HDR lavado; "
                              "o MP4 para celular converte.") % v.codec)
                    curto += " · ⚠ HDR"
        ui_curto(self.lb_formato, "<span style='color:%s'>%s</span>" % (cor, html.escape(curto)) if texto else "", texto)

    def _incluir(self):
        out = []
        for i in range(self.lista_faixas.count()):
            it = self.lista_faixas.item(i)
            if it.checkState() == Qt.CheckState.Checked:
                out.append(int(it.data(Qt.ItemDataRole.UserRole)))
        return out

    def _mudou_faixas(self):
        if self.sel:
            self.definir_selecao(*self.sel)

    # ------------------------------------------------ previa do plano
    def _pedir_plano(self):
        if self.filme is None or self.sel is None:
            return
        ferr, filme, (s, e), modo, incl = self.ferr, self.filme, self.sel, self._modo(), self._incluir()
        formato = self._formato()
        self._info_formato()
        if formato == "celular":
            self._plano_celular()
            return
        if formato == "mp4" and filme.video is not None:
            pos = self._audio_mp4()
            a = filme.audios[pos] if pos >= 0 else None
            incl = [filme.video.idx] + ([a.idx] if a is not None and a.codec in core.MP4_AUDIO_COPIA else [])
        if not incl:
            ui_curto(self.lb_plano, _t("⚠ Sem faixas"), _t("<b>Nenhuma faixa marcada</b> na aba Faixas."))
            return
        leitor = self.leitor

        def fazer(cancelar):
            leitor.segurar()                          # a onda espera: o disco le primeiro a previa do corte
            try:
                return core.montar_plano(ferr, filme, s, e, "anterior" if modo == "exato" else modo, incl,
                                         com_hash=False, cancelar=cancelar, previa=True)
            finally:
                leitor.soltar()
        self._n_plano = self.previa_plano.pedir(fazer)

    def _plano_celular(self):
        """MP4 para celular: o corte e no quadro exato marcado (nao depende de quadro-chave)."""
        self.plano = None
        s, e = self.sel
        self.onda.set_corte((s, e))
        v = self.filme.video
        linhas = []
        if v is None:
            linhas.append(_t("<span style='color:#f88'>O MP4 para celular precisa de um vídeo.</span>"))
        else:
            n = ""
            if v.fps:
                n = _t(" (%d quadros)") % int(round(float(e - s) * float(v.fps)))
            linhas.append(_t("<b>MP4 para celular:</b> %s → %s (%s%s)") % (fmt(s), fmt(e), core.fmt_duracao(e - s), n))
            linhas.append(_t("<span style='color:#7d7'>Começa e termina EXATAMENTE nos quadros marcados: o vídeo é "
                          "recodificado, não precisa de quadro-chave.</span>"))
            pos = self._audio_mp4()
            if pos >= 0:
                linhas.append(_t("<b>Áudio:</b> %s → AAC, cortado na mesma amostra do primeiro quadro.")
                              % self.filme.audios[pos].rotulo())
            alt = self.cb_altura.currentData() or "1080"
            caixa = core.CELULAR_CAIXAS.get(alt)
            w, h = core.tamanho_saida(v.largura, v.altura, v.sar, caixa)
            linhas.append(_t("<span style='color:#999'>Imagem até %dx%d, H.264 CRF %s%s. Conferido depois de gravar "
                          "(quadros, imagem e som das pontas).</span>") % (
                              w, h, self.cfg.value("crf", 18),
                              _t(", sem as barras pretas") if self.cb_bordas.isChecked() else ""))
        if v is None:
            resumo = _t("<span style='color:#f88'>✗ sem vídeo</span>")
        else:
            resumo = _t("%s → %s · %s<br><span style='color:#7d7'>✓ exato</span> · %dx%d") % (
                fmt(s), fmt(e), core.fmt_duracao(e - s), w, h)
        ui_curto(self.lb_plano, resumo, "<br>".join(linhas))
        self._atualizar_estado()

    def _plano_falhou(self, n, texto):
        if n == self._n_plano:
            self.plano = None
            ui_curto(self.lb_plano, "<span style='color:#f88'>✗ %s</span>" % html.escape(texto.strip().split("\n")[0][:70]),
                     "<span style='color:#f88'>%s</span>" % texto.replace("\n", "<br>"))
            self._atualizar_estado()

    def _plano_pronto(self, n, plano):
        if n != self._n_plano:
            return
        self.plano = plano
        self.onda.set_corte((plano.v0, plano.vfim))
        p = plano
        linhas, resumo = [], []
        cor_ok, cor_av = "#7d7", "#fb5"

        def marca(cor, txt):
            resumo.append("<span style='color:%s'>%s</span>" % (cor, txt))
        if self._modo() == "exato" and self.filme is not None:
            motivo = anuncios.motivo_sem_exato(self.filme) if anuncios is not None else _t("falta o EternalCut_anuncios")
            if self._formato() != "mkv":
                linhas.append(_t("<span style='color:%s'>O quadro exato com remendo é só no MKV: o MP4 sem perda sai "
                              "do quadro-chave anterior.</span>") % cor_av)
                marca(cor_av, _t("⚠ exato só em MKV"))
            elif motivo:
                linhas.append(_t("<span style='color:%s'>Quadro exato indisponível: %s. Sai do quadro-chave anterior, "
                              "sem recodificar:</span>") % (cor_av, motivo))
                marca(cor_av, _t("⚠ sem quadro exato"))
            else:
                self._plano_exato(p)
                return
        if p.ref is not None:
            linhas.append(_t("<b>Vídeo:</b> %s → %s (%s)") % (fmt(p.v0), fmt(p.vfim), core.fmt_duracao(p.vfim - p.v0)))
            resumo.insert(0, "%s → %s · %s" % (fmt(p.v0), fmt(p.vfim), core.fmt_duracao(p.vfim - p.v0)))
            if p.v0 < p.S:
                linhas.append(_t("<span style='color:%s'>Começa %s antes do marcado (%d quadro(s)), no quadro-chave."
                              "</span>") % (cor_av, core.fmt_duracao(p.S - p.v0), p.quadros_antes))
                marca(cor_av, _t("⚠ início −%s · %d q") % (core.fmt_duracao(p.S - p.v0), p.quadros_antes))
                q = self._quadros_em_volta(float(p.S))
                k = core.chave_depois(self.filme, float(p.S))
                if q is not None:
                    seguintes = q[0][q[1] & (q[0] > float(p.S) + 1e-6)]
                    if len(seguintes):
                        k = float(seguintes[0])
                        n = int(np.sum((q[0] >= float(p.S) - 1e-6) & (q[0] < k - 1e-6)))
                        linhas.append(_t("O quadro-chave seguinte é em %s (%d quadro(s) depois do início marcado): "
                                      "escolha \"quadro-chave SEGUINTE\" se puder começar ali.") % (fmt(k), n))
                        k = None
                if k is not None:
                    linhas.append(_t("O quadro-chave seguinte é em %s (%s depois do início marcado): escolha "
                                  "\"quadro-chave SEGUINTE\" se puder começar ali.") % (fmt(k),
                                                                                    core.fmt_duracao(k - float(p.S))))
            elif p.v0 > p.S:
                linhas.append(_t("<span style='color:#f77'>Começa %s DEPOIS do marcado: %d quadro(s) do começo ficam "
                              "de fora.</span>") % (core.fmt_duracao(p.v0 - p.S), p.ref.quadros_cortados))
                marca("#f77", _t("⚠ início +%s · faltam %d q") % (core.fmt_duracao(p.v0 - p.S), p.ref.quadros_cortados))
            else:
                linhas.append(_t("<span style='color:%s'>Começa exatamente no marcado.</span>") % cor_ok)
                marca(cor_ok, _t("✓ início exato"))
            if p.quadros_depois:
                linhas.append(_t("<span style='color:%s'>Termina %d quadro(s) depois do marcado (o vídeo precisa "
                              "deles para mostrar os últimos).</span>") % (cor_av, p.quadros_depois))
                marca(cor_av, _t("⚠ fim +%d q") % p.quadros_depois)
            else:
                linhas.append(_t("<span style='color:%s'>Termina exatamente no marcado.</span>") % cor_ok)
                marca(cor_ok, _t("✓ fim exato"))
            if p.ref.gop_descartados:
                linhas.append(_t("Os %d quadro(s) de \"GOP aberto\" logo depois do quadro-chave ficam de fora (são de "
                              "antes dele e sairiam estragados).") % p.ref.gop_descartados)
            if p.ref.fluxo.intra():
                linhas.append(_t("<span style='color:%s'>Vídeo só de quadros completos: corte exato em qualquer "
                              "quadro.</span>") % cor_ok)
        ref = _t("vídeo") if p.ref is not None else _t("início marcado")
        for pf in p.fluxos:
            if pf.fluxo.tipo == "audio" and pf.ini is not None:
                nome = pf.fluxo.rotulo().split(" · ")[0] + " (" + pf.fluxo.codec + ")"
                if pf.ini == p.v0:
                    linhas.append(_t("<b>%s:</b> começa junto com o %s") % (nome, ref))
                else:
                    linhas.append(_t("<b>%s:</b> começa %s %s do %s") % (nome, core.fmt_duracao(abs(p.v0 - pf.ini)),
                                                                   _t("antes") if pf.ini < p.v0 else _t("depois"), ref))
        linhas.append(_t("<span style='color:#999'>Tudo é copiado sem recodificar; o arquivo novo começa no tempo %s "
                      "do filme. Uns %s.</span>") % (fmt(p.origem), self._tamanho_previsto(p)))
        for a in p.avisos:
            linhas.append("<span style='color:%s'>%s</span>" % (cor_av, a))
        if p.avisos:
            marca(cor_av, _t("⚠ %d aviso%s") % (len(p.avisos), "" if len(p.avisos) == 1 else "s"))
        resumo.append("<span style='color:#999'>%s</span>" % self._tamanho_previsto(p))
        ui_curto(self.lb_plano, "<br>".join(resumo), "<br>".join(linhas))
        self._atualizar_estado()

    def _plano_exato(self, p):
        """Previa do corte no quadro exato (MKV): o que e copiado e o que e recodificado nas pontas."""
        S, E = p.S, p.E
        self.plano = p
        self.onda.set_corte((S, E))
        v = self.filme.video
        cor_ok = "#7d7"
        n = ""
        if v.fps:
            n = _t(", %d quadros") % int(round(float(E - S) * float(v.fps)))
        linhas = [_t("<b>Vídeo:</b> %s → %s (%s%s)") % (fmt(S), fmt(E), core.fmt_duracao(E - S), n),
                  _t("<span style='color:%s'>Começa e termina EXATAMENTE nos quadros marcados.</span>") % cor_ok]
        refeitos = _t("copia tudo")
        if v.intra():
            linhas.append(_t("<span style='color:%s'>Vídeo só de quadros completos: nada é recodificado.</span>") % cor_ok)
        elif p.v0 < S:
            k, nq = None, None
            q = self._quadros_em_volta(float(S))
            if q is not None:
                seg = q[0][q[1] & (q[0] > float(S) + 1e-6)]
                if len(seg):
                    k = float(seg[0])
                    nq = int(np.sum((q[0] >= float(S) - 1e-6) & (q[0] < k - 1e-6)))
            if k is None:
                k = core.chave_depois(self.filme, float(S))
            cod = "H.264 qp 1" if v.codec == "h264" else "MPEG-2 q 1 (~50 dB)"
            refeitos = _t("refaz tudo")
            if k is not None and k < float(E):
                refeitos = _t("refaz %s") % (_t("%d q") % nq if nq is not None else core.fmt_duracao(k - float(S)))
                linhas.append(_t("Recodificados na qualidade máxima (%s): %s do início marcado até o quadro-chave de %s"
                              "; do quadro-chave em diante, copiado byte a byte.")
                              % (cod, _t("%d quadro(s)") % nq if nq is not None else core.fmt_duracao(k - float(S)),
                                 fmt(k)))
            else:
                linhas.append(_t("O trecho inteiro fica antes do próximo quadro-chave: é todo recodificado na qualidade "
                              "máxima (%s).") % cod)
            if p.quadros_depois:
                linhas.append(_t("No fim, os quadros que dependem de um quadro de depois do corte (até %d) também são "
                              "recodificados.") % p.quadros_depois)
                if refeitos != _t("refaz tudo"):
                    refeitos += " + %d" % p.quadros_depois
        else:
            linhas.append(_t("<span style='color:%s'>O início marcado já é um quadro-chave: o começo é copiado sem "
                          "recodificar.</span>") % cor_ok)
        for pf in p.fluxos:
            if pf.fluxo.tipo == "audio" and pf.ini is not None:
                nome = pf.fluxo.rotulo().split(" · ")[0] + " (" + pf.fluxo.codec + ")"
                linhas.append(_t("<b>%s:</b> copiado sem perda, cortado no pacote mais perto do primeiro quadro") % nome)
        fora = []
        incl = set(self._incluir())
        if any(f.idx in incl for f in self.filme.legendas):
            fora.append(_t("as legendas"))
        if self.filme.capitulos:
            fora.append(_t("os capítulos"))
        if any(f.idx in incl for f in self.filme.anexos):
            fora.append(_t("os anexos"))
        if fora:
            linhas.append(_t("<span style='color:#fb5'>No quadro exato vão o vídeo e os áudios; %s ficam de fora (use "
                          "\"quadro-chave ANTERIOR\" se precisar).</span>") % _t(" e ").join(fora))
        linhas.append(_t("<span style='color:#999'>Conferido depois de gravar (pacotes copiados, emendas e som). "
                      "Uns %s.</span>") % self._tamanho_previsto(p))
        resumo = ["%s → %s · %s" % (fmt(S), fmt(E), core.fmt_duracao(E - S)),
                  _t("<span style='color:%s'>✓ exato</span> · %s") % (cor_ok, refeitos)]
        if fora:
            resumo.append(_t("<span style='color:#fb5'>⚠ sem %s</span>") % ", ".join(x.split(" ")[-1] for x in fora))
        resumo.append("<span style='color:#999'>%s</span>" % self._tamanho_previsto(p))
        ui_curto(self.lb_plano, "<br>".join(resumo), "<br>".join(linhas))
        self._atualizar_estado()

    def _tamanho_previsto(self, p):
        if self.filme and self.filme.duracao:
            mb = self.filme.tamanho * float(p.vfim - p.v0) / self.filme.duracao / 1e6
            return "%.0f MB" % mb if mb >= 10 else "%.1f MB" % mb
        return "?"

    def _ver_ponta(self, i):
        if self.plano is None and not (self._formato() == "celular" and self.sel):
            return
        v0, vfim = (self.plano.v0, self.plano.vfim) if self.plano is not None else self.sel
        if self.sel and self._exato_aqui():
            v0, vfim = self.sel                       # quadro exato: as pontas sao as marcadas
        t = float(v0) if i == 0 else float(vfim) - 1e-4
        self.mover_cabeca(t)
        self.onda.centralizar(t)

    # ------------------------------------------------ tocar
    def _comando_som(self, t):
        if not self.filme.audios:
            return None
        return core.comando_audio_previa(self.ferr, self.filme, self.onda_pos, t, ReprodutorAudio.TAXA)

    def acao_tocar(self, *_):
        if self.filme is None:
            return
        if self.player.tocando():
            self.player.parar()
            return
        self._tocar(self._cabeca(), None)

    def acao_ouvir_trecho(self, *_):
        if self.filme is None or self.sel is None:
            return
        if self.player.tocando():
            self.player.parar()
        self._tocar(float(self.sel[0]), float(self.sel[1]))

    def _tocar(self, t, ate):
        cmd = self._comando_som(t)
        if cmd is None:
            self.aviso(_t("O arquivo não tem áudio para tocar."))
            return
        self.imagem_tocando.iniciar(self.ferr, self.filme, t)
        self._parar_em = ate
        self.player.tocar(cmd, t, ate)

    def _tocando(self, t):
        self.onda.set_cabeca(t, seguir=True)
        img = self.imagem_tocando.quadro_para(t)
        if img is not None:
            self.previa.mostrar(img, fmt(t))
        self.lb_cabeca.setText("▶ %s" % fmt(t))

    def _tocando_mudou(self, tocando):
        self.b_tocar.setText(_t("■ Parar") if tocando else _t("▶ Ouvir"))
        self.a_tocar.setText(_t("Parar") if tocando else _t("Ouvir"))
        if not tocando:
            self.imagem_tocando.parar()
            t = self.player.tempo_atual()
            self.onda.set_cabeca(t)
            self._mostrar_cabeca()
            self._t_quadro.start()

    # ------------------------------------------------ lista de trechos
    def _nome_trecho(self, s, e):
        def hms(t):
            t = int(float(t))
            return "%dh%02dm%02ds" % (t // 3600, t // 60 % 60, t % 60)
        return _t("trecho %s-%s") % (hms(s), hms(e))

    def acao_adicionar(self, *_):
        if self.sel is None:
            self.aviso(_t("Marque um trecho primeiro."))
            return
        s, e = self.sel
        self.trechos.append({"nome": self._nome_trecho(s, e), "S": s, "E": e, "modo": self._modo(),
                             "incluir": self._incluir(), "formato": self._formato(),
                             "opcoes": self._opcoes_formato()})
        self._mostrar_lista()
        self.aviso(_t("Trecho adicionado à lista (%d).") % len(self.trechos))

    def _mostrar_lista(self):
        self.tab_trechos.blockSignals(True)
        self.tab_trechos.setRowCount(len(self.trechos))
        for r, t in enumerate(self.trechos):
            for c, v in enumerate((t["nome"], fmt(t["S"]), fmt(t["E"]), core.fmt_duracao(t["E"] - t["S"]),
                                   self._nome_formato(t.get("formato", "mkv"), t.get("opcoes")))):
                it = QTableWidgetItem(v)
                if c:
                    it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
                elif t.get("mini") is not None:
                    it.setIcon(t["mini"])
                if not c:
                    self.tab_trechos.setRowHeight(r, 42)
                self.tab_trechos.setItem(r, c, it)
        self.tab_trechos.blockSignals(False)
        faltam = [(t, float(t["S"])) for t in self.trechos if "mini" not in t]
        if faltam and self.filme is not None and self.filme.video is not None:
            ferr, filme = self.ferr, self.filme
            self.previa_lista.pedir(lambda cancelar: [(t, core.quadro_png(ferr, filme, s, 128, cancelar))
                                                      for t, s in faltam])

    def _miniaturas_da_lista(self, _n, prontas):
        """O 1º quadro de cada trecho da lista, lido em segundo plano."""
        for t, png in prontas:
            img = QImage.fromData(png, "PNG") if png else QImage()
            t["mini"] = None if img.isNull() else QIcon(QPixmap.fromImage(img))
        self.tab_trechos.blockSignals(True)
        for r, t in enumerate(self.trechos):
            it = self.tab_trechos.item(r, 0)
            if it is not None and t.get("mini") is not None:
                it.setIcon(t["mini"])
        self.tab_trechos.blockSignals(False)

    def _renomeou(self, it):
        if it.column() == 0 and 0 <= it.row() < len(self.trechos):
            self.trechos[it.row()]["nome"] = it.text().strip() or self.trechos[it.row()]["nome"]

    def _carregar_trecho(self, r):
        if 0 <= r < len(self.trechos):
            t = self.trechos[r]
            self.definir_selecao(t["S"], t["E"])
            self.ver_trecho()
            self.mover_cabeca(float(t["S"]))

    def _remover_trecho(self):
        r = self.tab_trechos.currentRow()
        if 0 <= r < len(self.trechos):
            del self.trechos[r]
            self._mostrar_lista()

    # ------------------------------------------------ salvar
    def _nome_arquivo(self, nome, formato="mkv"):
        base = os.path.splitext(os.path.basename(self.filme.caminho))[0]
        limpo = "".join(ch for ch in nome if ch not in '<>:"/\\|?*').strip() or _t("trecho")
        return "%s - %s%s%s" % (base, limpo, _t(" celular") if formato == "celular" else "", core.EXTENSAO[formato])

    def acao_salvar(self, *_):
        if self.filme is None or self.sel is None or self._ocupado():
            return
        s, e = self.sel
        formato = self._formato()
        ext = core.EXTENSAO[formato]
        pasta = self.cfg.value("pasta_saida", "") or os.path.dirname(self.filme.caminho)
        sugestao = os.path.join(pasta, self._nome_arquivo(self._nome_trecho(s, e), formato))
        filtro = "Matroska (*.mkv)" if ext == ".mkv" else "MP4 (*.mp4)"
        c, _ = QFileDialog.getSaveFileName(self, _t("Salvar trecho — %s") % core.FORMATOS[formato], sugestao, filtro)
        if not c:
            return
        if not c.lower().endswith(ext):
            c += ext
        self.cfg.setValue("pasta_saida", os.path.dirname(c))
        self._fila_salvar = [{"S": s, "E": e, "modo": self._modo(), "incluir": self._incluir(),
                              "saida": os.path.normpath(c), "confirmado": True, "formato": formato,
                              "opcoes": self._opcoes_formato()}]
        self._salvar_proximo()

    def acao_salvar_todos(self, *_):
        if self.filme is None or not self.trechos or self._ocupado():
            if not self.trechos:
                self.aviso(_t("A lista está vazia: marque um trecho e use \"Adicionar à lista\"."))
            return
        pasta = QFileDialog.getExistingDirectory(self, _t("Pasta para os trechos"),
                                                 self.cfg.value("pasta_saida", "") or
                                                 os.path.dirname(self.filme.caminho))
        if not pasta:
            return
        self.cfg.setValue("pasta_saida", pasta)
        self._fila_salvar = [dict(t, saida=os.path.join(pasta, self._nome_arquivo(t["nome"], t.get("formato", "mkv"))))
                             for t in self.trechos]
        self._salvar_proximo()

    def _salvar_proximo(self):
        if not self._fila_salvar:
            return
        job = self._fila_salvar.pop(0)
        if os.path.exists(job["saida"]) and not job.get("confirmado"):
            r = QMessageBox.question(self, NOME_APP, _t("Já existe um arquivo com este nome:\n%s\n\nSubstituir?")
                                     % job["saida"])
            if r != QMessageBox.StandardButton.Yes:
                self._salvar_proximo()
                return
        self.player.parar(silencioso=True)
        self.leitor.pausar()                          # o disco fica so para o corte
        ferr, filme = self.ferr, self.filme
        conferir = self.cfg.value("conferir_imagem", "1") != "0"
        self.log("")
        self.log(_t("=== Salvando %s") % job["saida"])

        opcoes = dict(job.get("opcoes") or {}, crf=int(self.cfg.value("crf", 18)),
                      preset=self.cfg.value("preset", "medium"), hwaccel=self.cfg.value("hwaccel", "1") != "0")

        formato = job.get("formato", "mkv")
        exato = job["modo"] == "exato" and formato == "mkv" and anuncios is not None and filme.video is not None
        modo = "anterior" if job["modo"] == "exato" else job["modo"]

        def fazer(msg, prog, cancelar):
            if exato:
                # quadro exato: so as pontas recodificadas (na qualidade maxima), o resto copiado sem perda
                return anuncios.cortar_exato(ferr, filme, job["S"], job["E"], job["saida"], job["incluir"], msg,
                                             prog, cancelar, conferir)
            return core.cortar(ferr, filme, job["S"], job["E"], job["saida"], modo, job["incluir"], msg, prog,
                               cancelar, conferir, formato, opcoes)
        self.tarefa = Tarefa(fazer)
        self.tarefa.msg.connect(self.log)
        self.tarefa.prog.connect(self.barra.setValue)
        self.tarefa.ok.connect(self._salvou)
        self.tarefa.erro.connect(self._falhou)
        self.tarefa.finished.connect(self._tarefa_acabou)
        self.barra.setValue(0)
        self.barra.setVisible(True)
        self.b_cancelar.setVisible(True)
        self.lb_status.setText(_t("Salvando %s…") % core.FORMATOS[job.get("formato", "mkv")])
        self._atualizar_estado()
        self.tarefa.start()

    def _salvou(self, r):
        for l in r.linhas:
            self.log(l)
        self.log(_t("Pronto em %.1f s: %s") % (r.segundos, r.saida))
        if not self._fila_salvar:
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Icon.Information)
            box.setWindowTitle(NOME_APP)
            box.setText(_t("Trecho salvo e conferido (%s).") % core.FORMATOS.get(r.formato, r.formato))
            v0, vfim = r.inicio_fim()
            resumo = next((l for l in r.linhas if l.startswith(_t("Conferido"))), r.linhas[0] if r.linhas else "")
            box.setInformativeText(_t("%s\n\n%s\n\nO vídeo vai de %s a %s do filme (%s).")
                                   % (r.saida, resumo, fmt(v0), fmt(vfim), core.fmt_duracao(vfim - v0)))
            b_pasta = box.addButton(_t("Abrir a pasta"), QMessageBox.ButtonRole.ActionRole)
            box.addButton(QMessageBox.StandardButton.Ok)
            box.exec()
            if box.clickedButton() is b_pasta:
                QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(r.saida)))

    def _falhou(self, texto):
        self._fila_salvar = []
        if texto == "__cancelado__":
            self.log(_t("Cancelado."))
            return
        if texto.startswith("__conferencia__"):
            t = texto[len("__conferencia__"):]
            self.log(_t("FALHOU NA CONFERÊNCIA: ") + t)
            self.erro(_t("O trecho não passou na conferência."), t)
            return
        if texto.startswith("__corte__"):
            t = texto[len("__corte__"):]
            self.log(_t("Erro: ") + t)
            self.erro(_t("Não deu para salvar o trecho."), t)
            return
        self.log(texto)
        self.erro(_t("Ocorreu um erro inesperado."), _t("Copie os detalhes e relate em %s/issues") % URL_PROJETO, texto)

    def _tarefa_acabou(self):
        self.tarefa = None
        self.barra.setVisible(False)
        self.b_cancelar.setVisible(False)
        self.lb_status.setText("")
        self._atualizar_estado()
        if self._fila_salvar:
            QTimer.singleShot(50, self._salvar_proximo)
        else:
            self.leitor.continuar()

    def acao_cancelar(self, *_):
        if self.tarefa is not None:
            self._fila_salvar = []
            self.tarefa.cancelar.set()

    # ------------------------------------------------ propagandas (1.2)
    def _painel_propagandas(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        topo = QHBoxLayout()
        self.b_procurar = ui_curto(QPushButton(""), _t("Procurar"), _t("Procurar as propagandas"))
        self.b_procurar.setToolTip(ui_dica((_t("Procurar as propagandas")) + "\n" + (_t("Lê o arquivo inteiro uma vez (imagem pequena, som e quadros) e acha os "
                                   "intervalos comerciais: comerciais de 15/30/60 s, o mesmo som passando de novo, "
                                   "cortes com silêncio. Com \"Só o show\", acha também o que não é o show "
                                   "(noticiário, vinheta, patrocínio). Depois acerta cada fronteira no quadro (e no "
                                   "campo) exato."))))
        self.b_procurar.clicked.connect(self.acao_procurar_propagandas)
        topo.addWidget(self.b_procurar)
        self.cb_so_show = QCheckBox(_t("Só o show"))
        self.cb_so_show.setToolTip(ui_dica(_t("Tira também o que não é o show, além das propagandas: o noticiário no fim da "
                                   "transmissão, a vinheta do canal, os cartões de patrocínio (\"提供\"), o \"THE "
                                   "END\" e um plantão de notícias no meio. Esses trechos aparecem na lista com o "
                                   "tipo; desmarque o que quiser manter.")))
        self.cb_so_show.setChecked(self.cfg.value("so_o_show", "1") != "0")
        self.cb_so_show.toggled.connect(self._so_show_mudou)
        topo.addWidget(self.cb_so_show)
        self.lb_propagandas = ui_curto(QLabel(""), "", _t("Abra a gravação do show e clique em Procurar."))
        self.lb_propagandas.setWordWrap(True)
        topo.addWidget(self.lb_propagandas, 1)
        lay.addLayout(topo)
        self.tab_cm = QTableWidget(0, 7)
        self.tab_cm.setHorizontalHeaderLabels([_t("Tirar"), _t("Começo"), _t("Fim"), _t("Duração"), _t("Tipo"), _t("Certeza"), _t("Motivo")])
        cab = self.tab_cm.horizontalHeader()
        for c in range(6):
            cab.setSectionResizeMode(c, QHeaderView.ResizeMode.ResizeToContents)
        cab.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        self.tab_cm.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tab_cm.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tab_cm.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tab_cm.itemChanged.connect(self._cm_marcou)
        self.tab_cm.cellClicked.connect(lambda r, c: self._cm_ver(r) if c else None)
        lay.addWidget(self.tab_cm, 1)
        # as 4 fronteiras do intervalo escolhido, relidas quadro a quadro (clique para levar a linha azul ate ela)
        bordas = QHBoxLayout()
        self.lb_bordas = []
        for k in range(4):
            col = QVBoxLayout()
            im = QLabel()
            im.setFixedSize(160, 120)
            im.setAlignment(Qt.AlignmentFlag.AlignCenter)
            im.setStyleSheet("background:#111; border:2px solid %s;" % ("#3a8a3a" if k in (0, 3) else "#b03030"))
            im.setCursor(Qt.CursorShape.PointingHandCursor)
            im.mousePressEvent = (lambda ev, k=k: self._borda_clicada(k))
            tx = QLabel("")
            tx.setAlignment(Qt.AlignmentFlag.AlignCenter)
            tx.setStyleSheet("color:#aaa; font-size:11px;")
            col.addWidget(im)
            col.addWidget(tx)
            bordas.addLayout(col)
            self.lb_bordas.append((im, tx))
            if k == 1:
                bordas.addSpacing(18)
        bordas.addStretch(1)
        lay.addLayout(bordas)
        self._bordas_atual = []
        linha = QHBoxLayout()
        for texto, fn, det in (
                (_t("◀ Começo"), lambda: self._cm_borda(0), _t("Linha azul no 1º quadro da propaganda (veja o quadro antes "
                                                        "com ← para conferir que ainda é o show)")),
                (_t("Fim ▶"), lambda: self._cm_borda(1), _t("Linha azul no 1º quadro do show depois da propaganda")),
                (_t("Seleção"), self._cm_aplicar, _t("O intervalo escolhido passa a ser exatamente o trecho marcado "
                                                     "na onda (amarelo). Ajuste com as teclas I e O.")),
                (_t("Novo"), self._cm_novo, _t("Cria um intervalo com o trecho marcado na onda (amarelo)")),
                (_t("Remover"), self._cm_remover, _t("Apaga o intervalo escolhido da lista"))):
            b = QPushButton(texto)
            b.setToolTip(det)
            b.setAccessibleDescription(det)
            b.clicked.connect(fn)
            linha.addWidget(b)
        lay.addLayout(linha)
        caixa = ui_curto(QGroupBox(""), _t("Gravar"), _t("Gravar o show sem as propagandas"))
        gl = QVBoxLayout(caixa)
        self.rb_cm_exato = QRadioButton(_t("Quadro exato"))
        self.rb_cm_exato.setToolTip(ui_dica(_t("Tudo entre um quadro-chave e outro é copiado byte a byte. Só os quadros do "
                                    "começo de cada trecho até o próximo quadro-chave (no máximo ~0,5 s) e até 2 do "
                                    "fim são recodificados em MPEG-2 na qualidade máxima (~50 dB: não se vê "
                                    "diferença). Corta no quadro exato, e no campo exato quando a troca foi no "
                                    "meio do quadro.")))
        self.rb_cm_copia = QRadioButton(_t("Só cópia"))
        self.rb_cm_copia.setToolTip(ui_dica(_t("Nada é recodificado: cada trecho começa no quadro-chave de antes e termina "
                                    "no seguinte, então pode sobrar até meio segundo de propaganda nas emendas.")))
        self.rb_cm_exato.setChecked(self.cfg.value("modo_cm", "exato") != "copia")
        self.rb_cm_copia.setChecked(self.cfg.value("modo_cm", "exato") == "copia")
        gl.addWidget(self.rb_cm_exato)
        gl.addWidget(self.rb_cm_copia)
        bl = QHBoxLayout()
        self.b_cm_lista = ui_curto(QPushButton(""), _t("→ Lista"), _t("Mandar os trechos do show para a Lista"))
        self.b_cm_lista.setToolTip(ui_dica((_t("Mandar os trechos do show para a Lista")) + "\n" + (_t("Cada pedaço do show entre as propagandas vira um trecho na aba Lista "
                                   "(serve para vídeos que não são MPEG-2, ou para salvar em partes)"))))
        self.b_cm_lista.clicked.connect(self._cm_para_lista)
        bl.addWidget(self.b_cm_lista)
        self.b_cm_salvar = ui_curto(QPushButton(""), _t("Salvar show…"), _t("Salvar o show sem as propagandas..."))
        self.b_cm_salvar.setStyleSheet("font-weight:bold;")
        self.b_cm_salvar.clicked.connect(self.acao_salvar_sem_propagandas)
        bl.addWidget(self.b_cm_salvar)
        gl.addLayout(bl)
        lay.addWidget(caixa)
        topo.addWidget(ui_info(_t("Vermelho na onda = sai do arquivo. Clique numa linha para ver o intervalo; desmarque o que "
                       "não for propaganda. \"Provável\" e \"dúvida\": confira antes (dúvida começa desmarcada). "
                       "Com \"Só o show\", saem também o noticiário, a vinheta do canal e os cartões de patrocínio "
                       "(coluna \"Tipo\"); os créditos sobre a plateia ficam.")))
        return w

    def _mostrar_propagandas_botoes(self):
        if not hasattr(self, "b_procurar"):
            return
        tem, livre = self.filme is not None, not self._ocupado()
        self.b_procurar.setEnabled(tem and livre and anuncios is not None and self.filme.video is not None)
        self.b_cm_salvar.setEnabled(tem and livre and self.analise is not None)
        self.b_cm_lista.setEnabled(tem and self.analise is not None)

    def _blocos_cm(self):
        return self.analise.blocos if self.analise is not None else []

    def _mostrar_propagandas(self):
        if not hasattr(self, "tab_cm"):
            return
        blocos = self._blocos_cm()
        nomes = {"certo": _t("certo"), "provavel": _t("provável"), "duvida": _t("dúvida"), "manual": "manual"}
        self.tab_cm.blockSignals(True)
        self.tab_cm.setRowCount(len(blocos))
        for r, b in enumerate(blocos):
            it = QTableWidgetItem("")
            it.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            it.setCheckState(Qt.CheckState.Checked if b.ativo else Qt.CheckState.Unchecked)
            self.tab_cm.setItem(r, 0, it)
            extra_ini = " ½" if b.meio_ini else ""
            extra_fim = " ½" if b.meio_fim else ""
            certeza = nomes.get(b.certeza, b.certeza) + (" ⚠" if getattr(b, "alerta", "") else "")
            motivo = b.motivo + (_t(" — ATENÇÃO: ") + b.alerta if getattr(b, "alerta", "") else "")
            for c, v in enumerate((fmt(b.ini) + extra_ini, fmt(b.fim) + extra_fim, core.fmt_duracao(b.duracao()),
                                   self._o_que_e(b), certeza, motivo), start=1):
                x = QTableWidgetItem(v)
                if c == 6:
                    x.setToolTip(v)
                if c in (1, 2) and (b.meio_ini if c == 1 else b.meio_fim):
                    x.setToolTip(ui_dica(_t("A troca foi no meio do quadro (entre os dois campos): o campo do show fica, o da "
                                 "propaganda sai.")))
                self.tab_cm.setItem(r, c, x)
        self.tab_cm.blockSignals(False)
        self.onda.set_zonas([(b.ini, b.fim, b.ativo) for b in blocos])
        self._mostrar_propagandas_botoes()
        if self.analise is not None:
            ativos = [b for b in blocos if b.ativo]
            fica = self.analise.duracao - sum(b.duracao() for b in ativos)
            fora, resta = core.fmt_duracao(sum(b.duracao() for b in ativos)), core.fmt_duracao(max(0.0, fica))
            ui_curto(self.lb_propagandas, _t("−%d · fica %s") % (len(ativos), resta),
                     _t("%d intervalos marcados para sair (%s); o show fica com %s.") % (len(ativos), fora, resta))

    @staticmethod
    def _o_que_e(b):
        if getattr(b, "tipo", "propaganda") == "fora":
            return anuncios.TIPOS_FORA.get(getattr(b, "sub", ""), _t("fora do show"))
        return "propaganda"

    def _so_show_mudou(self, ligado):
        """Liga/desliga, de uma vez, os trechos fora do show (noticiario, vinheta, patrocinio) da lista."""
        self.cfg.setValue("so_o_show", "1" if ligado else "0")
        fora = [b for b in self._blocos_cm() if getattr(b, "tipo", "") == "fora"]
        for b in fora:
            b.ativo = bool(ligado)
        if fora:
            self.log(_t("Só o show %s: %d trecho(s) fora do show %s.") % (
                _t("ligado") if ligado else _t("desligado"), len(fora), _t("marcados para sair") if ligado else _t("ficam")))
            self._mostrar_propagandas()

    def acao_procurar_propagandas(self, *_):
        if self.filme is None or self._ocupado() or anuncios is None:
            return
        ferr, filme = self.ferr, self.filme
        self.player.parar(silencioso=True)
        self.leitor.pausar()
        self.log("")
        self.log(_t("=== Procurando as propagandas em %s") % filme.caminho)

        def fazer(msg, prog, cancelar):
            return anuncios.analisar(ferr, filme, msg, lambda x: prog(int(100 * x)), cancelar)
        self._rodar(fazer, self._achou_propagandas, _t("Procurando propagandas…"))

    def _rodar(self, fazer, ao_ok, status):
        self.tarefa = Tarefa(fazer)
        self.tarefa.msg.connect(self.log)
        self.tarefa.prog.connect(self.barra.setValue)
        self.tarefa.ok.connect(ao_ok)
        self.tarefa.erro.connect(self._falhou_propagandas)
        self.tarefa.finished.connect(self._tarefa_acabou)
        self.barra.setValue(0)
        self.barra.setVisible(True)
        self.b_cancelar.setVisible(True)
        self.lb_status.setText(status)
        self._atualizar_estado()
        self.tarefa.start()

    def _falhou_propagandas(self, texto):
        if texto == "__cancelado__":
            self.log(_t("Cancelado."))
            return
        for prefixo, titulo in (("__conferencia__", _t("O arquivo não passou na conferência.")),
                                ("__corte__", _t("Não deu para terminar."))):
            if texto.startswith(prefixo):
                t = texto[len(prefixo):]
                self.log(_t("Erro: ") + t)
                self.erro(titulo, t)
                return
        self.log(texto)
        self.erro(_t("Ocorreu um erro inesperado."), _t("Copie os detalhes e relate em %s/issues") % URL_PROJETO, texto)

    def _achou_propagandas(self, an):
        if self.filme is None or an.caminho != self.filme.caminho:
            return
        self.analise = an
        # a passada leu todos os quadros: a onda ja mostra cada quadro e cada quadro-chave, sem ler mais nada
        if len(an.quadros_t) and len(an.pacotes):
            tb = float(self.filme.video.tb)
            chaves = np.sort(an.pacotes[an.pacotes[:, 4] == 1, 1].astype(np.float64) * tb)
            ks = np.isin(np.round(an.quadros_t, 4), np.round(chaves, 4))
            B = self.indice.BLOCO
            k = (an.quadros_t // B).astype(np.int64)
            for b in np.unique(k):
                m = k == b
                self.blocos[int(b)] = (an.quadros_t[m], ks[m])
            self.onda.set_quadros(an.quadros_t, ks)
            if self.filme.chaves is None:
                self.onda.set_chaves(chaves)
        so_show = self.cb_so_show.isChecked()
        for b in an.blocos:
            if getattr(b, "tipo", "") == "fora":
                b.ativo = so_show
        n = len(an.blocos)
        n_fora = sum(1 for b in an.blocos if getattr(b, "tipo", "") == "fora")
        self.log(_t("Achados %d intervalos%s:") % (n, (_t(" (%d fora do show%s)") % (
            n_fora, "" if so_show else _t(": ficam, porque o Só o show está desligado"))) if n_fora else ""))
        for b in an.blocos:
            self.log("  %s → %s  (%s, %s, %s)  %s" % (fmt(b.ini), fmt(b.fim), core.fmt_duracao(b.duracao()),
                                                      self._o_que_e(b), b.certeza, b.motivo))
        ok, motivo = anuncios.pode_juntar(self.filme, an)
        if not ok:
            self.log("  " + motivo)
        self._mostrar_propagandas()
        self.abas.setCurrentIndex(self.abas.indexOf(self.tab_cm.parentWidget()))
        self.onda.ver_tudo()

    def _cm_linha(self):
        r = self.tab_cm.currentRow()
        blocos = self._blocos_cm()
        return (r, blocos[r]) if 0 <= r < len(blocos) else (None, None)

    def _cm_marcou(self, it):
        blocos = self._blocos_cm()
        if it.column() == 0 and 0 <= it.row() < len(blocos):
            blocos[it.row()].ativo = it.checkState() == Qt.CheckState.Checked
            self._mostrar_propagandas()

    def _cm_ver(self, r):
        blocos = self._blocos_cm()
        if 0 <= r < len(blocos):
            b = blocos[r]
            self.definir_selecao(b.ini, b.fim)
            self.onda.ver(b.ini, b.fim, 0.15)
            self.mover_cabeca(b.ini)
            self._pedir_bordas(b)

    def _pedir_bordas(self, b):
        """Rele os 4 quadros das fronteiras do intervalo (o quadro exato; num quadro meio a meio, o campo certo)."""
        if self.analise is None or self.filme is None:
            return
        lista = anuncios.bordas(self.analise, b)
        self._bordas_atual = lista
        for (im, tx), (t, campo, rot) in zip(self.lb_bordas, lista):
            im.clear()
            im.setText("...")
            tx.setText("%s\n%s" % (rot, fmt(t)))
        ferr, filme = self.ferr, self.filme

        def fazer(cancelar):
            return [core.quadro_png(ferr, filme, t, 320, cancelar, campo=campo) for t, campo, _ in lista]
        self._n_bordas = self.previa_bordas.pedir(fazer)

    def _bordas_prontas(self, n, pngs):
        if n != self._n_bordas:
            return
        for (im, tx), png in zip(self.lb_bordas, pngs):
            img = QImage.fromData(png, "PNG") if png else QImage()
            if img.isNull():
                im.setText("?")
            else:
                im.setPixmap(QPixmap.fromImage(img).scaled(156, 116, Qt.AspectRatioMode.KeepAspectRatio,
                                                           Qt.TransformationMode.SmoothTransformation))

    def _borda_clicada(self, k):
        if 0 <= k < len(self._bordas_atual):
            t = self._bordas_atual[k][0]
            self.onda.ver(t - 1.0, t + 1.0, 0.0)
            self.mover_cabeca(t)

    def _cm_borda(self, lado):
        r, b = self._cm_linha()
        if b is None:
            self.aviso(_t("Escolha um intervalo na lista."))
            return
        t = b.ini if lado == 0 else b.fim
        self.onda.ver(t - 1.0, t + 1.0, 0.0)
        self.mover_cabeca(t)

    def _cm_aplicar(self):
        r, b = self._cm_linha()
        if b is None or self.sel is None:
            self.aviso(_t("Escolha um intervalo na lista e marque o trecho certo na onda."))
            return
        s, e = float(self.sel[0]), float(self.sel[1])
        if abs(s - b.ini) > 1e-4:
            b.ini, b.meio_ini = s, False
        if abs(e - b.fim) > 1e-4:
            b.fim, b.meio_fim = e, False
        b.certeza, b.ativo = "manual", True
        self.log(_t("Intervalo ajustado: %s → %s") % (fmt(b.ini), fmt(b.fim)))
        self._cm_ordenar(b)
        self._pedir_bordas(b)

    def _cm_novo(self):
        if self.analise is None or self.sel is None:
            self.aviso(_t("Procure as propagandas primeiro e marque o trecho na onda."))
            return
        b = anuncios.Bloco(ini=float(self.sel[0]), fim=float(self.sel[1]), certeza="manual",
                           motivo=_t("marcado à mão"))
        self.analise.blocos.append(b)
        self._cm_ordenar(b)

    def _cm_ordenar(self, b):
        self.analise.blocos.sort(key=lambda x: x.ini)
        self._mostrar_propagandas()
        self.tab_cm.selectRow(self.analise.blocos.index(b))

    def _cm_remover(self):
        r, b = self._cm_linha()
        if b is not None:
            del self.analise.blocos[r]
            self._mostrar_propagandas()

    def _cm_para_lista(self):
        if self.analise is None:
            return
        base = len(self.trechos)
        for n, (a, b, _mi, _mf) in enumerate(anuncios.trechos_do_show(self.analise), 1):
            self.trechos.append({"nome": _t("show parte %d") % n, "S": core.frac(round(a, 6)),
                                 "E": core.frac(round(b, 6)), "modo": self._modo(), "incluir": self._incluir(),
                                 "formato": self._formato(), "opcoes": self._opcoes_formato()})
        self._mostrar_lista()
        self.aviso(_t("%d trechos do show foram para a Lista.") % (len(self.trechos) - base))

    def acao_salvar_sem_propagandas(self, *_):
        if self.filme is None or self.analise is None or self._ocupado():
            return
        ok, motivo = anuncios.pode_juntar(self.filme, self.analise)
        if not ok:
            self.erro(_t("Não dá para juntar o show neste arquivo."), motivo)
            return
        if not self.analise.ativos():
            self.aviso(_t("Nenhum intervalo marcado para sair."))
            return
        modo = "copia" if self.rb_cm_copia.isChecked() else "exato"
        self.cfg.setValue("modo_cm", modo)
        base = os.path.splitext(os.path.basename(self.filme.caminho))[0].rstrip(". ")
        pasta = self.cfg.value("pasta_saida", "") or os.path.dirname(self.filme.caminho)
        c, _ = QFileDialog.getSaveFileName(self, _t("Salvar o show sem as propagandas"),
                                           os.path.join(pasta, base + _t(" - sem propagandas.mkv")), "Matroska (*.mkv)")
        if not c:
            return
        if not c.lower().endswith(".mkv"):
            c += ".mkv"
        c = os.path.normpath(c)
        if os.path.abspath(c) == os.path.abspath(self.filme.caminho):
            self.erro(_t("Escolha outro nome."), _t("O arquivo novo não pode substituir o original."))
            return
        self.cfg.setValue("pasta_saida", os.path.dirname(c))
        ferr, filme, an = self.ferr, self.filme, self.analise
        self.player.parar(silencioso=True)
        self.leitor.pausar()
        self.log("")
        self.log(_t("=== Salvando sem as propagandas: %s") % c)

        def fazer(msg, prog, cancelar):
            t0 = time.monotonic()
            plano = anuncios.planejar_juncao(an, filme, anuncios.trechos_do_show(an), modo)
            for j, tj in enumerate(plano.trechos):
                msg(_t("  trecho %d: %s → %s (no arquivo novo em %s) · recodifica %d + %d quadros") % (
                    j + 1, fmt(tj.ini), fmt(tj.fim), fmt(tj.saida_ini), len(tj.cab), len(tj.cauda)))
            for a in plano.avisos:
                msg(a)
            linhas = anuncios.gravar(ferr, filme, an, plano, c, msg, prog, cancelar)
            return c, linhas, time.monotonic() - t0, plano.duracao()
        self._rodar(fazer, self._salvou_sem_propagandas, _t("Gravando o show…"))

    def _salvou_sem_propagandas(self, r):
        saida, linhas, segundos, dur = r
        for l in linhas:
            self.log(l)
        self.log(_t("Pronto em %.0f s: %s") % (segundos, saida))
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle(NOME_APP)
        box.setText(_t("Show salvo sem as propagandas e conferido (%s).") % core.fmt_duracao(dur))
        box.setInformativeText("%s\n\n%s" % (saida, "\n\n".join(linhas)))
        b_pasta = box.addButton(_t("Abrir a pasta"), QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Ok)
        box.exec()
        if box.clickedButton() is b_pasta:
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(saida)))

    # ------------------------------------------------ opcoes / sobre
    def acao_opcoes(self, *_):
        d = Opcoes(self.cfg, self)
        if d.exec():
            self.ferr = core.achar_ferramentas({"ffmpeg": self.cfg.value("ffmpeg", ""),
                                                "ffprobe": self.cfg.value("ffprobe", "")})
            self.leitor.ferr = self.ferr
            self.indice.ferr = self.ferr
            core.PREVIA_HW = self.cfg.value("hwaccel", "1") != "0"
            self._conferir_ffmpeg()
            if self.sel:
                self.definir_selecao(*self.sel)

    def acao_sobre(self, *_):
        QMessageBox.about(self, _t("Sobre o ") + NOME_APP,
                          _t("<h3>%s %s</h3>Salva trechos de filmes sem perder nenhuma qualidade: os pacotes de vídeo, "
                          "áudio e legenda são copiados byte a byte e conferidos depois de gravar.<br><br>"
                          "Feito para usar antes do <b>EternalDub</b> (juntar o áudio bom ao trecho).<br><br>"
                          "<b>1.2–1.4:</b> acha os intervalos comerciais de gravações de TV (MPEG-2 e H.264) e grava o show sem eles, "
                          "cortando no quadro (e no campo) exato.<br><br>"
                          "Por %s · Software livre (licença %s)<br><a href='%s'>%s</a><br><br>%s")
                          % (NOME_APP, VERSAO, AUTOR, LICENCA, URL_PROJETO, URL_PROJETO,
                             core.versao_ffmpeg(self.ferr)))

    # ------------------------------------------------ janela
    def dragEnterEvent(self, ev):
        if ev.mimeData().hasUrls():
            ev.acceptProposedAction()

    def dropEvent(self, ev):
        for u in ev.mimeData().urls():
            if u.isLocalFile():
                self.abrir(os.path.normpath(u.toLocalFile()))
                break

    def closeEvent(self, ev):
        if self._ocupado():
            r = QMessageBox.question(self, NOME_APP, _t("Um trecho está sendo salvo. Cancelar e sair?"))
            if r != QMessageBox.StandardButton.Yes:
                ev.ignore()
                return
            self.tarefa.cancelar.set()
            self.tarefa.wait(8000)
        self.player.parar(silencioso=True)
        self.imagem_tocando.parar()
        self.leitor.encerrar()
        self.indice.encerrar()
        self.previa_quadro.encerrar()
        self.previa_plano.encerrar()
        self.previa_bordas.encerrar()
        self.previa_lista.encerrar()
        self.cfg.setValue("geometria", self.saveGeometry())
        ev.accept()


# ============================================================ inicio
def tema_escuro(app):
    app.setStyle("Fusion")
    p = QPalette()
    R = QPalette.ColorRole
    p.setColor(R.Window, QColor(37, 37, 38))
    p.setColor(R.WindowText, QColor(225, 225, 225))
    p.setColor(R.Base, QColor(28, 28, 28))
    p.setColor(R.AlternateBase, QColor(36, 36, 38))
    p.setColor(R.ToolTipBase, QColor(50, 50, 50))
    p.setColor(R.ToolTipText, QColor(230, 230, 230))
    p.setColor(R.Text, QColor(225, 225, 225))
    p.setColor(R.Button, QColor(52, 52, 54))
    p.setColor(R.ButtonText, QColor(230, 230, 230))
    p.setColor(R.Highlight, QColor(0, 102, 180))
    p.setColor(R.HighlightedText, QColor(255, 255, 255))
    p.setColor(R.PlaceholderText, QColor(130, 130, 130))
    p.setColor(R.Link, QColor(110, 170, 255))
    for papel in (R.WindowText, R.Text, R.ButtonText):
        p.setColor(QPalette.ColorGroup.Disabled, papel, QColor(120, 120, 120))
    app.setPalette(p)


def pasta_de_recursos():
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


def autoteste(destino=None):
    """
    Confere se o programa abre e se as pecas principais funcionam, sem usar a tela. Serve para testar o .exe:
    `EternalCut.exe --autoteste resultado.txt`. Devolve 0 se tudo estiver bem.
    """
    linhas, ok = [], [True]

    def passo(nome, fn):
        try:
            linhas.append("OK      %s %s" % (nome, fn() or ""))
        except Exception:
            ok[0] = False
            linhas.append("FALHOU  %s\n%s" % (nome, traceback.format_exc()))

    def plano():
        TB = Fraction(1, 1000)
        v = core.Fluxo(idx=0, tipo="video", codec="h264", tb=TB, fps=Fraction(25))
        f = core.Filme(caminho="x.mkv", duracao=10.0, fluxos=[v])
        ordem = [(0, True)] + [(n, False) for n in (3, 1, 2, 6, 4, 5, 9, 7, 8, 11, 10)] + \
                [(12, True)] + [(n, False) for n in (15, 13, 14, 18, 16, 17, 21, 19, 20, 23, 22)]
        pk = [core.Pacote(0, n * 40, None, 40, k, 100, i) for i, (n, k) in enumerate(ordem)]
        p = core.planejar(f, {0: pk}, 0.6, 0.7, "anterior", [0], (None, None))
        assert p.v0 == Fraction(480, 1000) and sorted(x.pts for x in p.ref.manter) == list(range(480, 760, 40)), \
            (p.v0, [x.pts for x in p.ref.manter])
        assert core.ler_tempo("1:02:03,456") == Fraction(3723456, 1000)

    def janela():
        j = Janela()
        j.show()
        QApplication.processEvents()
        j.close()
        QApplication.processEvents()

    def ferramentas():
        f = core.achar_ferramentas()
        if not core.ffmpeg_ok(f):
            return _t("(FFmpeg não encontrado: normal neste teste)")
        return "%s %s · libx264 %s · zscale %s" % (
            core.versao_ffmpeg(f), ",".join(core.checar_recursos(f)) or _t("recursos ok"),
            "ok" if core.tem_encoder(f, "libx264") else _t("AUSENTE (sem MP4 para celular)"),
            "ok" if core.tem_filtro(f, "zscale") else _t("AUSENTE (sem HDR→SDR)"))

    def mp4():
        assert core.tamanho_saida(720, 480, Fraction(8, 9), (1920, 1080)) == (640, 480)
        assert core.tamanho_saida(3840, 1608, None, (1920, 1080)) == (1920, 804)
        v = core.Fluxo(idx=0, tipo="video", codec="hevc", cor_transferencia="smpte2084", largura=3840, altura=2160)
        assert "tonemap" in core.filtro_tela(v, 1920, 1080)
        assert core.ler_tempo("0:00:01") == 1

    def propagandas():
        P = np.array([[i, p, 1, 10, 1 if p in (0, 9) else 0] for i, p in enumerate((0, 3, 1, 2, 6, 4, 5, 9, 7, 8))],
                     np.int64)
        assert list(anuncios._tipos(P)) == [True, True, False, False, True, False, False, True, False, False]
        assert anuncios._na_grade(30.03)[0] == 30.0
        an = anuncios.Analise(caminho="x", duracao=100.0, fps=29.97, quadros_t=np.arange(0, 100, 0.5))
        an.blocos = [anuncios.Bloco(ini=10.0, fim=20.0)]
        assert [(a, b) for a, b, _, _ in anuncios.trechos_do_show(an)][0] == (0.0, 10.0)
        return anuncios.VERSAO_ANUNCIOS

    def propagandas_ffmpeg():
        f = core.achar_ferramentas()
        if not core.ffmpeg_ok(f):
            return _t("(FFmpeg não encontrado: normal neste teste)")
        return anuncios.autoteste(f)

    def propagandas_h264():
        f = core.achar_ferramentas()
        if not core.ffmpeg_ok(f) or not core.tem_encoder(f, "libx264"):
            return _t("(FFmpeg com libx264 não encontrado: normal neste teste)")
        return anuncios.autoteste(f, codec="h264")

    def exato(codec):
        def fazer():
            f = core.achar_ferramentas()
            if not core.ffmpeg_ok(f) or (codec == "h264" and not core.tem_encoder(f, "libx264")):
                return _t("(FFmpeg não encontrado: normal neste teste)")
            return anuncios.autoteste_exato(f, codec=codec)
        return fazer

    passo("versao", lambda: VERSAO)
    passo("quadro-exato-dvd", exato("mpeg2video"))
    passo("quadro-exato-h264", exato("h264"))
    passo("propagandas", propagandas)
    passo("propagandas-ffmpeg", propagandas_ffmpeg)
    passo("propagandas-h264", propagandas_h264)
    passo("plano", plano)
    passo("audio-qt", lambda: "QtMultimedia " + ("ok" if TEM_AUDIO else "AUSENTE"))
    passo("janela", janela)
    passo("mp4", mp4)
    passo("ffmpeg", ferramentas)
    texto = "\n".join(linhas) + "\n" + ("AUTOTESTE OK" if ok[0] else "AUTOTESTE FALHOU") + "\n"
    if destino:
        try:
            Path(destino).write_text(texto, encoding="utf-8")
        except OSError:
            pass
    try:
        if sys.stdout:
            print(texto)
    except Exception:
        pass
    return 0 if ok[0] else 1


def principal():
    app = QApplication(sys.argv)
    app.setApplicationName(NOME_APP)
    app.setApplicationVersion(VERSAO)
    icone = pasta_de_recursos() / "icone.png"
    if icone.is_file():
        app.setWindowIcon(QIcon(str(icone)))
    tema_escuro(app)
    if ERRO_ARQUIVOS:
        QMessageBox.critical(None, NOME_APP, _t("Os arquivos do EternalCut não combinam:\n\n%s\n\nExtraia o EternalCut "
                                             "numa pasta nova e vazia.") % ERRO_ARQUIVOS)
        sys.exit(2)
    if "--autoteste" in sys.argv:
        resto = sys.argv[sys.argv.index("--autoteste") + 1:]
        sys.exit(autoteste(resto[0] if resto and not resto[0].startswith("-") else None))

    def gancho(tipo, valor, tb):
        texto = "".join(traceback.format_exception(tipo, valor, tb))
        try:
            core.PASTA_DADOS.mkdir(parents=True, exist_ok=True)
            (core.PASTA_DADOS / "erro.log").write_text(texto, encoding="utf-8")
        except OSError:
            pass
        try:
            if sys.stderr:
                print(texto, file=sys.stderr)
        except Exception:
            pass
        box = QMessageBox()
        box.setIcon(QMessageBox.Icon.Critical)
        box.setText(_t("Ocorreu um erro inesperado."))
        box.setInformativeText(_t("Copie o texto dos detalhes e relate o problema em:\n%s/issues") % URL_PROJETO)
        box.setDetailedText(texto)
        box.exec()
    sys.excepthook = gancho
    j = Janela()
    tela_cheia_eternaltools(j)
    for a in sys.argv[1:]:
        if os.path.isfile(a):
            j.abrir(os.path.normpath(a))
            break
    sys.exit(app.exec())



def tela_cheia_eternaltools(janela, atalho=True):
    r"""Abre a janela em tela cheia, como todos os apps EternalTools: sem a barra de título e por cima da barra de
    tarefas do Windows. F11 alterna entre tela cheia e janela maximizada; Alt+F4 fecha.
    Para voltar a abrir em janela: %USERPROFILE%\.eternaltools\tela.json com {"tela_cheia": false}."""
    import json as _json
    from pathlib import Path as _Path
    from PySide6.QtCore import Qt as _Qt
    from PySide6.QtGui import QKeySequence as _Seq, QShortcut as _Atalho
    try:
        cfg = _json.loads((_Path.home() / ".eternaltools" / "tela.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    if atalho:
        def alternar():
            if janela.isFullScreen():
                janela.showMaximized()
            else:
                janela.showFullScreen()
        a = _Atalho(_Seq("F11"), janela)
        a.setContext(_Qt.ShortcutContext.ApplicationShortcut)
        a.activated.connect(alternar)
        janela._atalho_tela_cheia = a
    if isinstance(cfg, dict) and cfg.get("tela_cheia") is False:
        janela.show()
    else:
        janela.showFullScreen()


if __name__ == "__main__":
    principal()
