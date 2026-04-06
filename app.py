from flask import Flask, request, jsonify
import mysql.connector
import bcrypt
import jwt

app = Flask(__name__)

app.config['SECRET_KEY'] = 'my_secret_key'

def get_db_connection():
    return mysql.connector.connect(
        unix_socket="/Applications/XAMPP/xamppfiles/var/mysql/mysql.sock",
        user="root",
        password="",
        database="blog_db"
    )

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password are required'}), 400

    username = data['username']
    password = data['password']

    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        sql = "INSERT INTO users (username, password) VALUES (%s, %s)"
        val = (username, hashed_password)
        
        cursor.execute(sql, val)
        db.commit()
        
        return jsonify({'message': 'User registered successfully!'}), 201

    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error (maybe username exists): {err}"}), 409
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password are required'}), 400

    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE username = %s", (data['username'],))
        user = cursor.fetchone()
        
        if user and bcrypt.checkpw(data['password'].encode('utf-8'), user['password'].encode('utf-8')):

            token = jwt.encode({'user_id': user['id']}, app.config['SECRET_KEY'], algorithm="HS256")
            return jsonify({'token': token}), 200
            
        return jsonify({'error': 'Invalid username or password'}), 401

    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@app.route('/posts', methods=['POST'])
def create_post():
 
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return jsonify({'error': 'Token is missing! Please login.'}), 401

    try:
        token_string = auth_header.split()[1]
        data_token = jwt.decode(token_string, app.config['SECRET_KEY'], algorithms=["HS256"])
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

@app.route('/posts', methods=['GET'])
def get_all_posts():
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True) 
        cursor.execute("SELECT * FROM posts")
        posts = cursor.fetchall()
        return jsonify(posts), 200
    except mysql.connector.Error as err:
        return jsonify({'error': f"Database error: {err}"}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'db' in locals() and db.is_connected():
            db.close()

@app.route('/posts/<int:id>', methods=['GET'])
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

@app.route('/posts/<int:id>', methods=['PUT'])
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

@app.route('/posts/<int:id>', methods=['DELETE'])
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

def main():
    app.run(debug=True)

if __name__ == "__main__":
    main()
    