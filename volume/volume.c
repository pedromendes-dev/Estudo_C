#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

// Número de bytes no cabeçalho WAV
const int HEADER_SIZE = 44;

int main(int argc, char *argv[])
{
    // Verificar número de argumentos
    if (argc != 4)
    {
        printf("Usage: ./volume input.wav output.wav factor\n");
        return 1;
    }

    // Abrir arquivos
    FILE *input = fopen(argv[1], "r");
    if (input == NULL)
    {
        printf("Could not open input file.\n");
        return 1;
    }

    FILE *output = fopen(argv[2], "w");
    if (output == NULL)
    {
        printf("Could not open output file.\n");
        fclose(input);
        return 1;
    }

    // Converter fator para float
    float factor = atof(argv[3]);

    // Copiar cabeçalho do arquivo de entrada para o de saída
    uint8_t header[HEADER_SIZE];
    fread(header, HEADER_SIZE, 1, input);
    fwrite(header, HEADER_SIZE, 1, output);

    // Ler amostras, aplicar fator e escrever no arquivo de saída
    int16_t buffer;
    while (fread(&buffer, sizeof(int16_t), 1, input))
    {
        // Aplicar fator de volume
        buffer *= factor;

        // Escrever amostra modificada
        fwrite(&buffer, sizeof(int16_t), 1, output);
    }

    // Fechar arquivos
    fclose(input);
    fclose(output);

    return 0;
}
