def main():
    # Solicita o número do cartão
    while True:
        number = input("Number: ")
        if number.isdigit():
            break
        else:
            print("Please enter only digits.")

    # Valida o número usando o algoritmo de Luhn e identifica o tipo
    result = validate_credit_card(number)
    print(result)


def validate_credit_card(number):
    """Valida um número de cartão de crédito e retorna seu tipo"""

    # Verifica comprimento básico
    length = len(number)
    if length < 13 or length > 16:
        return "INVALID"

    # Aplica o algoritmo de Luhn
    if not luhn_algorithm(number):
        return "INVALID"

    # Identifica o tipo de cartão
    first_two = int(number[:2])
    first_digit = int(number[0])

    # American Express: 15 dígitos, começa com 34 ou 37
    if length == 15 and first_two in [34, 37]:
        return "AMEX"

    # MasterCard: 16 dígitos, começa com 51, 52, 53, 54 ou 55
    elif length == 16 and 51 <= first_two <= 55:
        return "MASTERCARD"

    # Visa: 13 ou 16 dígitos, começa com 4
    elif length in [13, 16] and first_digit == 4:
        return "VISA"

    # Se não se encaixar em nenhum dos padrões
    return "INVALID"


def luhn_algorithm(number):
    """Implementa o algoritmo de Luhn para validar números de cartão"""

    total = 0
    reverse_digits = number[::-1]  # Inverte o número para processar da direita para esquerda

    for i, digit_char in enumerate(reverse_digits):
        digit = int(digit_char)

        # Para dígitos em posições pares (considerando índice 0 como primeiro da direita)
        if i % 2 == 1:
            doubled = digit * 2
            # Se o dobro for maior que 9, soma os dígitos
            if doubled > 9:
                total += (doubled // 10) + (doubled % 10)
            else:
                total += doubled
        else:
            total += digit

    # O número é válido se o total terminar em 0
    return total % 10 == 0


if __name__ == "__main__":
    main()
