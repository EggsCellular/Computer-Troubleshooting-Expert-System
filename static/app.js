// Expert System Application Logic

// Problem definitions
const problems = {
    '1': {
        title: 'Performance Issue',
        questions: [
            {
                id: 'slow',
                text: 'Does the computer become slow after several hours of use?',
                type: 'yesno'
            },
            {
                id: 'task_manager',
                text: 'Have you checked Task Manager?',
                type: 'yesno',
                dependsOn: { slow: 'yes' }
            },
            {
                id: 'usage',
                text: 'Is CPU or memory utilization high?',
                type: 'yesno',
                dependsOn: { task_manager: 'yes' }
            }
        ]
    },
    '2': {
        title: 'Power Issue',
        questions: [
            {
                id: 'power',
                text: 'Does the computer fail to turn on?',
                type: 'yesno'
            },
            {
                id: 'plugged',
                text: 'Is the device plugged into a power source?',
                type: 'yesno',
                dependsOn: { power: 'yes' }
            },
            {
                id: 'charging',
                text: 'Is the battery charging?',
                type: 'yesno',
                dependsOn: { plugged: 'yes' }
            },
            {
                id: 'cable',
                text: 'Did replacing the power cable fix the issue?',
                type: 'yesno',
                dependsOn: { plugged: 'yes' }
            }
        ]
    },
    '3': {
        title: 'Internet Connectivity',
        questions: [
            {
                id: 'wifi',
                text: 'Is Wi-Fi connected?',
                type: 'yesno'
            },
            {
                id: 'internet',
                text: 'Is there internet access?',
                type: 'yesno',
                dependsOn: { wifi: 'yes' }
            },
            {
                id: 'router',
                text: 'Does the router have internet connection?',
                type: 'yesno',
                dependsOn: { internet: 'no' }
            }
        ]
    },
    '4': {
        title: 'System Freezing',
        questions: [
            {
                id: 'freeze',
                text: 'Does the computer respond slowly or freeze?',
                type: 'yesno'
            },
            {
                id: 'usage',
                text: 'Is CPU or memory usage high?',
                type: 'yesno',
                dependsOn: { freeze: 'yes' }
            }
        ]
    },
    '5': {
        title: 'Display Issue',
        questions: [
            {
                id: 'power_on',
                text: 'Is the computer powered on?',
                type: 'yesno'
            },
            {
                id: 'image',
                text: 'Is there an image on the screen?',
                type: 'yesno',
                dependsOn: { power_on: 'yes' }
            },
            {
                id: 'monitor',
                text: 'Is the monitor turned on?',
                type: 'yesno',
                dependsOn: { image: 'no' }
            },
            {
                id: 'cable',
                text: 'Is the video cable connected?',
                type: 'yesno',
                dependsOn: { image: 'no', monitor: 'yes' }
            },
            {
                id: 'swap',
                text: 'Did swapping the cable fix the issue?',
                type: 'yesno',
                dependsOn: { cable: 'yes' }
            }
        ]
    }
};

// Application State
let currentProblemId = null;
let currentQuestionIndex = 0;
let answers = {};

// DOM Elements
const problemSelection = document.getElementById('problem-selection');
const wizardView = document.getElementById('wizard-view');
const wizardTitle = document.getElementById('wizard-title');
const questionContainer = document.getElementById('question-container');
const resultContainer = document.getElementById('result-container');
const resultContent = document.getElementById('result-content');
const backButton = document.getElementById('back-button');
const nextButton = document.getElementById('next-button');
const restartButton = document.getElementById('restart-button');

// Initialize event listeners
document.addEventListener('DOMContentLoaded', () => {
    // Problem card clicks
    document.querySelectorAll('.problem-card').forEach(card => {
        card.addEventListener('click', () => {
            const problemId = card.dataset.problemId;
            startWizard(problemId);
        });
    });

    // Back button
    backButton.addEventListener('click', () => {
        resetWizard();
        showProblemSelection();
    });

    // Next button
    nextButton.addEventListener('click', () => {
        handleNext();
    });

    // Restart button
    restartButton.addEventListener('click', () => {
        resetWizard();
        showProblemSelection();
    });
});

// Start wizard for a problem
function startWizard(problemId) {
    currentProblemId = problemId;
    currentQuestionIndex = 0;
    answers = {};

    const problem = problems[problemId];
    wizardTitle.textContent = problem.title;

    showWizard();
    renderCurrentQuestion();
}

// Show wizard view
function showWizard() {
    problemSelection.classList.add('hidden');
    wizardView.classList.remove('hidden');
    resultContainer.classList.add('hidden');
    questionContainer.style.display = 'block';
    nextButton.style.display = 'inline-flex';

    // Show next button container
    const nextButtonContainer = nextButton.parentElement;
    if (nextButtonContainer) {
        nextButtonContainer.style.display = 'flex';
    }
}

// Show problem selection
function showProblemSelection() {
    wizardView.classList.add('hidden');
    problemSelection.classList.remove('hidden');
}

// Reset wizard state
function resetWizard() {
    currentProblemId = null;
    currentQuestionIndex = 0;
    answers = {};
    questionContainer.innerHTML = '';
    questionContainer.style.display = 'block';
    resultContainer.classList.add('hidden');

    // Show next button container
    const nextButtonContainer = nextButton.parentElement;
    if (nextButtonContainer) {
        nextButtonContainer.style.display = 'flex';
    }
}

// Get visible questions based on dependencies
function getVisibleQuestions() {
    const problem = problems[currentProblemId];
    if (!problem) return [];

    const visible = [];

    for (let i = 0; i < problem.questions.length; i++) {
        const q = problem.questions[i];

        // Always show first question
        if (i === 0) {
            visible.push(q);
            continue;
        }

        // Check if all dependencies are met
        let dependenciesMet = true;
        if (q.dependsOn) {
            for (const [key, value] of Object.entries(q.dependsOn)) {
                if (answers[key] !== value) {
                    dependenciesMet = false;
                    break;
                }
            }
        }

        if (!dependenciesMet) {
            continue; // Skip this question
        }

        // Check if all previous required questions are answered
        let previousAnswered = true;
        for (let j = 0; j < i; j++) {
            const prevQ = problem.questions[j];

            // Check if previous question should be shown
            let prevShouldShow = true;
            if (prevQ.dependsOn) {
                for (const [key, value] of Object.entries(prevQ.dependsOn)) {
                    if (answers[key] !== value) {
                        prevShouldShow = false;
                        break;
                    }
                }
            }

            // If previous question should be shown, it must be answered
            if (prevShouldShow && answers[prevQ.id] === undefined) {
                previousAnswered = false;
                break;
            }
        }

        if (previousAnswered) {
            visible.push(q);
        }
    }

    return visible;
}

// Render current question
function renderCurrentQuestion() {
    const visibleQuestions = getVisibleQuestions();

    if (visibleQuestions.length === 0) {
        // No questions, show result
        showResult();
        return;
    }

    // If current index is beyond visible questions, check if we can proceed
    if (currentQuestionIndex >= visibleQuestions.length) {
        // Check if all visible questions are answered
        const allAnswered = visibleQuestions.every(q => answers[q.id] !== undefined);
        if (allAnswered) {
            showResult();
            return;
        } else {
            // Find first unanswered question
            currentQuestionIndex = visibleQuestions.findIndex(q => answers[q.id] === undefined);
            if (currentQuestionIndex === -1) {
                showResult();
                return;
            }
        }
    }

    const currentQuestion = visibleQuestions[currentQuestionIndex];

    if (!currentQuestion) {
        // All questions answered
        showResult();
        return;
    }

    questionContainer.innerHTML = `
        <div class="question-item">
            <label class="question-label">${currentQuestion.text}</label>
            <div class="answer-options">
                <button class="answer-option ${answers[currentQuestion.id] === 'yes' ? 'selected' : ''}"
                        data-answer="yes" data-question-id="${currentQuestion.id}">
                    Yes
                </button>
                <button class="answer-option ${answers[currentQuestion.id] === 'no' ? 'selected' : ''}"
                        data-answer="no" data-question-id="${currentQuestion.id}">
                    No
                </button>
            </div>
        </div>
    `;

    // Add event listeners to answer options
    questionContainer.querySelectorAll('.answer-option').forEach(option => {
        option.addEventListener('click', () => {
            const questionId = option.dataset.questionId;
            const answer = option.dataset.answer;

            // Update answer
            answers[questionId] = answer;

            // Update UI
            questionContainer.querySelectorAll('.answer-option').forEach(opt => {
                opt.classList.remove('selected');
            });
            option.classList.add('selected');

            // Enable next button
            nextButton.disabled = false;
            nextButton.style.opacity = '1';
        });
    });

    // Update next button state
    if (answers[currentQuestion.id] !== undefined) {
        nextButton.disabled = false;
        nextButton.style.opacity = '1';
    } else {
        nextButton.disabled = true;
        nextButton.style.opacity = '0.5';
    }
}

// Handle next button click
function handleNext() {
    const visibleQuestions = getVisibleQuestions();
    const currentQuestion = visibleQuestions[currentQuestionIndex];

    if (!currentQuestion || answers[currentQuestion.id] === undefined) {
        return;
    }

    // Move to next question
    currentQuestionIndex++;

    // Recalculate visible questions (new questions may have appeared)
    const newVisibleQuestions = getVisibleQuestions();

    // Check if there are more questions to answer
    if (currentQuestionIndex >= newVisibleQuestions.length) {
        // Check if all visible questions are answered
        const allAnswered = newVisibleQuestions.every(q => answers[q.id] !== undefined);
        if (allAnswered) {
            showResult();
        } else {
            // Find first unanswered question
            currentQuestionIndex = newVisibleQuestions.findIndex(q => answers[q.id] === undefined);
            if (currentQuestionIndex === -1) {
                showResult();
            } else {
                renderCurrentQuestion();
            }
        }
    } else {
        renderCurrentQuestion();
    }
}

// Show diagnosis result
function showResult() {
    questionContainer.innerHTML = '<p class="text-slate-600">Processing diagnosis...</p>';
    nextButton.style.display = 'none';

    // Send request to server
    fetch('/api/diagnose', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            problemId: currentProblemId,
            answers: answers
        })
    })
    .then(async response => {
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Unable to get a diagnosis.');
        }
        return data;
    })
    .then(data => {
        displayResult(data);
    })
    .catch(error => {
        console.error('Error:', error);
        questionContainer.style.display = 'none';
        const nextButtonContainer = nextButton.parentElement;
        if (nextButtonContainer) {
            nextButtonContainer.style.display = 'none';
        }
        resultContent.textContent = error.message || 'Error getting diagnosis. Please try again.';
        resultContainer.classList.remove('hidden');
    });
}

// Display result
function displayResult(result) {
    let html = '';

    if (result.conclusion) {
        html += `
            <div class="result-section result-info">
                <span class="result-label">Conclusion:</span>
                <span class="result-value">${result.conclusion}</span>
            </div>
        `;
    }

    if (result.recommendation) {
        html += `
            <div class="result-section result-warning">
                <span class="result-label">Recommendation:</span>
                <span class="result-value">${result.recommendation}</span>
            </div>
        `;
    }

    if (result.result) {
        html += `
            <div class="result-section result-success">
                <span class="result-label">Expected Result:</span>
                <span class="result-value">${result.result}</span>
            </div>
        `;
    }

    // Hide question container completely
    questionContainer.style.display = 'none';
    questionContainer.innerHTML = '';

    // Hide next button container
    const nextButtonContainer = nextButton.parentElement;
    if (nextButtonContainer) {
        nextButtonContainer.style.display = 'none';
    }

    resultContent.innerHTML = html;
    resultContainer.classList.remove('hidden');
}
