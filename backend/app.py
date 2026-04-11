from flask import Flask
from flask_cors import CORS 

from routes.auth import auth_bp
from routes.posts import posts_bp
from routes.comments import comments_bp

def create_app():

    app = Flask(__name__)
    CORS(app)
    app.config['SECRET_KEY'] = 'my_secret_key'

    app.register_blueprint(auth_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(comments_bp)

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)