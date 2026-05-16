"""
API routes for AJAX calls: notifications, search suggestions
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from extensions import db
from models import Notification, Job, User, Skill

api_bp = Blueprint('api', __name__)


@api_bp.route('/notifications')
@login_required
def get_notifications():
    notifs = Notification.query.filter_by(user_id=current_user.id, is_read=False)\
        .order_by(Notification.created_at.desc()).limit(10).all()
    return jsonify([{
        'id': n.id,
        'title': n.title,
        'message': n.message,
        'type': n.type,
        'link': n.link,
        'created_at': n.created_at.strftime('%b %d, %H:%M')
    } for n in notifs])


@api_bp.route('/notifications/mark-read', methods=['POST'])
@login_required
def mark_notifications_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    return jsonify({'status': 'ok'})


@api_bp.route('/search/jobs')
def search_jobs():
    q = request.args.get('q', '').strip()
    if len(q) < 2:
        return jsonify([])
    jobs = Job.query.filter(
        Job.title.ilike(f'%{q}%'),
        Job.status == 'open'
    ).limit(5).all()
    return jsonify([{'id': j.id, 'title': j.title, 'category': j.category} for j in jobs])


@api_bp.route('/search/freelancers')
def search_freelancers():
    q = request.args.get('q', '').strip()
    if len(q) < 2:
        return jsonify([])
    from sqlalchemy import or_
    users = User.query.filter(
        or_(User.full_name.ilike(f'%{q}%'), User.username.ilike(f'%{q}%')),
        User.role == 'freelancer',
        User.is_active == True
    ).limit(5).all()
    return jsonify([{
        'id': u.id,
        'name': u.full_name,
        'username': u.username,
        'rate': float(u.hourly_rate or 0)
    } for u in users])


@api_bp.route('/skills')
def get_skills():
    skills = Skill.query.order_by(Skill.name).all()
    return jsonify([{'id': s.id, 'name': s.name, 'category': s.category} for s in skills])
