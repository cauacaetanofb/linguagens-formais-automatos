"""Leitura, escrita e transformações de gramáticas livres de contexto."""

from dataclasses import dataclass, replace
from itertools import count
from pathlib import Path
from string import ascii_uppercase


Producao = tuple[str, ...]


@dataclass
class Gramatica:
    inicial: str
    terminais: tuple[str, ...]  # Cabeçalho do TXT, inclusive o marcador eps se declarado.
    regras: dict[str, set[Producao]]  # As chaves seguem a ordem das variáveis no arquivo.
    com_rotulos: bool = True

    def texto(self) -> str:
        variaveis = " ".join(self.regras)
        terminais = " ".join(self.terminais)
        if self.com_rotulos:
            linhas = ["Variáveis: " + variaveis, ("Terminais: " + terminais).rstrip(),
                      "Simbolo inicial: " + self.inicial, "Transições:"]
        else:
            linhas = [variaveis, terminais, self.inicial]
        for origem, alternativas in self.regras.items():
            for lado in sorted(alternativas):
                linhas.append(origem + " " + ("".join(lado) or "eps"))
        return "\n".join(linhas) + "\n"


def separar_simbolos(texto: str, simbolos: tuple[str, ...]) -> Producao:
    """Recupera os símbolos de um lado direito escrito sem separadores."""
    if texto == "eps":
        return ()
    # Conta até duas leituras possíveis. Uma única leitura permite reconstruir a regra.
    n = len(texto)
    leituras = [0] * (n + 1)
    leituras[n] = 1
    escolha = [""] * n
    for i in range(n - 1, -1, -1):
        for simbolo in simbolos:
            if texto.startswith(simbolo, i) and leituras[i + len(simbolo)]:
                escolha[i] = simbolo
                leituras[i] = min(2, leituras[i] + leituras[i + len(simbolo)])
    if leituras[0] == 0:
        raise ValueError(f"lado direito com símbolo desconhecido: {texto!r}")
    if leituras[0] > 1:
        raise ValueError(f"lado direito ambíguo com os símbolos declarados: {texto!r}")
    resultado = []
    i = 0
    while i < n:
        resultado.append(escolha[i])
        i += len(escolha[i])
    return tuple(resultado)


def ler_gramatica(caminho: Path) -> Gramatica:
    linhas = [linha.strip() for linha in caminho.read_text(encoding="utf-8-sig").splitlines()
              if linha.strip()]
    if not linhas:
        raise ValueError("arquivo de gramática vazio")

    def campo(indice: int, nome: str) -> str:
        chave, separador, valor = linhas[indice].partition(":")
        if not separador or chave.strip() != nome:
            raise ValueError(f"cabeçalho esperado: {nome}:")
        return valor.strip()

    com_rotulos = linhas[0].partition(":")[0].strip() == "Variáveis" and ":" in linhas[0]
    if com_rotulos:
        if len(linhas) < 4:
            raise ValueError("a gramática com rótulos precisa dos quatro cabeçalhos do enunciado")
        variaveis = campo(0, "Variáveis").split()
        terminais = tuple(campo(1, "Terminais").split())
        inicial = campo(2, "Simbolo inicial")
        if campo(3, "Transições"):
            raise ValueError("as produções começam na linha seguinte a Transições:")
        producoes = linhas[4:]
    else:
        variaveis = linhas[0].split()
        # Se a próxima linha já é o inicial, a linha do alfabeto estava vazia.
        if len(linhas) > 1 and linhas[1] in variaveis:
            linhas.insert(1, "")
        if len(linhas) < 3:
            raise ValueError("informe as variáveis, os terminais e o símbolo inicial")
        terminais = tuple(linhas[1].split())
        inicial = linhas[2]
        producoes = linhas[3:]
    if inicial not in variaveis:
        raise ValueError("o símbolo inicial deve estar entre as variáveis")
    simbolos = (*variaveis, *(t for t in terminais if t != "eps"))
    if "eps" in variaveis or len(set(simbolos)) != len(simbolos):
        raise ValueError("variáveis e terminais devem ter nomes distintos; eps é reservado")
    regras: dict[str, set[Producao]] = {v: set() for v in variaveis}
    for linha in producoes:
        campos = linha.split()
        if len(campos) != 2 or campos[0] not in regras:
            raise ValueError(f"produção inválida: {linha!r}")
        origem, texto = campos
        regras[origem].add(separar_simbolos(texto, simbolos))
    return Gramatica(inicial, terminais, regras, com_rotulos)


def remover_unitarias(g: Gramatica) -> Gramatica:
    regras: dict[str, set[Producao]] = {v: set() for v in g.regras}
    for origem in g.regras:
        visitadas = {origem}
        pendentes = [origem]
        while pendentes:
            atual = pendentes.pop()
            for lado in g.regras[atual]:
                if len(lado) == 1 and lado[0] in g.regras:
                    destino = lado[0]
                    if destino not in visitadas:
                        visitadas.add(destino)
                        pendentes.append(destino)
                else:
                    regras[origem].add(lado)
    return replace(g, regras=regras)


def remover_inuteis(g: Gramatica) -> Gramatica:
    produtivas: set[str] = set()
    while True:
        novas = {v for v, alternativas in g.regras.items()
                 if any(all(s not in g.regras or s in produtivas for s in lado)
                        for lado in alternativas)}
        if novas == produtivas:
            break
        produtivas = novas

    # Acessibilidade é calculada depois de descartar os caminhos improdutivos.
    alcancaveis = {g.inicial}
    pendentes = [g.inicial]
    regras = {v: {lado for lado in alternativas
                  if all(s not in g.regras or s in produtivas for s in lado)}
              for v, alternativas in g.regras.items()}
    while pendentes:
        for lado in regras[pendentes.pop()]:
            for s in lado:
                if s in regras and s not in alcancaveis:
                    alcancaveis.add(s)
                    pendentes.append(s)
    return replace(g, regras={v: a for v, a in regras.items() if v in alcancaveis})


def nomes_auxiliares(g: Gramatica):
    ocupados = set(g.regras).union(g.terminais)
    for letra in ascii_uppercase:
        if all(letra not in simbolo for simbolo in ocupados):
            yield letra
    # Delimitar o índice com um caractere inédito mantém nomes como _12_ indivisíveis.
    caracteres = set("".join(ocupados))
    marca = "_"
    if marca in caracteres:
        marca = next(chr(i) for i in count(161) if chr(i).isalpha() and chr(i) not in caracteres)
    for i in count(1):
        yield f"{marca}{i}{marca}"


def inicial_no_lado_direito(g: Gramatica) -> bool:
    return any(g.inicial in lado for alternativas in g.regras.values() for lado in alternativas)


def proteger_concatenacoes(g: Gramatica) -> Gramatica:
    # Ex.: retirar A de "eAps" pode criar "eps" com o sentido literal de três terminais.
    # Se a escrita mudar a leitura, usamos auxiliares antes de eliminar as unitárias.
    simbolos = (*g.regras, *(t for t in g.terminais if t != "eps"))
    nomes = nomes_auxiliares(g)
    auxiliares: dict[str, str] = {}
    regras: dict[str, set[Producao]] = {v: set() for v in g.regras}
    for v, alternativas in g.regras.items():
        for lado in sorted(alternativas):
            if len(lado) > 1:
                try:
                    leitura = separar_simbolos("".join(lado), simbolos)
                except ValueError:
                    leitura = None
                if leitura != lado:
                    for s in lado:
                        if s not in auxiliares:
                            nome = next(nomes)
                            auxiliares[s] = nome
                            regras[nome] = {(s,)}
                    lado = tuple(auxiliares[s] for s in lado)
            regras[v].add(lado)
    return replace(g, regras=regras)


def remover_vazias(g: Gramatica) -> Gramatica:
    anulaveis: set[str] = set()
    while True:
        novas = {v for v, alternativas in g.regras.items()
                 if any(all(s in anulaveis for s in lado) for lado in alternativas)}
        if novas == anulaveis:
            break
        anulaveis = novas

    regras: dict[str, set[Producao]] = {v: set() for v in g.regras}
    for origem, alternativas in g.regras.items():
        for lado in alternativas:
            variantes: set[Producao] = {()}
            for s in lado:
                com_simbolo = {inicio + (s,) for inicio in variantes}
                variantes = variantes | com_simbolo if s in anulaveis else com_simbolo
            regras[origem].update(variantes - {()})

    inicial = g.inicial
    if inicial in anulaveis:
        if inicial_no_lado_direito(g):
            # O novo inicial pode produzir eps sem reintroduzir vazias nas outras regras.
            novo = next(nomes_auxiliares(g))
            regras = {novo: {(inicial,)}, **regras}
            inicial = novo
        regras[inicial].add(())
    return replace(g, inicial=inicial, regras=regras)


def limpar(g: Gramatica) -> Gramatica:
    sem_vazias = proteger_concatenacoes(remover_vazias(g))
    return remover_inuteis(remover_unitarias(sem_vazias))


def forma_de_chomsky(limpa: Gramatica) -> Gramatica:
    nomes = nomes_auxiliares(limpa)
    inicial = limpa.inicial
    originais = limpa.regras
    if inicial_no_lado_direito(limpa):
        inicial = next(nomes)
        originais = {inicial: originais[limpa.inicial], **originais}

    regras: dict[str, set[Producao]] = {v: set() for v in originais}
    para_terminal: dict[str, str] = {}
    para_par: dict[Producao, str] = {}
    for origem, alternativas in originais.items():
        for lado in sorted(alternativas):
            if len(lado) <= 1:
                regras[origem].add(lado)
                continue

            sequencia = []
            for s in lado:
                if s not in originais:
                    if s not in para_terminal:
                        auxiliar = next(nomes)
                        para_terminal[s] = auxiliar
                        regras[auxiliar] = {(s,)}
                    s = para_terminal[s]
                sequencia.append(s)

            # Agrupa os dois últimos símbolos até restar um par na regra original.
            while len(sequencia) > 2:
                par = tuple(sequencia[-2:])
                if par not in para_par:
                    auxiliar = next(nomes)
                    para_par[par] = auxiliar
                    regras[auxiliar] = {par}
                sequencia[-2:] = [para_par[par]]
            regras[origem].add(tuple(sequencia))
    return replace(limpa, inicial=inicial, regras=regras)
