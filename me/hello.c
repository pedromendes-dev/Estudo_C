#include <cs50.h>
#include <stdio.h>

int main(void)
{
    // Ask for user's name
    string name = get_string("What's your name? ");

    // Say hello
    printf("hello, %s\n", name);
}
