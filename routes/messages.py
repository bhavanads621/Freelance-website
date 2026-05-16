"""
Messaging routes: inbox, conversation, send message
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import or_, and_
from extensions import db
from models import User, Message, Notification

messages_bp = Blueprint('messages', __name__)


@messages_bp.route('/')
@login_required
def inbox():
    # Get all unique conversations
    sent_to = db.session.query(Message.receiver_id).filter_by(sender_id=current_user.id)
    received_from = db.session.query(Message.sender_id).filter_by(receiver_id=current_user.id)

    contact_ids = set()
    for row in sent_to:
        contact_ids.add(row[0])
    for row in received_from:
        contact_ids.add(row[0])

    contacts = []
    for uid in contact_ids:
        user = User.query.get(uid)
        if user:
            last_msg = Message.query.filter(
                or_(
                    and_(Message.sender_id == current_user.id, Message.receiver_id == uid),
                    and_(Message.sender_id == uid, Message.receiver_id == current_user.id)
                )
            ).order_by(Message.created_at.desc()).first()
            unread = Message.query.filter_by(
                sender_id=uid, receiver_id=current_user.id, is_read=False
            ).count()
            contacts.append({'user': user, 'last_message': last_msg, 'unread': unread})

    contacts.sort(key=lambda x: x['last_message'].created_at if x['last_message'] else 0, reverse=True)
    return render_template('messages/inbox.html', contacts=contacts)


@messages_bp.route('/conversation/<int:user_id>', methods=['GET', 'POST'])
@login_required
def conversation(user_id):
    other_user = User.query.get_or_404(user_id)

    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        if content:
            msg = Message(
                sender_id=current_user.id,
                receiver_id=user_id,
                content=content
            )
            db.session.add(msg)

            notif = Notification(
                user_id=user_id,
                title='New Message',
                message=f'{current_user.full_name} sent you a message.',
                type='info',
                link=url_for('messages.conversation', user_id=current_user.id)
            )
            db.session.add(notif)
            db.session.commit()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({
                    'id': msg.id,
                    'content': msg.content,
                    'created_at': msg.created_at.strftime('%H:%M'),
                    'sender_id': msg.sender_id
                })

        return redirect(url_for('messages.conversation', user_id=user_id))

    # Mark messages as read
    Message.query.filter_by(
        sender_id=user_id, receiver_id=current_user.id, is_read=False
    ).update({'is_read': True})
    db.session.commit()

    messages_list = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user.id, Message.receiver_id == user_id),
            and_(Message.sender_id == user_id, Message.receiver_id == current_user.id)
        )
    ).order_by(Message.created_at.asc()).all()

    return render_template('messages/conversation.html',
        other_user=other_user, messages=messages_list)


@messages_bp.route('/poll/<int:user_id>')
@login_required
def poll_messages(user_id):
    """AJAX endpoint to poll for new messages"""
    last_id = request.args.get('last_id', 0, type=int)
    new_messages = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user.id, Message.receiver_id == user_id),
            and_(Message.sender_id == user_id, Message.receiver_id == current_user.id)
        ),
        Message.id > last_id
    ).order_by(Message.created_at.asc()).all()

    # Mark as read
    Message.query.filter(
        Message.sender_id == user_id,
        Message.receiver_id == current_user.id,
        Message.id > last_id,
        Message.is_read == False
    ).update({'is_read': True})
    db.session.commit()

    return jsonify([{
        'id': m.id,
        'content': m.content,
        'sender_id': m.sender_id,
        'created_at': m.created_at.strftime('%H:%M')
    } for m in new_messages])
