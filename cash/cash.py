from cs50 import get_float


def main():
    # Pede ao usuário o valor do troco em dólares
    while True:
        dollars = get_float("Change owed: ")
        if dollars >= 0:
            break

    # Converte dólares para centavos para evitar problemas com ponto flutuante
    cents = round(dollars * 100)

    # Calcula o número de moedas
    coins = 0

    # Moedas disponíveis (em centavos)
    denominations = [25, 10, 5, 1]

    # Usa o algoritmo ganancioso para calcular o número mínimo de moedas
    for denom in denominations:
        coins += cents // denom
        cents %= denom

    # Imprime o resultado
    print(coins)


if __name__ == "__main__":
    main()
