from flask import Blueprint, request, jsonify, current_app
import jwt
import mysql.connector
from db import get_db_connection

posts_bp = Blueprint('posts', __name__)

@posts_bp.route('/posts', methods=['POST'])
def create_post():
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
    
    required_fields = ['title', 'content']
    missing = [field for field in required_fields if not data.get(field)]
    if missing:
        return jsonify({'error': f"Missing fields: {', '.join(missing)}"}), 400

    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        sql = "INSERT INTO posts (title, content, user_id) VALUES (%s, %s, %s)"
        val = (data['title'], data['content'], user_id)
        
        cursor.execute(sql, val)
        db.commit()
        
        post_id = cursor.lastrowid
        return jsonify({'message': 'Post created successfully', 'id': post_id}), 201

    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@posts_bp.route('/posts', methods=['GET'])
def get_all_posts():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        offset = (page - 1) * limit

        db = get_db_connection()
        cursor = db.cursor(dictionary=True) 
        
        query = "SELECT * FROM posts ORDER BY id DESC LIMIT %s OFFSET %s"
        cursor.execute(query, (limit, offset))
        
        posts = cursor.fetchall()
        return jsonify(posts), 200
        
    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except ValueError:
        return jsonify({'error': "Invalid page or limit parameters"}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@posts_bp.route('/posts/<int:id>', methods=['GET'])
def get_single_post(id):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM posts WHERE id = %s", (id,))
        post = cursor.fetchone()
        
        if not post:
            return jsonify({'error': 'Post not found'}), 404
            
        return jsonify(post), 200
    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@posts_bp.route('/posts/<int:id>', methods=['PUT'])
def update_post(id):
    data = request.get_json()
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        cursor.execute("SELECT id FROM posts WHERE id = %s", (id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Post not found'}), 404
            
        sql = "UPDATE posts SET title = %s, content = %s WHERE id = %s"
        val = (data.get('title'), data.get('content'), id)
        
        cursor.execute(sql, val)
        db.commit()
        
        return jsonify({'message': 'Post updated successfully'}), 200
    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@posts_bp.route('/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        cursor.execute("SELECT id FROM posts WHERE id = %s", (id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Post not found'}), 404

        cursor.execute("DELETE FROM posts WHERE id = %s", (id,))
        db.commit()
        
        return jsonify({'message': 'Post deleted successfully'}), 200
    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()