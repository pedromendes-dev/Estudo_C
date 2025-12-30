#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Cada pessoa tem dois pais e dois alelos
typedef struct person
{
    struct person *parents[2];
    char alleles[2];
} person;

const int GENERATIONS = 3;
const int INDENT_LENGTH = 4;

person *create_family(int generations);
void print_family(person *p, int generation);
void free_family(person *p);
char random_allele();

int main(void)
{
    // Inicializa o gerador de números aleatórios
    srand(time(0));

    // Cria uma nova família com três gerações
    person *p = create_family(GENERATIONS);

    // Imprime a árvore genealógica com os tipos sanguíneos
    print_family(p, 0);

    // Libera a memória alocada
    free_family(p);
}

// Cria um novo indivíduo com `generations`
person *create_family(int generations)
{
    // Aloca memória para a nova pessoa
    person *new_person = malloc(sizeof(person));
    if (new_person == NULL)
    {
        printf("Memory allocation failed.\n");
        return NULL;
    }

    // Caso ainda haja gerações para criar
    if (generations > 1)
    {
        // Cria dois novos pais para a pessoa atual
        person *parent0 = create_family(generations - 1);
        person *parent1 = create_family(generations - 1);

        // Define os ponteiros de pais para a pessoa atual
        new_person->parents[0] = parent0;
        new_person->parents[1] = parent1;

        // Atribui aleatoriamente os alelos da pessoa com base nos pais
        new_person->alleles[0] = parent0->alleles[rand() % 2];
        new_person->alleles[1] = parent1->alleles[rand() % 2];
    }
    else
    {
        // Define ponteiros de pais como NULL para a geração mais antiga
        new_person->parents[0] = NULL;
        new_person->parents[1] = NULL;

        // Atribui aleatoriamente os alelos para a geração mais antiga
        new_person->alleles[0] = random_allele();
        new_person->alleles[1] = random_allele();
    }

    // Retorna a pessoa recém-criada
    return new_person;
}

// Libera toda a memória alocada para a família
void free_family(person *p)
{
    // Caso base
    if (p == NULL)
    {
        return;
    }

    // Libera os pais recursivamente
    free_family(p->parents[0]);
    free_family(p->parents[1]);

    // Libera o filho
    free(p);
}

// Imprime cada membro da família e seus alelos
void print_family(person *p, int generation)
{
    // Caso base
    if (p == NULL)
    {
        return;
    }

    // Imprime a identação de acordo com a geração
    for (int i = 0; i < generation * INDENT_LENGTH; i++)
    {
        printf(" ");
    }

    // Imprime a pessoa
    if (generation == 0)
    {
        printf("Child (Generation %i): blood type %c%c\n", generation, p->alleles[0],
               p->alleles[1]);
    }
    else if (generation == 1)
    {
        printf("Parent (Generation %i): blood type %c%c\n", generation, p->alleles[0],
               p->alleles[1]);
    }
    else
    {
        for (int i = 0; i < generation - 2; i++)
        {
            printf("Great-");
        }
        printf("Grandparent (Generation %i): blood type %c%c\n", generation, p->alleles[0],
               p->alleles[1]);
    }

    // Imprime os pais da geração atual
    print_family(p->parents[0], generation + 1);
    print_family(p->parents[1], generation + 1);
}

// Escolhe aleatoriamente um alelo de tipo sanguíneo
char random_allele()
{
    int r = rand() % 3;
    if (r == 0)
    {
        return 'A';
    }
    else if (r == 1)
    {
        return 'B';
    }
    else
    {
        return 'O';
    }
}
