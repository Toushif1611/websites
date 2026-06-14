#app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from itsdangerous import URLSafeTimedSerializer
from authlib.integrations.flask_client import OAuth

#create database object globaly
db = SQLAlchemy()
mail = Mail()
oauth = OAuth()
serializer = URLSafeTimedSerializer('your_secret_key')  # Use the same secret key

#create the app factory function
def create_app():
    #create the Flask app
    app = Flask(__name__)

    #configure the app
    app.config['SECRET_KEY'] = 'your_secret_key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///study.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # Example, change as needed
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = 'your_email@gmail.com'  # Replace with actual
    app.config['MAIL_PASSWORD'] = 'your_password'  # Replace with actual
    app.config['MAIL_DEFAULT_SENDER'] = 'your_email@gmail.com'
    app.config['GOOGLE_CLIENT_ID'] = 'your_google_client_id'  # Replace with actual
    app.config['GOOGLE_CLIENT_SECRET'] = 'your_google_client_secret'  # Replace with actual

    #initialize the database with the app
    db.init_app(app)
    mail.init_app(app)
    oauth.init_app(app)

    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        server_metadata_url='https://accounts.google.com/.well-known/openid_configuration',
        client_kwargs={'scope': 'openid email profile'}
    )

    #import the routes
    from app.routes.auth import auth_bp
    from app.routes.notes import notes_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(notes_bp)

    #create the database tables
    with app.app_context():
        db.create_all()
    return app

