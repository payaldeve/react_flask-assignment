from flask import Blueprint, request, jsonify
from models import Task, Comment
from app import db

comments_bp = Blueprint('comments', __name__)


@comments_bp.route('/<int:task_id>/comments', methods=['GET'])
def list_comments(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify([c.to_dict() for c in task.comments])


@comments_bp.route('/<int:task_id>/comments', methods=['POST'])
def add_comment(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json() or {}
    content = data.get('content')
    if not content:
        return jsonify({'error': 'content is required'}), 400
    author = data.get('author')
    comment = Comment(task_id=task.id, content=content, author=author)
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment.to_dict()), 201


@comments_bp.route('/<int:task_id>/comments/<int:comment_id>', methods=['PUT'])
def edit_comment(task_id, comment_id):
    Task.query.get_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first_or_404()
    data = request.get_json() or {}
    content = data.get('content')
    if not content:
        return jsonify({'error': 'content is required'}), 400
    comment.content = content
    comment.author = data.get('author', comment.author)
    db.session.commit()
    return jsonify(comment.to_dict())


@comments_bp.route('/<int:task_id>/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(task_id, comment_id):
    Task.query.get_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first_or_404()
    db.session.delete(comment)
    db.session.commit()
    return '', 204
