"""Reconhecimento na gramática original e derivação mais à esquerda na FNC."""

from gramatica import Gramatica, Producao


def aceita_original(g: Gramatica, palavra: str) -> bool:
    # fins[A, i] contém os j tais que A gera a parte palavra[i:j].
    n = len(palavra)
    fins: dict[tuple[str, int], set[int]] = {
        (v, i): set() for v in g.regras for i in range(n + 1)
    }
    mudou = True
    while mudou:
        mudou = False
        for v, alternativas in g.regras.items():
            for i in range(n, -1, -1):
                for lado in alternativas:
                    posicoes = {i}
                    for s in lado:
                        if s in g.regras:
                            posicoes = {j for p in posicoes for j in fins[s, p]}
                        else:
                            posicoes = {p + len(s) for p in posicoes if palavra.startswith(s, p)}
                        if not posicoes:
                            break
                    # A produção vazia mantém a posição inicial i.
                    if not posicoes.issubset(fins[v, i]):
                        fins[v, i].update(posicoes)
                        mudou = True
    return n in fins[g.inicial, 0]


Passo = tuple[str, str, Producao]  # Forma atual, variável substituída e seu lado direito.


def derivacao_fnc(g: Gramatica, palavra: str) -> list[Passo] | None:
    if not palavra:
        return [(g.inicial, g.inicial, ())] if () in g.regras[g.inicial] else None

    # Índice inverso: para cada lado direito, quais variáveis o produzem?
    origens: dict[Producao, list[str]] = {}
    for v, alternativas in g.regras.items():
        for lado in alternativas:
            origens.setdefault(lado, []).append(v)

    n = len(palavra)
    tabela: dict[tuple[int, int], dict[str, tuple[Producao, int]]] = {}
    for tamanho in range(1, n + 1):
        for i in range(n - tamanho + 1):
            j = i + tamanho
            trecho = (palavra[i:j],)
            celula = {v: (trecho, j) for v in origens.get(trecho, [])}
            for corte in range(i + 1, j):
                for esquerda in tabela[i, corte]:
                    for direita in tabela[corte, j]:
                        par = (esquerda, direita)
                        for v in origens.get(par, []):
                            celula.setdefault(v, (par, corte))
            tabela[i, j] = celula

    if g.inicial not in tabela[0, n]:
        return None
    # Os cortes do CYK permitem reconstruir uma derivação, mesmo se houver várias.
    passos = []
    pendentes = [(g.inicial, 0, n)]
    prefixo = ""
    while pendentes:
        forma = prefixo + "".join(v for v, _, _ in reversed(pendentes))
        v, i, j = pendentes.pop()
        lado, corte = tabela[i, j][v]
        passos.append((forma, v, lado))
        if len(lado) == 1:
            prefixo += lado[0]
        else:
            pendentes.append((lado[1], corte, j))
            pendentes.append((lado[0], i, corte))
    return passos
