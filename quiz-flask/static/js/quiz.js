/**
 * Quiz Master - Quiz Timer and Interactions
 */

let timerInterval;
let timeRemaining;
let quizId;
let totalQuestions;

/**
 * Initialize quiz functionality
 */
document.addEventListener('DOMContentLoaded', function() {
    initQuizOptions();
    initAnswerForm();
    initTimer();
});

/**
 * Initialize option selection
 */
function initQuizOptions() {
    const optionBtns = document.querySelectorAll('.option-btn');
    const selectedInput = document.getElementById('selectedAnswer');
    const submitBtn = document.getElementById('submitBtn');
    
    optionBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            // Remove selected class from all buttons
            optionBtns.forEach(b => b.classList.remove('selected'));
            
            // Add selected class to clicked button
            this.classList.add('selected');
            
            // Update hidden input
            const option = this.dataset.option;
            selectedInput.value = option;
            
            // Enable submit button
            submitBtn.disabled = false;
        });
    });
}

/**
 * Initialize answer form submission
 */
function initAnswerForm() {
    const form = document.getElementById('answerForm');
    if (!form) return;
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const questionId = document.querySelector('input[name="question_id"]').value;
        const answer = document.getElementById('selectedAnswer').value;
        
        if (!answer) {
            showToast('Please select an answer', 'warning');
            return;
        }
        
        try {
            const response = await fetch(`/quiz/${quizId}/answer`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    question_id: parseInt(questionId),
                    answer: answer
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                if (data.finished) {
                    // Quiz finished, redirect to submit
                    window.location.href = data.next;
                } else {
                    // Go to next question
                    window.location.href = data.next;
                }
            } else {
                showToast(data.error || 'Error submitting answer', 'danger');
            }
        } catch (error) {
            console.error('Error:', error);
            showToast('Network error. Please try again.', 'danger');
        }
    });
}

/**
 * Initialize countdown timer
 */
function initTimer() {
    const timerEl = document.getElementById('timeRemaining');
    if (!timerEl) return;
    
    timeRemaining = parseInt(timerEl.textContent);
    totalQuestions = window.totalQuestions || 1;
    
    updateTimerDisplay();
    
    timerInterval = setInterval(() => {
        timeRemaining--;
        updateTimerDisplay();
        
        // Warning at 1 minute
        if (timeRemaining === 60) {
            showToast('1 minute remaining!', 'warning');
            document.getElementById('timer').classList.add('text-warning');
        }
        
        // Warning at 30 seconds
        if (timeRemaining === 30) {
            showToast('30 seconds remaining!', 'warning');
            document.getElementById('timer').classList.remove('text-warning');
            document.getElementById('timer').classList.add('text-danger');
        }
        
        // Auto-submit when time runs out
        if (timeRemaining <= 0) {
            clearInterval(timerInterval);
            autoSubmit();
        }
    }, 1000);
}

/**
 * Update timer display
 */
function updateTimerDisplay() {
    const timerEl = document.getElementById('timeRemaining');
    if (timerEl) {
        timerEl.textContent = timeRemaining;
        
        // Change color when low
        if (timeRemaining < 60) {
            timerEl.classList.add('text-danger');
        }
    }
}

/**
 * Auto-submit quiz when time expires
 */
function autoSubmit() {
    showToast('Time\'s up! Submitting quiz...', 'info');
    
    // Disable all options
    document.querySelectorAll('.option-btn').forEach(btn => {
        btn.disabled = true;
    });
    document.getElementById('submitBtn').disabled = true;
    
    // Submit empty answers for remaining questions
    // Then redirect to submit page
    setTimeout(() => {
        window.location.href = `/quiz/${quizId}/submit`;
    }, 1500);
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast position-fixed bottom-0 end-0 m-3 bg-${type} text-white`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="toast-body d-flex align-items-center">
            ${message}
            <button type="button" class="btn-close btn-close-white ms-2" data-bs-dismiss="toast"></button>
        </div>
    `;
    document.body.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    toast.addEventListener('hidden.bs.toast', () => toast.remove());
}

/**
 * Navigate to specific question (if implemented)
 */
function goToQuestion(index) {
    // This can be extended for question navigation
    console.log('Navigate to question:', index);
}

/**
 * Calculate progress percentage
 */
function calculateProgress() {
    const progressBar = document.querySelector('.progress-bar');
    if (progressBar && totalQuestions) {
        const currentQuestion = parseInt(progressBar.parentElement.parentElement.querySelector('.text-muted').textContent.split(' ')[1]);
        const percentage = (currentQuestion / totalQuestions) * 100;
        progressBar.style.width = percentage + '%';
    }
}

/**
 * Save draft answer to localStorage
 */
function saveDraft(questionId, answer) {
    const drafts = JSON.parse(localStorage.getItem('quiz_drafts') || '{}');
    drafts[questionId] = answer;
    localStorage.setItem('quiz_drafts', JSON.stringify(drafts));
}

/**
 * Load draft answers from localStorage
 */
function loadDrafts() {
    return JSON.parse(localStorage.getItem('quiz_drafts') || '{}');
}

/**
 * Clear draft answers
 */
function clearDrafts() {
    localStorage.removeItem('quiz_drafts');
}

/**
 * Warn user before leaving page
 */
window.addEventListener('beforeunload', function(e) {
    if (timerInterval && timeRemaining > 0) {
        e.preventDefault();
        e.returnValue = 'You have an active quiz. Are you sure you want to leave?';
    }
});
