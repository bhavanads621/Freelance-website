"""
Client routes: dashboard, post jobs, manage applications, hire, payments
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models import User, Job, Application, Review, Payment, Notification

client_bp = Blueprint('client', __name__)


def client_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'client':
            flash('Access denied. Client account required.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


@client_bp.route('/dashboard')
@login_required
@client_required
def dashboard():
    jobs = Job.query.filter_by(client_id=current_user.id)\
        .order_by(Job.created_at.desc()).limit(5).all()
    total_jobs = Job.query.filter_by(client_id=current_user.id).count()
    open_jobs = Job.query.filter_by(client_id=current_user.id, status='open').count()
    completed_jobs = Job.query.filter_by(client_id=current_user.id, status='completed').count()

    # Total spent
    from sqlalchemy import func
    total_spent = db.session.query(func.sum(Payment.amount)).filter(
        Payment.client_id == current_user.id,
        Payment.status == 'completed'
    ).scalar() or 0

    # Recent applications across all client jobs
    recent_apps = db.session.query(Application).join(Job).filter(
        Job.client_id == current_user.id
    ).order_by(Application.created_at.desc()).limit(5).all()

    return render_template('client/dashboard.html',
        jobs=jobs,
        total_jobs=total_jobs,
        open_jobs=open_jobs,
        completed_jobs=completed_jobs,
        total_spent=float(total_spent),
        recent_apps=recent_apps
    )


@client_bp.route('/jobs/post', methods=['GET', 'POST'])
@login_required
@client_required
def post_job():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '').strip()
        budget_min = request.form.get('budget_min', type=float)
        budget_max = request.form.get('budget_max', type=float)
        budget_type = request.form.get('budget_type', 'fixed')
        skills_required = request.form.get('skills_required', '').strip()
        deadline = request.form.get('deadline') or None

        if not title or not description:
            flash('Title and description are required.', 'error')
            return render_template('client/post_job.html', form_data=request.form)

        job = Job(
            client_id=current_user.id,
            title=title,
            description=description,
            category=category,
            budget_min=budget_min,
            budget_max=budget_max,
            budget_type=budget_type,
            skills_required=skills_required,
            deadline=deadline
        )
        db.session.add(job)
        db.session.commit()
        flash('Job posted successfully!', 'success')
        return redirect(url_for('client.my_jobs'))

    return render_template('client/post_job.html', form_data={})


@client_bp.route('/jobs')
@login_required
@client_required
def my_jobs():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    query = Job.query.filter_by(client_id=current_user.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    jobs = query.order_by(Job.created_at.desc()).paginate(page=page, per_page=10)
    return render_template('client/my_jobs.html', jobs=jobs, status_filter=status_filter)


@client_bp.route('/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@login_required
@client_required
def edit_job(job_id):
    job = Job.query.filter_by(id=job_id, client_id=current_user.id).first_or_404()

    if request.method == 'POST':
        job.title = request.form.get('title', '').strip()
        job.description = request.form.get('description', '').strip()
        job.category = request.form.get('category', '').strip()
        job.budget_min = request.form.get('budget_min', type=float)
        job.budget_max = request.form.get('budget_max', type=float)
        job.budget_type = request.form.get('budget_type', 'fixed')
        job.skills_required = request.form.get('skills_required', '').strip()
        job.deadline = request.form.get('deadline') or None
        db.session.commit()
        flash('Job updated!', 'success')
        return redirect(url_for('client.my_jobs'))

    return render_template('client/edit_job.html', job=job)


@client_bp.route('/jobs/<int:job_id>/delete', methods=['POST'])
@login_required
@client_required
def delete_job(job_id):
    job = Job.query.filter_by(id=job_id, client_id=current_user.id).first_or_404()
    db.session.delete(job)
    db.session.commit()
    flash('Job deleted.', 'info')
    return redirect(url_for('client.my_jobs'))


@client_bp.route('/jobs/<int:job_id>/applications')
@login_required
@client_required
def view_applications(job_id):
    job = Job.query.filter_by(id=job_id, client_id=current_user.id).first_or_404()
    applications = Application.query.filter_by(job_id=job_id)\
        .order_by(Application.created_at.desc()).all()
    return render_template('client/applications.html', job=job, applications=applications)


@client_bp.route('/applications/<int:app_id>/accept', methods=['POST'])
@login_required
@client_required
def accept_application(app_id):
    application = Application.query.get_or_404(app_id)
    job = Job.query.filter_by(id=application.job_id, client_id=current_user.id).first_or_404()

    application.status = 'accepted'
    job.status = 'in_progress'

    # Reject other applications
    Application.query.filter(
        Application.job_id == job.id,
        Application.id != app_id
    ).update({'status': 'rejected'})

    # Notify freelancer
    notif = Notification(
        user_id=application.freelancer_id,
        title='Application Accepted!',
        message=f'Your application for "{job.title}" has been accepted!',
        type='success',
        link=url_for('freelancer.my_applications')
    )
    db.session.add(notif)
    db.session.commit()
    flash('Application accepted! Job is now in progress.', 'success')
    return redirect(url_for('client.view_applications', job_id=job.id))


@client_bp.route('/applications/<int:app_id>/reject', methods=['POST'])
@login_required
@client_required
def reject_application(app_id):
    application = Application.query.get_or_404(app_id)
    Job.query.filter_by(id=application.job_id, client_id=current_user.id).first_or_404()
    application.status = 'rejected'

    notif = Notification(
        user_id=application.freelancer_id,
        title='Application Update',
        message=f'Your application for "{application.job.title}" was not selected.',
        type='info',
        link=url_for('freelancer.my_applications')
    )
    db.session.add(notif)
    db.session.commit()
    flash('Application rejected.', 'info')
    return redirect(url_for('client.view_applications', job_id=application.job_id))


@client_bp.route('/jobs/<int:job_id>/complete', methods=['POST'])
@login_required
@client_required
def complete_job(job_id):
    job = Job.query.filter_by(id=job_id, client_id=current_user.id).first_or_404()
    job.status = 'completed'

    # Find accepted freelancer
    accepted_app = Application.query.filter_by(job_id=job_id, status='accepted').first()
    if accepted_app:
        amount = float(accepted_app.proposed_rate or job.budget_max or 0)
        fee = round(amount * 0.10, 2)
        payment = Payment(
            job_id=job_id,
            client_id=current_user.id,
            freelancer_id=accepted_app.freelancer_id,
            amount=amount,
            platform_fee=fee,
            status='completed',
            transaction_id=f'TXN{job_id}{accepted_app.freelancer_id}'
        )
        db.session.add(payment)

        notif = Notification(
            user_id=accepted_app.freelancer_id,
            title='Project Completed',
            message=f'"{job.title}" has been marked as completed. Payment processed!',
            type='success',
            link=url_for('freelancer.earnings')
        )
        db.session.add(notif)

    db.session.commit()
    flash('Project marked as completed!', 'success')
    return redirect(url_for('client.my_jobs'))


@client_bp.route('/review/<int:freelancer_id>/<int:job_id>', methods=['GET', 'POST'])
@login_required
@client_required
def give_review(freelancer_id, job_id):
    freelancer = User.query.filter_by(id=freelancer_id, role='freelancer').first_or_404()
    job = Job.query.filter_by(id=job_id, client_id=current_user.id).first_or_404()

    existing = Review.query.filter_by(
        reviewer_id=current_user.id, reviewee_id=freelancer_id, job_id=job_id
    ).first()
    if existing:
        flash('You have already reviewed this freelancer for this job.', 'warning')
        return redirect(url_for('client.my_jobs'))

    if request.method == 'POST':
        rating = request.form.get('rating', type=int)
        comment = request.form.get('comment', '').strip()

        if not rating or rating < 1 or rating > 5:
            flash('Please select a rating between 1 and 5.', 'error')
            return render_template('client/review.html', freelancer=freelancer, job=job)

        review = Review(
            reviewer_id=current_user.id,
            reviewee_id=freelancer_id,
            job_id=job_id,
            rating=rating,
            comment=comment
        )
        db.session.add(review)

        notif = Notification(
            user_id=freelancer_id,
            title='New Review Received',
            message=f'{current_user.full_name} left you a {rating}-star review!',
            type='success',
            link=url_for('main.profile', username=freelancer.username)
        )
        db.session.add(notif)
        db.session.commit()
        flash('Review submitted!', 'success')
        return redirect(url_for('client.my_jobs'))

    return render_template('client/review.html', freelancer=freelancer, job=job)


@client_bp.route('/payments')
@login_required
@client_required
def payment_history():
    payments = Payment.query.filter_by(client_id=current_user.id)\
        .order_by(Payment.created_at.desc()).all()
    total_spent = sum(float(p.amount) for p in payments if p.status == 'completed')
    return render_template('client/payments.html', payments=payments, total_spent=total_spent)
