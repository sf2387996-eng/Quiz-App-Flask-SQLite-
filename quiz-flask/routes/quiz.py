"""
Quiz routes for taking quizzes, submitting answers, and calculating scores.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import login_required, current_user
from models import db, Quiz, Question, Result, User, Badge, UserBadge
from datetime import datetime
import random

quiz_bp = Blueprint('quiz', __name__)


@quiz_bp.route('/')
def index():
    """List all available quizzes."""
    quizzes = Quiz.query.filter_by(is_active=True).order_by(Quiz.created_at.desc()).all()
    categories = db.session.query(Quiz.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    return render_template('quiz_list.html', quizzes=quizzes, categories=categories)


@quiz_bp.route('/<int:quiz_id>')
def details(quiz_id):
    """View quiz details before starting."""
    quiz = Quiz.query.get_or_404(quiz_id)
    question_count = quiz.questions.count()
    return render_template('quiz_details.html', quiz=quiz, question_count=question_count)


@quiz_bp.route('/<int:quiz_id>/start', methods=['GET', 'POST'])
@login_required
def start(quiz_id):
    """Start a quiz session."""
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Get all questions for this quiz
    questions = Question.query.filter_by(quiz_id=quiz_id).order_by(Question.order).all()
    
    if not questions:
        flash('This quiz has no questions yet.', 'warning')
        return redirect(url_for('quiz.index'))
    
    # Shuffle questions if needed
    question_ids = [q.id for q in questions]
    random.shuffle(question_ids)
    
    # Store quiz data in session
    session['quiz_id'] = quiz_id
    session['questions'] = question_ids
    session['current_question'] = 0
    session['answers'] = {}
    session['start_time'] = datetime.utcnow().isoformat()
    session['quiz_started'] = True
    
    return redirect(url_for('quiz.question', quiz_id=quiz_id))


@quiz_bp.route('/<int:quiz_id>/question')
@login_required
def question(quiz_id):
    """Display current question."""
    if not session.get('quiz_started') or session.get('quiz_id') != quiz_id:
        flash('Please start the quiz first.', 'warning')
        return redirect(url_for('quiz.details', quiz_id=quiz_id))
    
    questions = session.get('questions', [])
    current_idx = session.get('current_question', 0)
    
    if current_idx >= len(questions):
        return redirect(url_for('quiz.submit', quiz_id=quiz_id))
    
    question_id = questions[current_idx]
    question_obj = Question.query.get(question_id)
    
    quiz = Quiz.query.get(quiz_id)
    
    return render_template('quiz_question.html', 
                         quiz=quiz,
                         question=question_obj,
                         current=current_idx + 1,
                         total=len(questions))


@quiz_bp.route('/<int:quiz_id>/answer', methods=['POST'])
@login_required
def answer(quiz_id):
    """Submit answer for current question and move to next."""
    if not session.get('quiz_started') or session.get('quiz_id') != quiz_id:
        return jsonify({'error': 'Invalid quiz session'}), 400
    
    data = request.get_json()
    question_id = data.get('question_id')
    selected_answer = data.get('answer')
    
    if not question_id or not selected_answer:
        return jsonify({'error': 'Missing data'}), 400
    
    # Save answer to session
    answers = session.get('answers', {})
    answers[str(question_id)] = selected_answer
    session['answers'] = answers
    
    # Move to next question
    questions = session.get('questions', [])
    current_idx = session.get('current_question', 0) + 1
    session['current_question'] = current_idx
    
    if current_idx >= len(questions):
        return jsonify({'next': url_for('quiz.submit', quiz_id=quiz_id), 'finished': True})
    
    return jsonify({
        'next': url_for('quiz.question', quiz_id=quiz_id),
        'finished': False
    })


@quiz_bp.route('/<int:quiz_id>/submit')
@login_required
def submit(quiz_id):
    """Submit quiz and calculate score."""
    if not session.get('quiz_started') or session.get('quiz_id') != quiz_id:
        flash('Please start the quiz first.', 'warning')
        return redirect(url_for('quiz.index'))
    
    quiz = Quiz.query.get_or_404(quiz_id)
    answers = session.get('answers', {})
    questions = session.get('questions', [])
    
    score = 0
    correct_count = 0
    
    for question_id in questions:
        question_obj = Question.query.get(int(question_id))
        if question_obj:
            user_answer = answers.get(str(question_id))
            if user_answer and user_answer.upper() == question_obj.correct_answer.upper():
                score += question_obj.points
                correct_count += 1
    
    # Calculate time taken
    start_time = datetime.fromisoformat(session['start_time'])
    time_taken = int((datetime.utcnow() - start_time).total_seconds())
    
    # Save result
    result = Result(
        user_id=current_user.id,
        quiz_id=quiz_id,
        score=score,
        total_questions=len(questions),
        correct_answers=correct_count,
        time_taken=time_taken
    )
    db.session.add(result)
    
    # Award badges
    award_badges(current_user.id)
    
    db.session.commit()
    
    # Clear session
    session.pop('quiz_id', None)
    session.pop('questions', None)
    session.pop('current_question', None)
    session.pop('answers', None)
    session.pop('start_time', None)
    session.pop('quiz_started', None)
    
    return redirect(url_for('quiz.result', result_id=result.id))


@quiz_bp.route('/result/<int:result_id>')
@login_required
def result(result_id):
    """Display quiz result."""
    result_obj = Result.query.get_or_404(result_id)
    
    # Ensure user owns this result
    if result_obj.user_id != current_user.id and current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('user.dashboard'))
    
    quiz = result_obj.quiz
    return render_template('result.html', result=result_obj, quiz=quiz)


def award_badges(user_id):
    """Check and award badges to user based on conditions."""
    user = User.query.get(user_id)
    if not user:
        return
    
    # Get user's results
    results = Result.query.filter_by(user_id=user_id).all()
    
    # Count quizzes completed
    quizzes_completed = len(set(r.quiz_id for r in results))
    
    # Check for badges
    badges_to_award = []
    
    # First Quiz badge
    if quizzes_completed >= 1:
        badge = Badge.query.filter_by(name='First Quiz').first()
        if badge and not UserBadge.query.filter_by(user_id=user_id, badge_id=badge.id).first():
            badges_to_award.append(badge)
    
    # Quiz Enthusiast (5 quizzes)
    if quizzes_completed >= 5:
        badge = Badge.query.filter_by(name='Quiz Enthusiast').first()
        if badge and not UserBadge.query.filter_by(user_id=user_id, badge_id=badge.id).first():
            badges_to_award.append(badge)
    
    # High Scorer badge
    for r in results:
        if r.percentage >= 80 and r.total_questions >= 5:
            badge = Badge.query.filter_by(name='High Scorer').first()
            if badge and not UserBadge.query.filter_by(user_id=user_id, badge_id=badge.id).first():
                badges_to_award.append(badge)
            break
    
    # Award badges
    for badge in badges_to_award:
        user_badge = UserBadge(user_id=user_id, badge_id=badge.id)
        db.session.add(user_badge)
    
    if badges_to_award:
        db.session.commit()
