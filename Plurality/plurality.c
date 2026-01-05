#include <cs50.h>
#include <stdio.h>
#include <string.h>

#define MAX 9

typedef struct
{
    string name;
    int votes;
} candidate;

candidate candidates[MAX];

int candidate_count;

bool vote(string name);
void print_winner(void);

int main(int argc, string argv[])
{
    // Verificar uso correto
    if (argc < 2)
    {
        printf("Uso: plurality [candidato ...]\n");
        return 1;
    }

    // Verificar se há muitos candidatos
    candidate_count = argc - 1;
    if (candidate_count > MAX)
    {
        printf("Número máximo de candidatos é %i\n", MAX);
        return 2;
    }

    // Inicializar array de candidatos
    for (int i = 0; i < candidate_count; i++)
    {
        candidates[i].name = argv[i + 1];
        candidates[i].votes = 0;
    }

    int voter_count = get_int("Número de eleitores: ");

    // Loop para obter votos
    for (int i = 0; i < voter_count; i++)
    {
        string name = get_string("Voto: ");

        // Verificar se o voto é válido
        if (!vote(name))
        {
            printf("Voto inválido.\n");
        }
    }

    // Exibir vencedor(es)
    print_winner();
}

// Atualizar contagem de votos dado um novo voto
bool vote(string name)
{
    for (int i = 0; i < candidate_count; i++)
    {
        if (strcmp(candidates[i].name, name) == 0)
        {
            candidates[i].votes++;
            return true;
        }
    }
    return false;
}

// Exibir o vencedor (ou vencedores) da eleição
void print_winner(void)
{
    int max_votes = 0;

    // Encontrar o número máximo de votos
    for (int i = 0; i < candidate_count; i++)
    {
        if (candidates[i].votes > max_votes)
        {
            max_votes = candidates[i].votes;
        }
    }

    // Imprimir todos os candidatos com votos máximos
    for (int i = 0; i < candidate_count; i++)
    {
        if (candidates[i].votes == max_votes)
        {
            printf("%s\n", candidates[i].name);
        }
    }
}
