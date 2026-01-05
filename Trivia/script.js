document.addEventListener('DOMContentLoaded', function() {
    // Part 1: Multiple Choice Question Logic
    const optionButtons = document.querySelectorAll('.option');

    optionButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove any previous feedback and reset all buttons
            const feedback = this.closest('.question-section').querySelector('.feedback');
            feedback.textContent = '';
            feedback.className = 'feedback';

            // Reset all buttons in this question section
            const questionSection = this.closest('.question-section');
            questionSection.querySelectorAll('.option').forEach(btn => {
                btn.classList.remove('correct', 'incorrect');
            });

            // Check if answer is correct
            const isCorrect = this.getAttribute('data-correct') === 'true';

            if (isCorrect) {
                this.classList.add('correct');
                feedback.textContent = 'Correct!';
                feedback.classList.add('correct', 'show');
            } else {
                this.classList.add('incorrect');

                // Highlight the correct answer
                const correctButton = questionSection.querySelector('.option[data-correct="true"]');
                if (correctButton) {
                    correctButton.classList.add('correct');
                }

                feedback.textContent = 'Incorrect';
                feedback.classList.add('incorrect', 'show');
            }
        });
    });

    // Part 2: Free Response Question Logic
    const answerInput = document.getElementById('answer-input');
    const checkAnswerButton = document.getElementById('check-answer');
    const feedback2 = document.getElementById('feedback2');

    checkAnswerButton.addEventListener('click', function() {
        const userAnswer = answerInput.value.trim().toLowerCase();
        const correctAnswer = 'switzerland'; // The correct answer

        // Clear previous feedback
        feedback2.textContent = '';
        feedback2.className = 'feedback';
        answerInput.classList.remove('correct', 'incorrect');

        if (userAnswer === '') {
            feedback2.textContent = 'Please enter an answer!';
            feedback2.classList.add('incorrect', 'show');
            answerInput.classList.add('incorrect');
            return;
        }

        if (userAnswer === correctAnswer) {
            answerInput.classList.add('correct');
            feedback2.textContent = 'Correct!';
            feedback2.classList.add('correct', 'show');
        } else {
            answerInput.classList.add('incorrect');
            feedback2.textContent = 'Incorrect. The correct answer is Switzerland.';
            feedback2.classList.add('incorrect', 'show');
        }
    });

    // Allow pressing Enter to submit answer
    answerInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            checkAnswerButton.click();
        }
    });

    // Additional question logic (Part 3)
    const part3Buttons = document.querySelectorAll('.question-section:nth-child(3) .option');
    const feedback3 = document.getElementById('feedback3');

    part3Buttons.forEach(button => {
        button.addEventListener('click', function() {
            // Clear previous feedback and reset buttons
            feedback3.textContent = '';
            feedback3.className = 'feedback';

            const questionSection = this.closest('.question-section');
            questionSection.querySelectorAll('.option').forEach(btn => {
                btn.classList.remove('correct', 'incorrect');
            });

            // Check answer
            const isCorrect = this.getAttribute('data-correct') === 'true';

            if (isCorrect) {
                this.classList.add('correct');
                feedback3.textContent = 'Correct! Jupiter is the largest planet!';
                feedback3.classList.add('correct', 'show');
            } else {
                this.classList.add('incorrect');

                // Highlight correct answer
                const correctButton = questionSection.querySelector('.option[data-correct="true"]');
                if (correctButton) {
                    correctButton.classList.add('correct');
                }

                feedback3.textContent = 'Incorrect. Jupiter is the largest planet in our solar system.';
                feedback3.classList.add('incorrect', 'show');
            }
        });
    });
});
