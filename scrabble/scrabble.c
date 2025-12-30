#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>

// Pontuação das letras A-Z
int POINTS[] = {1, 3, 3, 2, 1, 4, 2, 4, 1, 8, 5, 1, 3, 1, 1, 3, 10, 1, 1, 1, 1, 4, 4, 8, 4, 10};

int compute_score(string word);

int main(void)
{
    // Entrada dos jogadores
    string word1 = get_string("Player 1: ");
    string word2 = get_string("Player 2: ");

    // Calcula as pontuações
    int score1 = compute_score(word1);
    int score2 = compute_score(word2);

    // Decide o vencedor
    if (score1 > score2)
    {
        printf("Player 1 wins!\n");
    }
    else if (score2 > score1)
    {
        printf("Player 2 wins!\n");
    }
    else
    {
        printf("Tie!\n");
    }
}

// Função que calcula a pontuação de uma palavra
int compute_score(string word)
{
    int score = 0;

    for (int i = 0, n = strlen(word); i < n; i++)
    {
        if (isalpha(word[i]))
        {
            char letter = toupper(word[i]);
            score += POINTS[letter - 'A'];
        }
    }

    return score;
}
