import csv
import sys


def main():
    # Verifica os argumentos da linha de comando
    if len(sys.argv) != 3:
        print("Usage: python dna.py database.csv sequence.txt")
        sys.exit(1)

    # Lê o banco de dados CSV
    database_file = sys.argv[1]
    sequence_file = sys.argv[2]

    # Abre o banco de dados
    with open(database_file, 'r') as db_file:
        reader = csv.DictReader(db_file)
        database = list(reader)

    # Obtém os STRs do cabeçalho (excluindo 'name')
    strs = reader.fieldnames[1:]

    # Lê a sequência de DNA
    with open(sequence_file, 'r') as seq_file:
        sequence = seq_file.read()

    # Calcula as contagens máximas para cada STR na sequência
    str_counts = {}
    for str_pattern in strs:
        str_counts[str_pattern] = longest_match(sequence, str_pattern)

    # Procura por correspondência no banco de dados
    match = find_match(database, str_counts, strs)

    # Imprime o resultado
    print(match)


def find_match(database, str_counts, strs):
    """Encontra uma correspondência no banco de dados"""
    for person in database:
        match = True
        for str_pattern in strs:
            # Converte a contagem do banco de dados para inteiro
            db_count = int(person[str_pattern])
            seq_count = str_counts[str_pattern]

            if db_count != seq_count:
                match = False
                break

        if match:
            return person['name']

    return "No match"


def longest_match(sequence, subsequence):
    """Retorna o comprimento da execução mais longa de subsequence na sequence"""
    # Inicializa variáveis
    longest_run = 0
    subsequence_length = len(subsequence)
    sequence_length = len(sequence)

    # Verifica cada caractere na sequência para a subsequence mais longa
    for i in range(sequence_length):
        # Inicializa contagem de sequências consecutivas
        count = 0

        # Verifica por subsequences a partir da posição i
        while True:
            # Ajusta o índice de início e fim para a subsequence atual
            start = i + count * subsequence_length
            end = start + subsequence_length

            # Se a subsequence estiver dentro da sequência, verifica correspondência
            if end <= sequence_length:
                if sequence[start:end] == subsequence:
                    count += 1
                else:
                    break
            else:
                break

        # Atualiza a execução mais longa
        longest_run = max(longest_run, count)

    return longest_run


if __name__ == "__main__":
    main()
