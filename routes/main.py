"""
Main public routes: landing, browse jobs, browse freelancers, job detail, profile
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
from sqlalchemy import or_, func
from extensions import db
from models import User, Job, Review, Skill, Application, Notification

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    # Stats for hero section
    total_freelancers = User.query.filter_by(role='freelancer', is_active=True).count()
    total_jobs = Job.query.filter_by(status='open').count()
    total_clients = User.query.filter_by(role='client', is_active=True).count()

    # Featured freelancers
    featured_freelancers = User.query.filter_by(role='freelancer', is_active=True).limit(6).all()

    # Recent jobs
    recent_jobs = Job.query.filter_by(status='open').order_by(Job.created_at.desc()).limit(6).all()

    # Skill categories
    categories = db.session.query(Skill.category, func.count(Skill.id)).group_by(Skill.category).all()

    return render_template('index.html',
        total_freelancers=total_freelancers,
        total_jobs=total_jobs,
        total_clients=total_clients,
        featured_freelancers=featured_freelancers,
        recent_jobs=recent_jobs,
        categories=categories
    )


@main_bp.route('/jobs')
def browse_jobs():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('q', '').strip()
    category = request.args.get('category', '')
    budget_type = request.args.get('budget_type', '')
    min_budget = request.args.get('min_budget', type=float)
    max_budget = request.args.get('max_budget', type=float)
    sort = request.args.get('sort', 'newest')

    query = Job.query.filter_by(status='open')

    if search:
        query = query.filter(or_(
            Job.title.ilike(f'%{search}%'),
            Job.description.ilike(f'%{search}%'),
            Job.skills_required.ilike(f'%{search}%')
        ))
    if category:
        query = query.filter(Job.category == category)
    if budget_type:
        query = query.filter(Job.budget_type == budget_type)
    if min_budget:
        query = query.filter(Job.budget_min >= min_budget)
    if max_budget:
        query = query.filter(Job.budget_max <= max_budget)

    if sort == 'oldest':
        query = query.order_by(Job.created_at.asc())
    elif sort == 'budget_high':
        query = query.order_by(Job.budget_max.desc())
    elif sort == 'budget_low':
        query = query.order_by(Job.budget_min.asc())
    else:
        query = query.order_by(Job.created_at.desc())

    jobs = query.paginate(page=page, per_page=10, error_out=False)
    categories = db.session.query(Job.category).distinct().filter(Job.category.isnot(None)).all()

    return render_template('jobs/browse.html',
        jobs=jobs, search=search, category=category,
        budget_type=budget_type, sort=sort,
        categories=[c[0] for c in categories]
    )


@main_bp.route('/jobs/<int:job_id>')
def job_detail(job_id):
    job = Job.query.get_or_404(job_id)
    # Increment views
    job.views += 1
    db.session.commit()

    already_applied = False
    if current_user.is_authenticated and current_user.role == 'freelancer':
        already_applied = Application.query.filter_by(
            job_id=job_id, freelancer_id=current_user.id
        ).first() is not None

    return render_template('jobs/detail.html', job=job, already_applied=already_applied)


@main_bp.route('/freelancers')
def browse_freelancers():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('q', '').strip()
    skill = request.args.get('skill', '')
    min_rate = request.args.get('min_rate', type=float)
    max_rate = request.args.get('max_rate', type=float)
    sort = request.args.get('sort', 'newest')

    query = User.query.filter_by(role='freelancer', is_active=True)

    if search:
        query = query.filter(or_(
            User.full_name.ilike(f'%{search}%'),
            User.bio.ilike(f'%{search}%'),
            User.username.ilike(f'%{search}%')
        ))
    if min_rate:
        query = query.filter(User.hourly_rate >= min_rate)
    if max_rate:
        query = query.filter(User.hourly_rate <= max_rate)

    if sort == 'rate_low':
        query = query.order_by(User.hourly_rate.asc())
    elif sort == 'rate_high':
        query = query.order_by(User.hourly_rate.desc())
    else:
        query = query.order_by(User.created_at.desc())

    freelancers = query.paginate(page=page, per_page=12, error_out=False)
    all_skills = Skill.query.order_by(Skill.name).all()

    return render_template('freelancers/browse.html',
        freelancers=freelancers, search=search,
        skill=skill, sort=sort, all_skills=all_skills
    )


@main_bp.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    reviews = Review.query.filter_by(reviewee_id=user.id).order_by(Review.created_at.desc()).all()
    return render_template('profile.html', user=user, reviews=reviews)


@main_bp.route('/notifications')
@login_required
def notifications():
    notifs = Notification.query.filter_by(user_id=current_user.id)\
        .order_by(Notification.created_at.desc()).all()
    # Mark all as read
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    return render_template('notifications.html', notifications=notifs)
