from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from models import db
from models.user import User
from forms.auth_forms import RegistrationForm, LoginForm
from utils.decorators import anonymous_required

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['GET', 'POST'])
@anonymous_required
def register():
    """User registration route"""
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Create new user with selected company and location
        company_name = form.company_name.data if form.company_name.data else None
        location = form.location.data if form.location.data else None
        
        # Get coordinates from form (optional)
        latitude = request.form.get('latitude', type=float)
        longitude = request.form.get('longitude', type=float)
        
        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            role=form.role.data,
            company_name=company_name,
            location=location,
            latitude=latitude,
            longitude=longitude
        )
        user.set_password(form.password.data)
        
        try:
            db.session.add(user)
            db.session.commit()
            
            flash(f'Account created successfully! Welcome, {user.name}!', 'success')
            
            # Log the user in automatically
            login_user(user)
            
            # Redirect based on role
            if user.role == 'user':
                return redirect(url_for('user.dashboard'))
            elif user.role == 'provider':
                return redirect(url_for('provider.dashboard'))
            else:
                return redirect(url_for('admin.dashboard'))
                
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'danger')
            print(f"Registration error: {e}")
    else:
        # Debug form errors
        if form.errors:
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"{field}: {error}", 'danger')
    
    return render_template('auth/register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
@anonymous_required
def login():
    """User login route"""
    form = LoginForm()
    
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        password = form.password.data
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact admin.', 'danger')
                return redirect(url_for('auth.login'))
            
            # Log the user in
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Handle next parameter for redirect after login
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            
            # Redirect based on role
            if user.role == 'user':
                return redirect(url_for('user.dashboard'))
            elif user.role == 'provider':
                return redirect(url_for('provider.dashboard'))
            else:
                return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')
    
    return render_template('auth/login.html', form=form)


@auth_bp.route('/logout')
def logout():
    """User logout route"""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))