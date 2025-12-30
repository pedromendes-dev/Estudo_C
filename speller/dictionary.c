// dictionary.c

// Implementa as funcionalidades do dicionário

#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "dictionary.h"

// Representa um nó em uma tabela hash
typedef struct node
{
    char word[LENGTH + 1];
    struct node *next;
} node;

// Define o número de buckets na tabela hash
const unsigned int N = 20000;  // Aumentado para melhor desempenho

// Tabela hash
node *table[N];

// Contador de palavras carregadas no dicionário
unsigned int word_count = 0;

// Converte uma palavra em índice hash
unsigned int hash(const char *word)
{
    // Função de hash djb2
    unsigned long hash = 5381;
    int c;

    while ((c = tolower(*word++)))
    {
        hash = ((hash << 5) + hash) + c; // hash * 33 + c
    }

    return hash % N;
}

// Retorna true se a palavra está no dicionário, false caso contrário
bool check(const char *word)
{
    // Calcula o índice hash
    unsigned int index = hash(word);
    
    // Percorre a lista encadeada naquele índice
    for (node *cursor = table[index]; cursor != NULL; cursor = cursor->next)
    {
        if (strcasecmp(cursor->word, word) == 0)
        {
            return true;
        }
    }
    
    return false;
}

// Carrega o dicionário em memória; retorna true se bem-sucedido
bool load(const char *dictionary)
{
    // Abre o arquivo de dicionário
    FILE *file = fopen(dictionary, "r");
    if (file == NULL)
    {
        return false;
    }
    
    // Buffer para ler palavras
    char word[LENGTH + 1];
    
    // Lê as palavras do dicionário
    while (fscanf(file, "%s", word) != EOF)
    {
        // Cria um novo nó
        node *new_node = malloc(sizeof(node));
        if (new_node == NULL)
        {
            fclose(file);
            return false;
        }
        
        // Copia a palavra para o nó
        strcpy(new_node->word, word);
        
        // Gera o índice hash para a palavra
        unsigned int index = hash(word);
        
        // Insere o nó no início da lista encadeada
        new_node->next = table[index];
        table[index] = new_node;
        
        // Incrementa o contador de palavras
        word_count++;
    }
    
    // Fecha o arquivo do dicionário
    fclose(file);
    
    return true;
}

// Retorna a quantidade de palavras carregadas; 0 caso ainda não carregado
unsigned int size(void)
{
    return word_count;
}

// Descarrega o dicionário da memória; retorna true se bem-sucedido
bool unload(void)
{
    // Percorre todos os buckets
    for (unsigned int i = 0; i < N; i++)
    {
        // Libera a lista encadeada deste bucket
        node *cursor = table[i];
        while (cursor != NULL)
        {
            node *temp = cursor;
            cursor = cursor->next;
            free(temp);
        }
        
        // Ajusta o bucket para NULL
        table[i] = NULL;
    }
    
    return true;
}