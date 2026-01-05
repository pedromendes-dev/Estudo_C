# Estudo CS50

Coleção completa de projetos e exercícios do curso CS50, incluindo programas em C, Python, aplicações web e SQL. Todos os comentários no código estão em português do Brasil.

## Pré-requisitos

### Para projetos em C:
- Compilador C (clang ou gcc)
- Biblioteca CS50 instalada para programas que usam `get_string`
- `math.h` (já vem na libc; use `-lm` quando necessário)

### Para projetos em Python/Flask:
- Python 3.8+
- pip (gerenciador de pacotes)
- Dependências listadas em `requirements.txt` de cada projeto

## Projetos em C

- **`hello/`**, **`me/`**, **`world/`**: programas básicos "Hello World"
- **`cash/`**: calculadora de troco com menor número de moedas
- **`credit/`**: validador de cartão de crédito (algoritmo de Luhn)
- **`inheritance/`**: simula árvore genealógica e gera tipos sanguíneos aleatórios
- **`less/`**: filtros de imagem (grayscale, sepia, reflect, blur)
- **`mario-less/`**: imprime pirâmide do Mario Bros
- **`Plurality/`**: simulação de eleição por pluralidade
- **`readability/`**: calcula índice de legibilidade Coleman-Liau
- **`recover/`**: recupera arquivos JPEG de um dump forense
- **`scrabble/`**: calcula pontuação de palavras no estilo Scrabble
- **`speller/`**: corretor ortográfico com tabela hash
- **`substitution/`**: cifra de substituição monoalfabética
- **`Tideman/`**: simulação de eleição pelo método Tideman (ranked pairs)
- **`volume/`**: ajusta volume de arquivo WAV

## Projetos em Python

- **`dna/`**: identifica pessoa a partir de sequência de DNA
- **`mario-less/`**: versão em Python da pirâmide do Mario

## Projetos Web & Flask

### **`Birthdays/`**
Aplicação web para registrar e visualizar aniversários
- Flask + SQLite
- CRUD completo de aniversários
- Interface com HTML/CSS

### **`Finance/`**
Simulador de compra/venda de ações em tempo real
- Integração com API IEX Cloud
- Sistema de autenticação de usuários
- Histórico de transações
- Portfólio pessoal

### **`Homepage/`**
Site pessoal estático em HTML/CSS
- Página sobre mim
- Hobbies
- Contato

### **`Trivia/`**
Quiz interativo com JavaScript
- Perguntas de múltipla escolha
- Sistema de pontuação
- Feedback visual

### **`project/`**
Sistema de gerenciamento de tarefas com IA
- Flask + SQLite
- Dashboard com analytics
- Módulo de IA para sugestões
- Sistema de autenticação
- CRUD de tarefas

## Projetos SQL

### **`Movies/`**
Queries SQL sobre banco de dados de filmes do IMDb
- 13 consultas progressivas
- Joins, agregações, subconsultas

### **`songs/`**
Análise de dados do Spotify
- Queries sobre características de músicas
- Top artistas e gêneros

### **`Fiftyville/`**
Mistério SQL - investigação de crime
- Análise forense de banco de dados
- Queries complexas para resolver o caso

## Algoritmos & Análise

### **`Sort/`**
Análise de algoritmos de ordenação
- Comparação de sort1, sort2, sort3
- Testes com diferentes tamanhos de entrada
- Análise de complexidade

## Como Compilar (Projetos em C)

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

# Speller
clang -std=c11 -Wall -Wextra -Werror -o speller/speller speller/dictionary.c -lcs50

# Plurality
clang -std=c11 -Wall -Wextra -Werror -o Plurality/plurality Plurality/plurality.c -lcs50

# Tideman
clang -std=c11 -Wall -Wextra -Werror -o Tideman/tideman Tideman/tideman.c -lcs50
```

## Como Executar (Projetos Flask)

```bash
# Finance
cd Finance
pip install -r requirements.txt
flask run

# Birthdays
cd Birthdays
pip install flask
flask run

# Project (Sistema de Tarefas)
cd project
pip install -r requirements.txt
python init_db.py  # Inicializa o banco de dados
flask run
```

## Estrutura de Banco de Dados

Cada projeto Flask possui seu próprio banco de dados SQLite:
- **`Birthdays/birthdays.db`**: tabela de aniversários
- **`Finance/finance.db`**: usuários, transações, portfólios
- **`project/instance/database.db`**: usuários, tarefas, analytics

> **Nota**: Os arquivos `.db` são ignorados pelo Git (veja `.gitignore`)

## Execução

### Programas em C:
Após compilar, execute o binário correspondente:
```bash
./readability/readability
```

### Scripts Python:
```bash
python dna/dna.py
```

### Aplicações Flask:
```bash
cd <projeto>
flask run
# Acesse http://localhost:5000
```

---

**Última atualização**: Janeiro 2026
