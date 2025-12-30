#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[])
{
    // Verifica o número de argumentos
    if (argc != 2)
    {
        printf("Usage: ./recover IMAGE\n");
        return 1;
    }

    // Abre o arquivo de imagem forense
    FILE *input = fopen(argv[1], "r");
    if (input == NULL)
    {
        printf("Could not open %s.\n", argv[1]);
        return 1;
    }

    // Buffer para armazenar blocos de 512 bytes
    uint8_t buffer[512];

    // Contador para nomear os arquivos JPEG
    int jpeg_count = 0;

    // Ponteiro para o arquivo JPEG de saída
    FILE *output = NULL;

    // Nome do arquivo JPEG
    char filename[8];

    // Lê blocos de 512 bytes
    while (fread(buffer, 1, 512, input) == 512)
    {
        // Verifica se é o início de um JPEG
        if (buffer[0] == 0xff && buffer[1] == 0xd8 && buffer[2] == 0xff &&
            (buffer[3] & 0xf0) == 0xe0)
        {
            // Se já estivermos escrevendo um JPEG, fecha o anterior
            if (output != NULL)
            {
                fclose(output);
            }

            // Cria novo nome de arquivo
            sprintf(filename, "%03i.jpg", jpeg_count);
            jpeg_count++;

            // Abre novo arquivo JPEG
            output = fopen(filename, "w");
            if (output == NULL)
            {
                printf("Could not create %s.\n", filename);
                fclose(input);
                return 1;
            }
        }

        // Se estivermos dentro de um JPEG, escreve no arquivo
        if (output != NULL)
        {
            fwrite(buffer, 1, 512, output);
        }
    }

    // Fecha os arquivos
    if (output != NULL)
    {
        fclose(output);
    }
    fclose(input);

    return 0;
}
