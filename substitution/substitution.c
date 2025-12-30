#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>

bool validate_key(string key);

int main(int argc, string argv[])
{
    // Verificar número de argumentos
    if (argc != 2)
    {
        printf("Usage: ./substitution key\n");
        return 1;
    }

    // Validar a chave
    if (!validate_key(argv[1]))
    {
        return 1;
    }

    string key = argv[1];

    // Solicitar texto plano
    string plaintext = get_string("plaintext: ");

    // Preparar para criptografar
    printf("ciphertext: ");

    for (int i = 0, n = strlen(plaintext); i < n; i++)
    {
        char c = plaintext[i];

        if (isalpha(c))
        {
            // Preservar maiúsculas/minúsculas
            if (isupper(c))
            {
                // 'A' tem ASCII 65, subtrai 65 para obter índice 0-25
                int index = c - 'A';
                printf("%c", toupper(key[index]));
            }
            else // islower(c)
            {
                int index = c - 'a';
                printf("%c", tolower(key[index]));
            }
        }
        else
        {
            // Caracteres não-alfabéticos permanecem iguais
            printf("%c", c);
        }
    }

    printf("\n");
    return 0;
}

bool validate_key(string key)
{
    int length = strlen(key);

    // Verificar comprimento
    if (length != 26)
    {
        printf("Key must contain 26 characters.\n");
        return false;
    }

    // Verificar cada caractere e contar ocorrências
    int counts[26] = {0};

    for (int i = 0; i < length; i++)
    {
        char c = key[i];

        // Verificar se é alfabético
        if (!isalpha(c))
        {
            printf("Key must only contain alphabetic characters.\n");
            return false;
        }

        // Converter para maiúscula para contar
        char upper_c = toupper(c);

        // Verificar duplicatas
        int index = upper_c - 'A';
        if (counts[index] > 0)
        {
            printf("Key must not contain repeated characters.\n");
            return false;
        }
        counts[index]++;
    }

    return true;
}
