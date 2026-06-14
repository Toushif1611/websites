# app/routes/auth.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app import db, mail, serializer, oauth
from app.models import User
from flask_mail import Message
import threading

# Create a Blueprint for authentication routes
auth_bp = Blueprint('auth', __name__)

def send_verification_email(user_email, token):
    verify_url = url_for('auth.verify_email', token=token, _external=True)
    msg = Message('Verify Your Email', recipients=[user_email])
    msg.body = f'Please click the link to verify your email: {verify_url}'
    mail.send(msg)

@auth_bp.route('/')
def home():
    return render_template('home.html')

@auth_bp.route('/about')
def about():
    return render_template('about.html')
    
# Route for user login
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            if not user.email_verified:
                flash('Please verify your email before logging in.', 'warning')
                return redirect(url_for('auth.login'))
            session['username'] = username
            session['user_id'] = user.id
            flash('Login successful!', 'success')
            return redirect(url_for('notes.view_notes'))
        elif user is None:
            flash('Username does not exist. Please register first.', 'warning')
        else:
            flash('Invalid credentials. Please try again.', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('user_id', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))


# Route for user registration
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email_id = request.form.get('email_id')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not username or not email_id or not password:
            flash('Username, email, and password are required.', 'danger')
            return redirect(url_for('auth.register'))
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('auth.register'))
        
        existing_user = User.query.filter_by(username=username).first()
        existing_email = User.query.filter_by(email_id=email_id).first()
        if existing_user:
            flash('Username already exists. Please choose another.', 'danger')
            return redirect(url_for('auth.register'))
        if existing_email:
            flash('Email already registered. Please log in or use another email.', 'danger')
            return redirect(url_for('auth.register'))
        
        new_user = User(username=username, email_id=email_id, email_verified=False)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        token = serializer.dumps(email_id, salt='email-confirm')
        threading.Thread(target=send_verification_email, args=(email_id, token)).start()
        
        flash('Account created successfully! Please check your email to verify your account.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')

@auth_bp.route('/verify_email/<token>')
def verify_email(token):
    try:
        email = serializer.loads(token, salt='email-confirm', max_age=3600)
    except Exception:
        flash('Verification link is invalid or has expired.', 'danger')
        return redirect(url_for('auth.login'))

    user = User.query.filter_by(email_id=email).first()
    if user:
        user.email_verified = True
        db.session.commit()
        flash('Email verified successfully! Please log in.', 'success')
    else:
        flash('User not found.', 'danger')

    return redirect(url_for('auth.login'))

# Route for user logout
@auth_bp.route('/login/google')
def login_google():
    redirect_uri = url_for('auth.authorize_google', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)

@auth_bp.route('/authorize/google')
def authorize_google():
    token = oauth.google.authorize_access_token()
    user_info = oauth.google.parse_id_token(token)
    email = user_info['email']
    name = user_info.get('name', email.split('@')[0])

    user = User.query.filter_by(email_id=email).first()
    if not user:
        # Create new user with verified email
        user = User(username=name.replace(' ', '_'), email_id=email, email_verified=True)
        user.set_password('')  # No password for OAuth users
        db.session.add(user)
        db.session.commit()

    session['username'] = user.username
    session['user_id'] = user.id
    flash('Logged in with Google successfully!', 'success')
    return redirect(url_for('notes.view_notes'))

@auth_bp.route('/dashboard')
def dashboard():
    if 'username' not in session:
        flash('Please log in to access the dashboard.', 'warning')
        return redirect(url_for('auth.login'))
    
    return render_template('dashboard.html')

@auth_bp.route('/delete_account', methods=['GET', 'POST'])
def delete_account():
    if 'username' not in session:
        flash('Please log in to delete your account.', 'warning')
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user_id = session.get('user_id')
        user = User.query.get(user_id)
        
        # Verify username and password
        if not user:
            flash('User not found.', 'danger')
            return redirect(url_for('auth.delete_account'))
        
        if user.username != username:
            flash('Username does not match.', 'danger')
            return redirect(url_for('auth.delete_account'))
        
        if not user.check_password(password):
            flash('Password is incorrect.', 'danger')
            return redirect(url_for('auth.delete_account'))
        
        # Delete the account
        db.session.delete(user)
        db.session.commit()
        session.pop('username', None)
        session.pop('user_id', None)
        flash('Your account has been deleted successfully.', 'info')
        return redirect(url_for('auth.login'))
    
    return render_template('delete_account.html')
