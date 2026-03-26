"""
Admin routes for managing quizzes, users, and viewing analytics.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from models import db, User, Quiz, Question, Result, Badge, UserBadge
from sqlalchemy import func
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    """Decorator to require admin role."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('user.dashboard'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/')
@admin_required
def dashboard():
    """Admin dashboard with overview statistics."""
    # Count statistics
    total_users = User.query.count()
    total_quizzes = Quiz.query.count()
    total_results = Result.query.count()
    total_badges = Badge.query.count()
    
    # Recent activity
    recent_results = Result.query\
        .order_by(Result.completed_at.desc())\
        .limit(10)\
        .all()
    
    # Quiz statistics
    quiz_stats = db.session.query(
        Quiz.id,
        Quiz.title,
        func.count(Result.id).label('attempts'),
        func.avg(Result.percentage).label('avg_score')
    ).outerjoin(Result).group_by(Quiz.id)\
     .order_by(func.count(Result.id).desc())\
     .limit(5)\
     .all()
    
    stats = {
        'total_users': total_users,
        'total_quizzes': total_quizzes,
        'total_results': total_results,
        'total_badges': total_badges
    }
    
    return render_template('admin/dashboard.html',
                         stats=stats,
                         recent_results=recent_results,
                         quiz_stats=quiz_stats)


@admin_bp.route('/users')
@admin_required
def users():
    """Manage users list."""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    search = request.args.get('search', '')
    
    query = User.query
    if search:
        query = query.filter(
            (User.name.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%'))
        )
    
    pagination = query.order_by(User.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/users.html',
                         users=pagination.items,
                         pagination=pagination,
                         search=search)


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    """Edit user details."""
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        user.name = request.form.get('name', user.name)
        user.role = request.form.get('role', user.role)
        
        new_password = request.form.get('password', '').strip()
        if new_password:
            if len(new_password) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return render_template('admin/edit_user.html', user=user)
            user.set_password(new_password)
        
        db.session.commit()
        flash('User updated successfully.', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/edit_user.html', user=user)


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    """Delete a user."""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('Cannot delete your own account.', 'danger')
        return redirect(url_for('admin.users'))
    
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/quizzes')
@admin_required
def quizzes():
    """Manage quizzes list."""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    search = request.args.get('search', '')
    
    query = Quiz.query
    if search:
        query = query.filter(Quiz.title.ilike(f'%{search}%'))
    
    pagination = query.order_by(Quiz.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/quizzes.html',
                         quizzes=pagination.items,
                         pagination=pagination,
                         search=search)


@admin_bp.route('/quizzes/create', methods=['GET', 'POST'])
@admin_required
def create_quiz():
    """Create a new quiz."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'General').strip()
        time_limit = request.form.get('time_limit', 10, type=int)
        
        if not title:
            flash('Quiz title is required.', 'danger')
            return render_template('admin/create_quiz.html')
        
        quiz = Quiz(
            title=title,
            description=description,
            category=category,
            time_limit=time_limit,
            created_by=current_user.id
        )
        
        db.session.add(quiz)
        db.session.commit()
        
        flash(f'Quiz "{title}" created. Add questions now.', 'success')
        return redirect(url_for('admin.edit_quiz', quiz_id=quiz.id))
    
    return render_template('admin/create_quiz.html')


@admin_bp.route('/quizzes/<int:quiz_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_quiz(quiz_id):
    """Edit quiz and manage questions."""
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if request.method == 'POST':
        quiz.title = request.form.get('title', quiz.title)
        quiz.description = request.form.get('description', quiz.description)
        quiz.category = request.form.get('category', quiz.category)
        quiz.time_limit = request.form.get('time_limit', quiz.time_limit, type=int)
        quiz.is_active = bool(request.form.get('is_active'))
        
        db.session.commit()
        flash('Quiz updated.', 'success')
        return redirect(url_for('admin.quizzes'))
    
    return render_template('admin/edit_quiz.html', quiz=quiz)


@admin_bp.route('/quizzes/<int:quiz_id>/delete', methods=['POST'])
@admin_required
def delete_quiz(quiz_id):
    """Delete a quiz."""
    quiz = Quiz.query.get_or_404(quiz_id)
    
    db.session.delete(quiz)
    db.session.commit()
    flash('Quiz deleted.', 'success')
    return redirect(url_for('admin.quizzes'))


@admin_bp.route('/quizzes/<int:quiz_id>/questions/add', methods=['POST'])
@admin_required
def add_question(quiz_id):
    """Add a question to a quiz."""
    quiz = Quiz.query.get_or_404(quiz_id)
    
    question_text = request.form.get('question', '').strip()
    option_a = request.form.get('option_a', '').strip()
    option_b = request.form.get('option_b', '').strip()
    option_c = request.form.get('option_c', '').strip()
    option_d = request.form.get('option_d', '').strip()
    correct = request.form.get('correct_answer', '').strip().upper()
    points = request.form.get('points', 10, type=int)
    
    if not all([question_text, option_a, option_b, option_c, option_d]):
        flash('All fields are required.', 'danger')
        return redirect(url_for('admin.edit_quiz', quiz_id=quiz_id))
    
    if correct not in ['A', 'B', 'C', 'D']:
        flash('Correct answer must be A, B, C, or D.', 'danger')
        return redirect(url_for('admin.edit_quiz', quiz_id=quiz_id))
    
    question = Question(
        quiz_id=quiz_id,
        question_text=question_text,
        option_a=option_a,
        option_b=option_b,
        option_c=option_c,
        option_d=option_d,
        correct_answer=correct,
        points=points,
        order=quiz.questions.count()
    )
    
    db.session.add(question)
    db.session.commit()
    
    flash('Question added.', 'success')
    return redirect(url_for('admin.edit_quiz', quiz_id=quiz_id))


@admin_bp.route('/questions/<int:question_id>/delete', methods=['POST'])
@admin_required
def delete_question(question_id):
    """Delete a question."""
    question = Question.query.get_or_404(question_id)
    quiz_id = question.quiz_id
    
    db.session.delete(question)
    db.session.commit()
    
    flash('Question deleted.', 'success')
    return redirect(url_for('admin.edit_quiz', quiz_id=quiz_id))


@admin_bp.route('/analytics')
@admin_required
def analytics():
    """View detailed analytics."""
    # Time-based stats (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    daily_stats = db.session.query(
        func.date(Result.completed_at).label('date'),
        func.count(Result.id).label('attempts'),
        func.avg(Result.percentage).label('avg_score')
    ).filter(Result.completed_at >= thirty_days_ago)\
     .group_by(func.date(Result.completed_at))\
     .order_by(func.date(Result.completed_at))\
     .all()
    
    # Category stats
    category_stats = db.session.query(
        Quiz.category,
        func.count(Result.id).label('attempts'),
        func.avg(Result.percentage).label('avg_score')
    ).join(Result).group_by(Quiz.category).all()
    
    # Top performers
    top_performers = db.session.query(
        User.name,
        func.sum(Result.score).label('total_score'),
        func.avg(Result.percentage).label('avg_percentage')
    ).join(Result).group_by(User.id)\
     .order_by(func.sum(Result.score).desc())\
     .limit(10)\
     .all()
    
    return render_template('admin/analytics.html',
                         daily_stats=daily_stats,
                         category_stats=category_stats,
                         top_performers=top_performers)


@admin_bp.route('/badges')
@admin_required
def badges():
    """Manage badges."""
    badges_list = Badge.query.order_by(Badge.name).all()
    return render_template('admin/badges.html', badges=badges_list)


@admin_bp.route('/badges/create', methods=['POST'])
@admin_required
def create_badge():
    """Create a new badge."""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    icon = request.form.get('icon', 'trophy')
    condition_type = request.form.get('condition_type')
    condition_value = request.form.get('condition_value', 1, type=int)
    
    if not name:
        flash('Badge name is required.', 'danger')
        return redirect(url_for('admin.badges'))
    
    badge = Badge(
        name=name,
        description=description,
        icon=icon,
        condition_type=condition_type,
        condition_value=condition_value
    )
    
    db.session.add(badge)
    db.session.commit()
    
    flash('Badge created.', 'success')
    return redirect(url_for('admin.badges'))
