# SPDX-License-Identifier: MIT
# -*- coding: utf-8 -*-
"""
Testes do PLANO do corte com listas de pacotes inventadas (nao precisam de FFmpeg: rodam ate no Windows do GitHub).
Cada caso descreve um GOP como a ordem em que os quadros sao gravados no arquivo (decodificacao) e confere quais
pacotes entram.
"""
import unittest
from fractions import Fraction

import EternalCut_core as c

TB = Fraction(1, 1000)
Q = 40                                       # 25 fps: um quadro a cada 40 ms


def fluxo_video(codec="h264"):
    return c.Fluxo(idx=0, tipo="video", codec=codec, tb=TB, fps=Fraction(25), largura=640, altura=360, dar=16 / 9)


def fluxo_audio(codec="ac3", idx=1):
    return c.Fluxo(idx=idx, tipo="audio", codec=codec, tb=TB, canais=2, taxa=48000, pos=idx - 1)


def fluxo_legenda(codec="subrip", idx=2):
    return c.Fluxo(idx=idx, tipo="subtitle", codec=codec, tb=TB)


def gop_fechado(n_gops, tam=12):
    """IBBP com GOP fechado: ordem no arquivo I0 P3 B1 B2 P6 B4 B5 ... (o ultimo P do GOP fecha o GOP)."""
    pk = []
    for g in range(n_gops):
        base = g * tam
        pk.append((base, True))
        k = 0
        while k + 3 < tam:
            pk.append((base + k + 3, False))
            pk.append((base + k + 1, False))
            pk.append((base + k + 2, False))
            k += 3
        for r in range(base + k + 1, base + tam):     # sobra do GOP (P)
            pk.append((r, False))
    return [c.Pacote(fluxo=0, pts=n * Q, dts=None, dur=Q, chave=k, tamanho=1000 + n, pos=i, hash="h%d" % n)
            for i, (n, k) in enumerate(pk)]


def gop_aberto(n_gops, tam=12):
    """GOP aberto: depois de cada I vem dois quadros B que aparecem ANTES dele (dependem do GOP anterior)."""
    pk = [(0, True), (3, False), (1, False), (2, False)]
    k = 3
    while k + 3 < tam:
        pk += [(k + 3, False), (k + 1, False), (k + 2, False)]
        k += 3
    for g in range(1, n_gops):
        base = g * tam
        pk += [(base, True), (base - 2, False), (base - 1, False)]
        k = 0
        while k + 3 < tam:
            pk += [(base + k + 3, False), (base + k + 1, False), (base + k + 2, False)]
            k += 3
    return [c.Pacote(fluxo=0, pts=n * Q, dts=None, dur=Q, chave=k, tamanho=1000 + n, pos=i, hash="h%d" % n)
            for i, (n, k) in enumerate(pk)]


def audio(dur_s, passo=32, idx=1, chave=lambda n: True):
    return [c.Pacote(fluxo=idx, pts=n * passo - 5, dts=None, dur=passo, chave=chave(n), tamanho=768, pos=10000 + n,
                     hash="a%d" % n) for n in range(int(dur_s * 1000 / passo))]


def filme(*fluxos, dur=60.0):
    return c.Filme(caminho="teste.mkv", formato="matroska,webm", duracao=dur, fluxos=list(fluxos))


def pts_quadros(pf):
    return sorted(p.pts // Q for p in pf.manter)


class TestVideo(unittest.TestCase):
    def setUp(self):
        self.v = fluxo_video()
        self.f = filme(self.v)

    def plano(self, pk, S, E, modo="anterior"):
        return c.planejar(self.f, {0: pk}, S, E, modo, [0], (None, None))

    def test_gop_fechado_comeca_no_quadro_chave_anterior(self):
        p = self.plano(gop_fechado(10), 30 * Q / 1000, 50 * Q / 1000)       # quadros 30 a 49
        self.assertEqual(p.v0, Fraction(24 * Q, 1000))                       # I do GOP 24..35
        self.assertEqual(p.quadros_antes, 6)
        q = pts_quadros(p.ref)
        self.assertEqual(q, list(range(24, q[-1] + 1)))                       # imagem continua, sem pular quadro
        self.assertGreaterEqual(q[-1], 49)
        self.assertEqual(p.ref.gop_descartados, 0)

    def test_fim_fecha_a_sequencia(self):
        # fim no quadro 50: o B que aparece em 49 e decodificado depois do P 51 -> entra o P 51 e o B 50 junto
        p = self.plano(gop_fechado(10), 24 * Q / 1000, 50 * Q / 1000)
        q = pts_quadros(p.ref)
        self.assertEqual(q, list(range(24, 52)))
        self.assertEqual(p.quadros_depois, 2)
        self.assertEqual(p.vfim, Fraction(52 * Q, 1000))
        # na ordem do arquivo os pacotes mantidos sao um trecho continuo
        todos = gop_fechado(10)
        pos = [x.pos for x in p.ref.manter]
        self.assertEqual(pos, list(range(pos[0], pos[-1] + 1)))
        self.assertTrue(all(a.pos == b.pos for a, b in zip(p.ref.manter, todos[pos[0]:pos[-1] + 1])))

    def test_gop_aberto_tira_os_quadros_b_iniciais(self):
        pk = gop_aberto(10)
        p = self.plano(pk, 30 * Q / 1000, 40 * Q / 1000)
        self.assertEqual(p.v0, Fraction(24 * Q, 1000))
        self.assertEqual(p.ref.gop_descartados, 2)                            # os B 22 e 23
        q = pts_quadros(p.ref)
        self.assertEqual(q[0], 24)
        self.assertEqual(q, list(range(24, q[-1] + 1)))
        self.assertNotIn(22, q)
        self.assertNotIn(23, q)

    def test_modo_seguinte(self):
        p = self.plano(gop_fechado(10), 30 * Q / 1000, 50 * Q / 1000, "seguinte")
        self.assertEqual(p.v0, Fraction(36 * Q, 1000))
        self.assertEqual(p.ref.quadros_cortados, 6)
        self.assertEqual(p.quadros_antes, 0)

    def test_inicio_exato_num_quadro_chave(self):
        p = self.plano(gop_fechado(10), 36 * Q / 1000, 40 * Q / 1000)
        self.assertEqual(p.v0, Fraction(36 * Q, 1000))
        self.assertEqual(p.quadros_antes, 0)

    def test_inicio_no_meio_de_um_quadro(self):
        # 1,21 s esta dentro do quadro 30 (1,20 a 1,24): ele aparece na tela, entao entra
        p = self.plano(gop_fechado(10), 1.21, 1.6)
        self.assertIn(30, pts_quadros(p.ref))

    def test_video_intra_e_exato(self):
        v = fluxo_video("ffv1")
        f = filme(v)
        pk = [c.Pacote(fluxo=0, pts=n * Q, dts=None, dur=Q, chave=True, tamanho=9, pos=n, hash="x") for n in range(300)]
        p = c.planejar(f, {0: pk}, 33 * Q / 1000, 77 * Q / 1000, "anterior", [0], (None, None))
        self.assertEqual(pts_quadros(p.ref), list(range(33, 77)))
        self.assertEqual(p.quadros_antes, 0)
        self.assertEqual(p.quadros_depois, 0)

    def test_janela_curta_pede_mais(self):
        pk = gop_fechado(10)[30:]               # comeca no meio do GOP: o quadro-chave anterior nao foi lido
        with self.assertRaises(c.JanelaCurta) as e:
            c.planejar(self.f, {0: pk}, 30 * Q / 1000, 50 * Q / 1000, "anterior", [0], (1.0, 10.0))
        self.assertTrue(e.exception.antes)

    def test_fim_depois_do_inicio(self):
        with self.assertRaises(c.ErroCorte):
            self.plano(gop_fechado(4), 1.0, 1.0)


class TestAudioLegenda(unittest.TestCase):
    def setUp(self):
        self.v, self.a, self.s = fluxo_video(), fluxo_audio(), fluxo_legenda()

    def test_audio_cobre_a_imagem_e_tem_um_pacote_antes(self):
        f = filme(self.v, self.a)
        pk = {0: gop_fechado(20), 1: audio(10)}
        p = c.planejar(f, pk, 1.0, 2.0, "anterior", [0, 1], (None, None))
        pa = p.fluxos[1]
        v0, vf = p.v0 * 1000, p.vfim * 1000
        ts = [x.pts for x in pa.manter]
        self.assertEqual(ts, sorted(ts))
        self.assertTrue(ts[1] < v0 < ts[1] + 32 or ts[1] == v0 - 0)         # o 2o pacote ja toca no 1o quadro
        self.assertLess(ts[0], v0 - 0)                                         # o 1o e o "aquecimento"
        self.assertLess(ts[-1], vf)
        self.assertGreaterEqual(ts[-1] + 32, vf)
        self.assertEqual(p.origem, Fraction(ts[0], 1000))                      # o zero e o primeiro pacote

    def test_aac_comeca_num_horario_exato(self):
        """Pacotes de 1024 amostras (21,333 ms): o MKV arredonda; o 1o pacote do trecho tem de ter horario exato."""
        a = c.Fluxo(idx=1, tipo="audio", codec="aac", tb=TB, canais=2, taxa=48000)
        f = filme(self.v, a)
        verdade = [Fraction(-1024 + 1024 * k, 48000) for k in range(500)]          # com o atraso inicial do AAC
        pk = [c.Pacote(fluxo=1, pts=int(c._arred_ms(t) * 1000), dts=None, dur=21, chave=True, tamanho=300, pos=k,
                       hash="a%d" % k) for k, t in enumerate(verdade)]
        for S in (1.0, 1.013, 2.7, 5.55):
            p = c.planejar(f, {0: gop_fechado(20), 1: pk}, S, S + 1.5, "anterior", [0, 1], (None, None))
            pa = p.fluxos[1]
            k = pa.manter[0].pos
            self.assertEqual(Fraction(pa.manter[0].pts, 1000), verdade[k], (S, k))      # horario gravado == verdadeiro
            self.assertEqual(pa.erro_horario, 0)
            self.assertLessEqual(p.v0 - pa.ini, Fraction(1, 10))                       # pouco som antes da imagem
        erros, incerteza, d = c.erros_de_arredondamento(pk, 48000, TB)
        self.assertEqual(d, Fraction(1024, 48000))
        self.assertEqual(sorted({e * 3000 for e in erros}), [-1, 0, 1])                 # 0 e +-1/3 ms

    def test_pacote_sem_horario_no_meio_nao_corta(self):
        f = filme(self.v, self.a)
        au = audio(10)
        au[45].pts = None                       # um pacote sem horario dentro do trecho (1,0 a 2,0 s)
        with self.assertRaises(c.ErroCorte):
            c.planejar(f, {0: gop_fechado(20), 1: au}, 1.0, 2.0, "anterior", [0, 1], (None, None))

    def test_pcm_sem_pacote_extra(self):
        a = fluxo_audio("pcm_s16le")
        f = filme(self.v, a)
        pk = {0: gop_fechado(20), 1: audio(10)}
        p = c.planejar(f, pk, 1.0, 2.0, "anterior", [0, 1], (None, None))
        ts = [x.pts for x in p.fluxos[1].manter]
        self.assertGreater(ts[0] + 32, p.v0 * 1000)                            # o primeiro ja toca no 1o quadro

    def test_truehd_recua_ate_pacote_independente(self):
        a = fluxo_audio("truehd")
        f = filme(self.v, a)
        pk = {0: gop_fechado(20), 1: audio(10, chave=lambda n: n % 8 == 0)}
        p = c.planejar(f, pk, 1.0, 2.0, "anterior", [0, 1], (None, None))
        self.assertTrue(p.fluxos[1].manter[0].chave)

    def test_legendas_em_andamento(self):
        f = filme(self.v, self.s)
        leg = [c.Pacote(fluxo=2, pts=400, dts=400, dur=1500, chave=True, tamanho=10, pos=1, hash="s1"),   # na tela
               c.Pacote(fluxo=2, pts=400, dts=400, dur=200, chave=True, tamanho=10, pos=2, hash="s2"),    # ja saiu
               c.Pacote(fluxo=2, pts=1500, dts=1500, dur=300, chave=True, tamanho=10, pos=3, hash="s3"),  # dentro
               c.Pacote(fluxo=2, pts=9000, dts=9000, dur=300, chave=True, tamanho=10, pos=4, hash="s4")]  # fora
        p = c.planejar(f, {0: gop_fechado(20), 2: leg}, 1.0, 2.0, "anterior", [0, 2], (None, None))
        ps = p.fluxos[1]
        self.assertEqual([x.hash for x in ps.manter], ["s1", "s3"])
        self.assertEqual(ps.retimar, p.v0)
        self.assertEqual(ps.novo_pts(ps.manter[0]), p.v0)
        expr = c._expr_drop(ps.faixas, ps.andamento, ps.fluxo.tb)
        self.assertIn("duration", expr)


class TestExpressoes(unittest.TestCase):
    def test_drop(self):
        e = c._expr_drop([(Fraction(17975, 1000), Fraction(250835, 10000))])
        self.assertEqual(e, "not(between(pts*tb\\,17.975\\,25.0835))")
        self.assertEqual(c._expr_drop([]), "1")

    def test_setts(self):
        e = c._expr_setts(Fraction(18018, 1000), TB)
        self.assertIn("18.018/TB", e)
        self.assertNotIn(",", e.replace("\\,", ""))      # toda virgula escapada (o FFmpeg separa filtros com ',')


class TestTempo(unittest.TestCase):
    def test_ler(self):
        F = Fraction
        self.assertEqual(c.ler_tempo("1:02:03.456"), F(3723456, 1000))
        self.assertEqual(c.ler_tempo("1:02:03,456"), F(3723456, 1000))
        self.assertEqual(c.ler_tempo("62:03.5"), F(37235, 10))
        self.assertEqual(c.ler_tempo("3723.456"), F(3723456, 1000))
        self.assertEqual(c.ler_tempo("1h2m3.456s"), F(3723456, 1000))
        self.assertEqual(c.ler_tempo("1h02"), F(3720))
        self.assertEqual(c.ler_tempo("850ms"), F(85, 100))
        self.assertEqual(c.ler_tempo("45s"), F(45))
        self.assertEqual(c.ler_tempo(" 0:00:10 "), F(10))
        self.assertEqual(c.ler_tempo("00:00:01:12", fps=F(24)), F(1) + F(12, 24))
        for ruim in ("", "abc", "1:2:3:4:5", "12,3,4"):
            with self.assertRaises(ValueError):
                c.ler_tempo(ruim)

    def test_formatar(self):
        self.assertEqual(c.fmt_tempo(3723.456), "1:02:03.456")
        self.assertEqual(c.fmt_tempo(Fraction(1, 1000)), "0:00:00.001")
        self.assertEqual(c.fmt_tempo(-0.021), "-0:00:00.021")
        self.assertEqual(c.fmt_duracao(0.125), "125 ms")
        self.assertEqual(c.fmt_duracao(176.544), "2 min 56,544 s")


if __name__ == "__main__":
    unittest.main()
