"""Testes das três partes. Execute na pasta do trabalho com py -B testes.py."""

from itertools import product
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from gramatica import Gramatica, forma_de_chomsky, ler_gramatica, limpar
from reconhecimento import aceita_original, derivacao_fnc


PASTA = Path(__file__).resolve().parent
EXEMPLOS = PASTA / "exemplos"


class TestesDoTrabalho(unittest.TestCase):
    def conferir_fnc(self, g):
        for v, alternativas in g.regras.items():
            for lado in alternativas:
                self.assertNotIn(g.inicial, lado)
                if not lado:
                    self.assertEqual(v, g.inicial)
                elif len(lado) == 1:
                    self.assertIn(lado[0], g.terminais)
                    self.assertNotEqual(lado[0], "eps")
                else:
                    self.assertEqual(len(lado), 2)
                    self.assertTrue(all(s in g.regras for s in lado))

    def conferir_palavra(self, original, fnc, palavra, esperada):
        self.assertEqual(aceita_original(original, palavra), esperada)
        passos = derivacao_fnc(fnc, palavra)
        self.assertEqual(passos is not None, esperada)
        if passos is not None:
            # Repete cada substituição a partir do inicial usando apenas regras da FNC.
            forma = [fnc.inicial]
            for antes, origem, lado in passos:
                self.assertEqual("".join(forma), antes)
                i = next(i for i, s in enumerate(forma) if s in fnc.regras)
                self.assertEqual(forma[i], origem)
                self.assertIn(lado, fnc.regras[origem])
                forma[i:i + 1] = lado
            self.assertEqual("".join(forma), palavra)
            self.assertFalse(any(s in fnc.regras for s in forma))

    def test_entrada_fornecida_e_dez_palavras(self):
        original = ler_gramatica(PASTA / "entrada.txt")
        self.assertEqual(list(original.regras), ["X", "Y", "Z", "K", "W", "T"])
        self.assertEqual(original.terminais, ("a", "b", "c", "eps"))
        self.assertEqual(original.inicial, "X")
        self.assertEqual(sum(map(len, original.regras.values())), 13)
        limpa = limpar(original)
        fnc = forma_de_chomsky(limpa)
        self.assertEqual(list(limpa.regras), ["X", "Y", "K", "W"])
        self.conferir_fnc(fnc)

        aceitas = ["b", "ab", "aba", "aaba", "bbb"]
        rejeitadas = ["a", "aa", "bb", "c", "ac"]
        palavras = (PASTA / "palavras.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(palavras, aceitas + rejeitadas)
        for palavra in palavras:
            with self.subTest(palavra=palavra):
                esperada = palavra in aceitas
                self.assertEqual(aceita_original(limpa, palavra), esperada)
                self.conferir_palavra(original, fnc, palavra, esperada)

        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "saida.txt"
            for g in (limpa, fnc):
                texto = g.texto()
                self.assertEqual(texto.splitlines()[:3],
                                 [" ".join(g.regras), "a b c eps", g.inicial])
                arquivo.write_text(texto, encoding="utf-8")
                self.assertEqual(ler_gramatica(arquivo), g)

    def test_exemplo_do_pdf(self):
        original = ler_gramatica(EXEMPLOS / "gramatica_pdf.txt")
        limpa = limpar(original)
        fnc = forma_de_chomsky(limpa)
        esperado = ("Variáveis: S\nTerminais: a b c d e eps\nSimbolo inicial: S\n"
                    "Transições:\nS eps\nS a\n")
        self.assertEqual(limpa.texto(), esperado)
        self.assertEqual(fnc.texto(), esperado)
        self.conferir_fnc(fnc)
        for palavra in ["", "a", "aa", "b", "ba", "c", "d", "e"]:
            self.conferir_palavra(original, fnc, palavra, palavra in ("", "a"))

    def test_parenteses_ate_seis_simbolos(self):
        original = ler_gramatica(EXEMPLOS / "gramatica_parenteses.txt")
        limpa = limpar(original)
        fnc = forma_de_chomsky(limpa)
        self.conferir_fnc(fnc)
        for tamanho in range(7):
            for letras in product("()", repeat=tamanho):
                palavra = "".join(letras)
                saldo = 0
                for letra in letras:
                    saldo += 1 if letra == "(" else -1
                    if saldo < 0:
                        break
                with self.subTest(palavra=palavra):
                    self.assertEqual(aceita_original(limpa, palavra), saldo == 0)
                    self.conferir_palavra(original, fnc, palavra, saldo == 0)

    def test_ciclo_unitario_e_simbolos_inuteis(self):
        g = Gramatica("S", ("a", "b"), {
            "S": {("A",), ("B", "C")}, "A": {("S",), ("a",)},
            "B": {("B",)}, "C": {("b",)}, "D": {("a",)},
        })
        limpa = limpar(g)
        self.assertEqual(limpa.regras, {"S": {("a",)}})
        fnc = forma_de_chomsky(limpa)
        self.conferir_palavra(g, fnc, "a", True)
        self.conferir_palavra(g, fnc, "b", False)

    def test_anulaveis_repetidas(self):
        g = Gramatica("S", ("a", "b", "eps"), {
            "S": {("A", "A", "b", "A")}, "A": {(), ("a",)},
        })
        fnc = forma_de_chomsky(limpar(g))
        self.conferir_fnc(fnc)
        aceitas = {"b", "ab", "ba", "aab", "aba", "aaba"}
        for palavra in aceitas | {"", "a", "aa", "baa", "aaab"}:
            self.conferir_palavra(g, fnc, palavra, palavra in aceitas)

    def test_linguagem_vazia_e_linguagem_so_com_eps(self):
        for regras in ({"S": {("S", "S")}}, {"S": {("A",)}, "A": {()}}):
            g = Gramatica("S", ("eps",), regras)
            limpa = limpar(g)
            fnc = forma_de_chomsky(limpa)
            aceita_vazia = "A" in regras
            self.assertEqual(limpa.regras, {"S": {()} if aceita_vazia else set()})
            self.conferir_fnc(fnc)
            self.conferir_palavra(g, fnc, "", aceita_vazia)
            self.conferir_palavra(g, fnc, "a", False)

    def test_recursao_ambigua_sem_eps(self):
        g = Gramatica("S", ("a",), {"S": {("S", "S"), ("a",)}})
        fnc = forma_de_chomsky(limpar(g))
        self.conferir_fnc(fnc)
        self.conferir_palavra(g, fnc, "aaaa", True)
        self.conferir_palavra(g, fnc, "", False)

    def test_nomes_compostos_e_releitura_dos_arquivos(self):
        g = Gramatica("Expr", ("id", "+"), {"Expr": {("id",), ("Expr", "+", "id")}})
        limpa = limpar(g)
        fnc = forma_de_chomsky(limpa)
        self.conferir_fnc(fnc)
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "gramatica.txt"
            for etapa in (g, limpa, fnc):
                arquivo.write_text(etapa.texto(), encoding="utf-8-sig")
                self.assertEqual(ler_gramatica(arquivo), etapa)
        self.conferir_palavra(g, fnc, "id+id+id", True)
        self.conferir_palavra(g, fnc, "+id", False)

    def test_mais_de_26_variaveis(self):
        letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        regras = {v: {("a",)} for v in letras}
        regras["S"] = {tuple(letras.replace("S", ""))}
        g = Gramatica("S", ("a",), regras)
        fnc = forma_de_chomsky(limpar(g))
        self.conferir_fnc(fnc)
        self.assertGreater(len(fnc.regras), 26)
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "fnc.txt"
            arquivo.write_text(fnc.texto(), encoding="utf-8")
            self.assertEqual(ler_gramatica(arquivo), fnc)
        self.conferir_palavra(g, fnc, "a" * 25, True)

    def test_limpeza_preserva_a_leitura_de_producoes_concatenadas(self):
        # Sem A, "aAa" vira "aa", que também é um terminal declarado.
        # O trecho "eps" pode aparecer dentro de uma palavra sem representar o vazio.
        g = Gramatica("S", ("a", "aa", "e", "p", "s", "x", "eps"), {
            "S": {("a", "A", "a"), ("B", "x")}, "A": {()},
            "B": {("e", "A", "p", "s")},
        })
        limpa = limpar(g)
        fnc = forma_de_chomsky(limpa)
        self.conferir_fnc(fnc)
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "gramatica.txt"
            for etapa in (g, limpa, fnc):
                arquivo.write_text(etapa.texto(), encoding="utf-8")
                self.assertEqual(ler_gramatica(arquivo), etapa)
        for palavra in ("aa", "epsx", "x", ""):
            self.conferir_palavra(g, fnc, palavra, palavra in ("aa", "epsx"))

    def test_execucao_pelo_terminal(self):
        with TemporaryDirectory() as pasta:
            comando = [sys.executable, "-B", str(PASTA / "trabalho.py"),
                       str(EXEMPLOS / "gramatica_pdf.txt"), str(EXEMPLOS / "palavras_pdf.txt")]
            env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
            resultado = subprocess.run(comando, cwd=pasta, env=env, capture_output=True,
                                       encoding="utf-8", check=True)
            self.assertIn("S    regra: S eps\neps\n", resultado.stdout)
            self.assertIn("Palavra: aa\nGramática original: rejeitada\nFNC: rejeitada",
                          resultado.stdout)
            for nome in ("gramatica_limpa.txt", "gramatica_fnc.txt"):
                caminho = Path(pasta) / "saidas" / nome
                self.assertEqual(ler_gramatica(caminho).regras, {"S": {(), ("a",)}})


if __name__ == "__main__":
    unittest.main(verbosity=2)
