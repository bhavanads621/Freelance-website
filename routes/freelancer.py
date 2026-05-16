"""
Freelancer routes: dashboard, profile edit, apply for jobs, earnings
"""
import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models import User, Job, Application, Review, Payment, Skill, UserSkill, Portfolio, Notification

freelancer_bp = Blueprint('freelancer', __name__)


def freelancer_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'freelancer':
            flash('Access denied. Freelancer account required.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


@freelancer_bp.route('/dashboard')
@login_required
@freelancer_required
def dashboard():
    applications = Application.query.filter_by(freelancer_id=current_user.id)\
        .order_by(Application.created_at.desc()).limit(5).all()
    recent_jobs = Job.query.filter_by(status='open').order_by(Job.created_at.desc()).limit(5).all()
    reviews = Review.query.filter_by(reviewee_id=current_user.id)\
        .order_by(Review.created_at.desc()).limit(3).all()

    total_applications = Application.query.filter_by(freelancer_id=current_user.id).count()
    accepted = Application.query.filter_by(freelancer_id=current_user.id, status='accepted').count()
    earnings = current_user.total_earnings

    # Monthly earnings for chart (last 6 months)
    from sqlalchemy import extract, func
    from datetime import datetime, timedelta
    monthly_data = []
    for i in range(5, -1, -1):
        d = datetime.utcnow() - timedelta(days=30 * i)
        total = db.session.query(func.sum(Payment.amount)).filter(
            Payment.freelancer_id == current_user.id,
            Payment.status == 'completed',
            extract('month', Payment.created_at) == d.month,
            extract('year', Payment.created_at) == d.year
        ).scalar() or 0
        monthly_data.append({'month': d.strftime('%b'), 'amount': float(total)})

    return render_template('freelancer/dashboard.html',
        applications=applications,
        recent_jobs=recent_jobs,
        reviews=reviews,
        total_applications=total_applications,
        accepted=accepted,
        earnings=earnings,
        monthly_data=monthly_data
    )


@freelancer_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
@freelancer_required
def edit_profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name', '').strip()
        current_user.bio = request.form.get('bio', '').strip()
        current_user.location = request.form.get('location', '').strip()
        current_user.hourly_rate = request.form.get('hourly_rate', 0) or 0

        # Handle profile image upload
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename:
                ext = file.filename.rsplit('.', 1)[-1].lower()
                if ext in current_app.config['ALLOWED_IMAGE_EXTENSIONS']:
                    filename = secure_filename(f"avatar_{current_user.id}.{ext}")
                    path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'avatars', filename)
                    file.save(path)
                    current_user.profile_image = f'uploads/avatars/{filename}'

        # Update skills
        skill_ids = request.form.getlist('skills')
        UserSkill.query.filter_by(user_id=current_user.id).delete()
        for sid in skill_ids:
            skill = Skill.query.get(int(sid))
            if skill:
                db.session.add(UserSkill(user_id=current_user.id, skill_id=skill.id))

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('freelancer.edit_profile'))

    all_skills = Skill.query.order_by(Skill.category, Skill.name).all()
    user_skill_ids = [us.skill_id for us in current_user.skills]
    return render_template('freelancer/edit_profile.html',
        all_skills=all_skills, user_skill_ids=user_skill_ids)


@freelancer_bp.route('/portfolio/add', methods=['GET', 'POST'])
@login_required
@freelancer_required
def add_portfolio():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        project_url = request.form.get('project_url', '').strip()
        technologies = request.form.get('technologies', '').strip()

        if not title:
            flash('Title is required.', 'error')
            return redirect(url_for('freelancer.add_portfolio'))

        item = Portfolio(
            user_id=current_user.id,
            title=title,
            description=description,
            project_url=project_url,
            technologies=technologies
        )

        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                ext = file.filename.rsplit('.', 1)[-1].lower()
                if ext in current_app.config['ALLOWED_IMAGE_EXTENSIONS']:
                    filename = secure_filename(f"portfolio_{current_user.id}_{len(current_user.portfolio)+1}.{ext}")
                    path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'portfolio', filename)
                    file.save(path)
                    item.image = f'uploads/portfolio/{filename}'

        db.session.add(item)
        db.session.commit()
        flash('Portfolio item added!', 'success')
        return redirect(url_for('freelancer.edit_profile'))

    return render_template('freelancer/add_portfolio.html')


@freelancer_bp.route('/portfolio/delete/<int:item_id>', methods=['POST'])
@login_required
@freelancer_required
def delete_portfolio(item_id):
    item = Portfolio.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash('Portfolio item removed.', 'info')
    return redirect(url_for('freelancer.edit_profile'))


@freelancer_bp.route('/apply/<int:job_id>', methods=['GET', 'POST'])
@login_required
@freelancer_required
def apply_job(job_id):
    job = Job.query.get_or_404(job_id)
    if job.status != 'open':
        flash('This job is no longer accepting applications.', 'error')
        return redirect(url_for('main.job_detail', job_id=job_id))

    existing = Application.query.filter_by(job_id=job_id, freelancer_id=current_user.id).first()
    if existing:
        flash('You have already applied for this job.', 'warning')
        return redirect(url_for('main.job_detail', job_id=job_id))

    if request.method == 'POST':
        cover_letter = request.form.get('cover_letter', '').strip()
        proposed_rate = request.form.get('proposed_rate', type=float)
        estimated_days = request.form.get('estimated_days', type=int)

        if not cover_letter:
            flash('Cover letter is required.', 'error')
            return render_template('freelancer/apply.html', job=job)

        app_obj = Application(
            job_id=job_id,
            freelancer_id=current_user.id,
            cover_letter=cover_letter,
            proposed_rate=proposed_rate,
            estimated_days=estimated_days
        )
        db.session.add(app_obj)

        # Notify client
        notif = Notification(
            user_id=job.client_id,
            title='New Application Received',
            message=f'{current_user.full_name} applied for "{job.title}"',
            type='info',
            link=url_for('client.view_applications', job_id=job_id)
        )
        db.session.add(notif)
        db.session.commit()

        flash('Application submitted successfully!', 'success')
        return redirect(url_for('freelancer.my_applications'))

    return render_template('freelancer/apply.html', job=job)


@freelancer_bp.route('/applications')
@login_required
@freelancer_required
def my_applications():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    query = Application.query.filter_by(freelancer_id=current_user.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    applications = query.order_by(Application.created_at.desc()).paginate(page=page, per_page=10)
    return render_template('freelancer/applications.html', applications=applications, status_filter=status_filter)


@freelancer_bp.route('/earnings')
@login_required
@freelancer_required
def earnings():
    payments = Payment.query.filter_by(freelancer_id=current_user.id)\
        .order_by(Payment.created_at.desc()).all()
    total = sum(float(p.amount) for p in payments if p.status == 'completed')
    pending = sum(float(p.amount) for p in payments if p.status == 'pending')
    return render_template('freelancer/earnings.html', payments=payments, total=total, pending=pending)
