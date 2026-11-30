Linguagens Formais e Autômatos — Trabalho do 2º bimestre

Requisitos e terminal

Python 3.10 ou superior. O programa usa apenas a biblioteca padrão do Python.
No Windows, abra no Explorador de Arquivos a pasta que contém trabalho.py.
Clique com o botão direito em uma área vazia da pasta e escolha “Abrir no
Terminal”. Em outros ambientes, abra o terminal nessa mesma pasta e substitua
py por python ou python3, conforme o nome do interpretador instalado.

1. Confira a versão do Python.

Execute o comando:
py --version

2. Rode as três partes com a gramática fornecida e as dez palavras da atividade.

Aviso de sobrescrita: cada execução grava gramatica_limpa.txt e
gramatica_fnc.txt na pasta de destino. Se já existirem ali, serão substituídos.
Escolha outra pasta de destino para guardar resultados de execuções anteriores.

Execute o comando:
py -B trabalho.py entrada.txt palavras.txt

Os dois primeiros argumentos são a gramática e a lista de palavras, nessa
ordem. Esse comando grava as duas gramáticas na pasta saidas. A opção
--saida permite escolher outra pasta. A opção -B evita criar arquivos de cache.

Resultados esperados na ordem de palavras.txt
  Aceitas      b, ab, aba, aaba, bbb
  Rejeitadas   a, aa, bb, c, ac

3. Rode os testes automáticos.

Execute o comando:
py -B testes.py

O resultado esperado é OK. Os testes usam uma pasta temporária quando
precisam gravar arquivos. Também verificam se cada regra exibida transforma
a forma atual na próxima e se a última forma é a palavra solicitada.

Exemplos opcionais

Para reproduzir o exemplo do PDF, que aceita exatamente eps e a:

Execute o comando:
py -B trabalho.py exemplos/gramatica_pdf.txt exemplos/palavras_pdf.txt --saida saidas/pdf

Para testar parênteses balanceados, incluindo (()) e ()():

Execute o comando:
py -B trabalho.py exemplos/gramatica_parenteses.txt exemplos/palavras_parenteses.txt --saida saidas/parenteses

Entradas

Os arquivos são TXT em UTF-8. Em entrada.txt, as primeiras três linhas com
conteúdo declaram as variáveis (X Y Z K W T), os terminais (a b c eps) e o
símbolo inicial (X). Depois vem uma produção por linha. Em “X KW”, o espaço
separa X do lado direito KW. Os símbolos desse lado são escritos juntos e
devem admitir uma leitura única com os nomes declarados.

O leitor também aceita o modelo com os quatro rótulos do PDF, reproduzido
em exemplos/gramatica_pdf.txt. Para usar outros dados, troque os dois
caminhos no comando do passo 2.

Na lista de palavras, escreva uma palavra por linha. Use eps para a palavra
vazia. Linhas em branco são ignoradas. eps representa o vazio mesmo quando
consta no cabeçalho de terminais.

Saídas

gramatica_limpa.txt contém a gramática após a remoção de produções vazias,
unitárias e inúteis, nessa ordem. Quando a gramática original gera eps,
preserva-se uma produção vazia no inicial. Se necessário, o programa cria um
inicial que não aparece no lado direito das regras.

gramatica_fnc.txt contém a Forma Normal de Chomsky obtida da gramática limpa.
Cada produção gera duas variáveis ou um terminal, com a exceção de eps acima.
As duas saídas seguem o formato da entrada. Com entrada.txt, começam pelas
três linhas sem rótulos. Com o modelo rotulado, mantêm os quatro rótulos.
Ambas mantêm o alfabeto declarado.
As variáveis originais mantêm sua ordem relativa. Um novo inicial vem primeiro.
As produções são agrupadas pela variável e ordenadas pelo lado direito.

O terminal exibe as duas gramáticas e o resultado de cada palavra na gramática
original e na FNC. Para cada palavra aceita, cada linha mostra a forma atual
e a produção da FNC aplicada à variável mais à esquerda. A última linha mostra
a palavra completa. Para uma palavra rejeitada, o programa exibe os resultados
do reconhecimento. O teste das palavras é feito no próprio Python.

Arquivos para entrega

Inclua entrada.txt, palavras.txt, trabalho.py, gramatica.py, reconhecimento.py,
testes.py, este README e a pasta exemplos inteira. O programa recria as saídas.
