"""
Admin routes: dashboard, manage users, manage jobs, statistics
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from extensions import db
from models import User, Job, Application, Review, Payment, Notification

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin account required.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_freelancers = User.query.filter_by(role='freelancer').count()
    total_clients = User.query.filter_by(role='client').count()
    total_jobs = Job.query.count()
    open_jobs = Job.query.filter_by(status='open').count()
    completed_jobs = Job.query.filter_by(status='completed').count()
    total_revenue = db.session.query(func.sum(Payment.platform_fee)).filter_by(status='completed').scalar() or 0
    total_payments = db.session.query(func.sum(Payment.amount)).filter_by(status='completed').scalar() or 0

    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_jobs = Job.query.order_by(Job.created_at.desc()).limit(5).all()

    # Monthly stats for chart
    from datetime import datetime, timedelta
    monthly_stats = []
    for i in range(5, -1, -1):
        d = datetime.utcnow() - timedelta(days=30 * i)
        users_count = User.query.filter(
            func.month(User.created_at) == d.month,
            func.year(User.created_at) == d.year
        ).count()
        jobs_count = Job.query.filter(
            func.month(Job.created_at) == d.month,
            func.year(Job.created_at) == d.year
        ).count()
        monthly_stats.append({
            'month': d.strftime('%b'),
            'users': users_count,
            'jobs': jobs_count
        })

    return render_template('admin/dashboard.html',
        total_users=total_users,
        total_freelancers=total_freelancers,
        total_clients=total_clients,
        total_jobs=total_jobs,
        open_jobs=open_jobs,
        completed_jobs=completed_jobs,
        total_revenue=float(total_revenue),
        total_payments=float(total_payments),
        recent_users=recent_users,
        recent_jobs=recent_jobs,
        monthly_stats=monthly_stats
    )


@admin_bp.route('/users')
@login_required
@admin_required
def manage_users():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('q', '').strip()
    role_filter = request.args.get('role', '')

    query = User.query
    if search:
        from sqlalchemy import or_
        query = query.filter(or_(
            User.username.ilike(f'%{search}%'),
            User.email.ilike(f'%{search}%'),
            User.full_name.ilike(f'%{search}%')
        ))
    if role_filter:
        query = query.filter_by(role=role_filter)

    users = query.order_by(User.created_at.desc()).paginate(page=page, per_page=15)
    return render_template('admin/users.html', users=users, search=search, role_filter=role_filter)


@admin_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot deactivate admin accounts.', 'error')
        return redirect(url_for('admin.manage_users'))
    user.is_active = not user.is_active
    db.session.commit()
    status = 'activated' if user.is_active else 'suspended'
    flash(f'User {user.username} has been {status}.', 'success')
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete admin accounts.', 'error')
        return redirect(url_for('admin.manage_users'))
    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.username} deleted.', 'success')
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/jobs')
@login_required
@admin_required
def manage_jobs():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('q', '').strip()
    status_filter = request.args.get('status', '')

    query = Job.query
    if search:
        from sqlalchemy import or_
        query = query.filter(or_(
            Job.title.ilike(f'%{search}%'),
            Job.description.ilike(f'%{search}%')
        ))
    if status_filter:
        query = query.filter_by(status=status_filter)

    jobs = query.order_by(Job.created_at.desc()).paginate(page=page, per_page=15)
    return render_template('admin/jobs.html', jobs=jobs, search=search, status_filter=status_filter)


@admin_bp.route('/jobs/<int:job_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_job(job_id):
    job = Job.query.get_or_404(job_id)
    db.session.delete(job)
    db.session.commit()
    flash('Job deleted.', 'success')
    return redirect(url_for('admin.manage_jobs'))


@admin_bp.route('/payments')
@login_required
@admin_required
def payments():
    page = request.args.get('page', 1, type=int)
    payments = Payment.query.order_by(Payment.created_at.desc()).paginate(page=page, per_page=15)
    return render_template('admin/payments.html', payments=payments)


@admin_bp.route('/stats')
@login_required
@admin_required
def stats():
    # Category breakdown
    category_stats = db.session.query(
        Job.category, func.count(Job.id)
    ).group_by(Job.category).all()

    return render_template('admin/stats.html', category_stats=category_stats)
