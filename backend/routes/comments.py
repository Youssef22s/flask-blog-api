from flask import Blueprint, request, jsonify, current_app
import jwt
import mysql.connector
from db import get_db_connection

comments_bp = Blueprint('comments', __name__)

@comments_bp.route('/posts/<int:post_id>/comments', methods=['POST'])
def create_comment(post_id):
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return jsonify({'error': 'Token is missing! Please login.'}), 401

    try:
        token_string = auth_header.split()[1]
        data_token = jwt.decode(token_string, current_app.config['SECRET_KEY'], algorithms=["HS256"])
        user_id = data_token['user_id']
    except:
        return jsonify({'error': 'Token is invalid or expired!'}), 401

    data = request.get_json()
    if not data or not data.get('content'):
        return jsonify({'error': 'Comment content is required'}), 400

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT id FROM posts WHERE id = %s", (post_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Post not found'}), 404

        sql = "INSERT INTO comments (content, user_id, post_id) VALUES (%s, %s, %s)"
        val = (data['content'], user_id, post_id)
        
        cursor.execute(sql, val)
        db.commit()
        
        comment_id = cursor.lastrowid
        return jsonify({'message': 'Comment added successfully', 'id': comment_id}), 201

    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@comments_bp.route('/posts/<int:post_id>/comments', methods=['GET'])
def get_comments(post_id):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT id FROM posts WHERE id = %s", (post_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Post not found'}), 404

        cursor.execute("SELECT * FROM comments WHERE post_id = %s ORDER BY created_at DESC", (post_id,))
        comments = cursor.fetchall()
        
        return jsonify(comments), 200

    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()