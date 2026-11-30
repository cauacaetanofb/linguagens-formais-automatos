"""Executa as três partes do trabalho de Linguagens Formais e Autômatos."""

import argparse
from pathlib import Path

from gramatica import Gramatica, forma_de_chomsky, ler_gramatica, limpar
from reconhecimento import aceita_original, derivacao_fnc


def testar_palavra(original: Gramatica, fnc: Gramatica, palavra: str) -> None:
    aceita = aceita_original(original, palavra)
    passos = derivacao_fnc(fnc, palavra)
    print(f"Palavra: {palavra or 'eps'}")
    print("Gramática original:", "aceita" if aceita else "rejeitada")
    print("FNC:", "aceita" if passos is not None else "rejeitada")
    if aceita != (passos is not None):
        raise ValueError("os reconhecimentos divergiram para " + (palavra or "eps"))
    if passos is not None:
        for forma, origem, lado in passos:
            print(f"{forma}    regra: {origem} {''.join(lado) or 'eps'}")
        print(palavra or "eps")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gramatica", type=Path, help="TXT da gramática de entrada")
    parser.add_argument("palavras", type=Path, help="TXT com uma palavra por linha")
    parser.add_argument("--saida", type=Path, default=Path("saidas"),
                        help="pasta das gramáticas geradas (padrão: saidas)")
    args = parser.parse_args()
    try:
        arquivo_limpa = args.saida / "gramatica_limpa.txt"
        arquivo_fnc = args.saida / "gramatica_fnc.txt"
        entradas = {args.gramatica.resolve(), args.palavras.resolve()}
        if any(p.resolve() in entradas for p in (arquivo_limpa, arquivo_fnc)):
            raise ValueError("a pasta de saída sobrescreveria uma entrada; escolha outra com --saida")

        original = ler_gramatica(args.gramatica)
        palavras = args.palavras.read_text(encoding="utf-8-sig").splitlines()
        limpa = limpar(original)
        fnc = forma_de_chomsky(limpa)

        args.saida.mkdir(parents=True, exist_ok=True)
        for titulo, g, destino in [("Parte 1 - Gramática limpa", limpa, arquivo_limpa),
                                   ("Parte 2 - Forma Normal de Chomsky", fnc, arquivo_fnc)]:
            texto = g.texto()
            destino.write_text(texto, encoding="utf-8")
            print(titulo)
            print(texto)

        print("Parte 3 - Teste de palavras")
        for linha in palavras:
            palavra = linha.strip()
            if palavra:
                print()
                testar_palavra(original, fnc, "" if palavra == "eps" else palavra)
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
