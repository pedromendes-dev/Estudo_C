# Estudo em C – CS50

Coleção de pequenos programas em C usados para estudo. Cada pasta contém um exercício independente. Todos os comentários no código estão em português do Brasil.

## Pré-requisitos
- Compilador C (clang ou gcc)
- Biblioteca CS50 instalada para os programas que usam `get_string` e tipos do curso (`readability`, `scrabble`, `substitution`)
- `math.h` já vem na libc; use `-lm` quando necessário

## Projetos
- `inheritance/`: simula uma árvore genealógica e gera tipos sanguíneos aleatórios.
- `less/`: filtro de imagem com funções de cinza, sépia, espelhamento e desfoque.
- `readability/`: calcula o índice Coleman–Liau para um texto.
- `recover/`: recupera arquivos JPEG de um dump forense.
- `scrabble/`: calcula a pontuação de duas palavras no estilo Scrabble.
- `speller/`: corretor ortográfico com tabela hash.
- `substitution/`: cifra de substituição monoalfabética.
- `volume/`: ajusta o volume de um arquivo WAV.

## Como compilar
Execute os comandos a partir da raiz do repositório. Ajuste o caminho do arquivo conforme o programa.

```bash
# Exemplo: inheritance (não depende de CS50)
clang -std=c11 -Wall -Wextra -Werror -o inheritance/inheritance inheritance/inheritance.c

# Readability (usa CS50 e math)
clang -std=c11 -Wall -Wextra -Werror -o readability/readability readability/readability.c -lcs50 -lm

# Scrabble
clang -std=c11 -Wall -Wextra -Werror -o scrabble/scrabble scrabble/scrabble.c -lcs50

# Substitution
clang -std=c11 -Wall -Wextra -Werror -o substitution/substitution substitution/substitution.c -lcs50

# Recover
clang -std=c11 -Wall -Wextra -Werror -o recover/recover recover/recover.c

# Volume
clang -std=c11 -Wall -Wextra -Werror -o volume/volume volume/volume.c

# Speller (pode exigir dictionary.h e outros arquivos do problema)
clang -std=c11 -Wall -Wextra -Werror -o speller/speller speller/dictionary.c -lcs50
```

## Execução
Após compilar, execute o binário correspondente (por exemplo, `./readability/readability`). Para programas que lêem arquivos, garanta que eles estejam na mesma pasta do executável ou forneça o caminho completo.
