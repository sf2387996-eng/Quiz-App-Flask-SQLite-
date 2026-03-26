"""
User routes for dashboard, history, and leaderboard.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, User, Quiz, Result, UserBadge, Badge
from sqlalchemy import func

user_bp = Blueprint('user', __name__)


@user_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard with statistics and recent activity."""
    # Get user's quiz results
    results = Result.query.filter_by(user_id=current_user.id)\
        .order_by(Result.completed_at.desc())\
        .limit(5)\
        .all()
    
    # Calculate statistics
    total_quizzes = Result.query.filter_by(user_id=current_user.id).count()
    total_score = db.session.query(func.sum(Result.score))\
        .filter_by(user_id=current_user.id).scalar() or 0
    avg_score = db.session.query(func.avg(Result.score))\
        .filter_by(user_id=current_user.id).scalar() or 0
    
    # Get user's badges
    user_badges = UserBadge.query.filter_by(user_id=current_user.id)\
        .order_by(UserBadge.awarded_at.desc())\
        .all()
    
    # Get available quizzes
    available_quizzes = Quiz.query.filter_by(is_active=True)\
        .order_by(Quiz.created_at.desc())\
        .limit(5)\
        .all()
    
    stats = {
        'total_quizzes': total_quizzes,
        'total_score': total_score,
        'avg_score': round(avg_score, 1) if avg_score else 0,
        'badges_count': len(user_badges)
    }
    
    return render_template('dashboard.html', 
                         results=results,
                         stats=stats,
                         badges=user_badges,
                         quizzes=available_quizzes)


@user_bp.route('/history')
@login_required
def history():
    """Display user's quiz attempt history."""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Paginated results
    pagination = Result.query.filter_by(user_id=current_user.id)\
        .order_by(Result.completed_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    results = pagination.items
    
    return render_template('history.html', 
                         results=results,
                         pagination=pagination)


@user_bp.route('/leaderboard')
@login_required
def leaderboard():
    """Display global leaderboard."""
    # Get top users by total score
    top_users = db.session.query(
        User.id,
        User.name,
        func.count(Result.id).label('quizzes_taken'),
        func.sum(Result.score).label('total_score'),
        func.avg(Result.percentage).label('avg_percentage')
    ).join(Result).group_by(User.id)\
     .order_by(func.sum(Result.score).desc())\
     .limit(50)\
     .all()
    
    # Get user's rank
    user_rank = None
    user_score = db.session.query(
        func.sum(Result.score).label('total')
    ).filter_by(user_id=current_user.id).scalar() or 0
    
    if user_score > 0:
        rank_query = db.session.query(
            func.count(User.id).label('rank')
        ).join(Result).group_by(User.id)\
         .having(func.sum(Result.score) > user_score).all()
        user_rank = len(rank_query) + 1
    
    # Get recent achievements
    recent_badges = UserBadge.query\
        .order_by(UserBadge.awarded_at.desc())\
        .limit(10)\
        .all()
    
    return render_template('leaderboard.html',
                         top_users=top_users,
                         user_rank=user_rank,
                         user_score=user_score,
                         recent_badges=recent_badges)


@user_bp.route('/badges')
@login_required
def badges():
    """Display user's earned badges."""
    user_badges = UserBadge.query.filter_by(user_id=current_user.id)\
        .order_by(UserBadge.awarded_at.desc())\
        .all()
    
    # All available badges
    all_badges = Badge.query.all()
    earned_ids = [ub.badge_id for ub in user_badges]
    
    return render_template('badges.html',
                         earned_badges=user_badges,
                         all_badges=all_badges,
                         earned_ids=earned_ids)


@user_bp.route('/profile')
@login_required
def profile():
    """User profile page."""
    # Get detailed statistics
    stats = {
        'total_quizzes': Result.query.filter_by(user_id=current_user.id).count(),
        'total_score': db.session.query(func.sum(Result.score))
                       .filter_by(user_id=current_user.id).scalar() or 0,
        'badges': UserBadge.query.filter_by(user_id=current_user.id).count(),
        'member_since': current_user.created_at
    }
    
    # Best scores
    best_scores = Result.query.filter_by(user_id=current_user.id)\
        .order_by(Result.score.desc())\
        .limit(5)\
        .all()
    
    return render_template('profile.html',
                         stats=stats,
                         best_scores=best_scores)
