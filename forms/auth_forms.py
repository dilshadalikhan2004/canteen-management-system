from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from models.user import User


class RegistrationForm(FlaskForm):
    """User registration form"""
    
    name = StringField('Full Name', 
                      validators=[DataRequired(), Length(min=2, max=100)])
    
    email = StringField('Email Address', 
                       validators=[DataRequired(), Email(), Length(max=120)])
    
    password = PasswordField('Password', 
                            validators=[DataRequired(), Length(min=6, max=50)])
    
    confirm_password = PasswordField('Confirm Password', 
                                    validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    
    role = SelectField('Register As', 
                      choices=[('user', 'Employee'), ('provider', 'Canteen Provider')],
                      validators=[DataRequired()])
    
    company_name = SelectField('Company', 
                              choices=[
                                  ('', 'Select Company'),
                                  ('Infosys', 'Infosys'),
                                  ('TCS', 'TCS'),
                                  ('Wipro', 'Wipro'),
                                  ('Accenture', 'Accenture'),
                                  ('IBM', 'IBM'),
                                  ('Microsoft', 'Microsoft'),
                                  ('Google', 'Google'),
                                  ('Amazon', 'Amazon')
                              ],
                              validators=[])
    
    location = SelectField('Office Location', 
                          choices=[
                              ('', 'Select Location'),
                              ('Bangalore - Electronic City', 'Bangalore - Electronic City'),
                              ('Bangalore - Whitefield', 'Bangalore - Whitefield'),
                              ('Hyderabad - HITEC City', 'Hyderabad - HITEC City'),
                              ('Chennai - OMR', 'Chennai - OMR'),
                              ('Pune - Hinjewadi', 'Pune - Hinjewadi'),
                              ('Mumbai - BKC', 'Mumbai - BKC'),
                              ('Delhi - Gurgaon', 'Delhi - Gurgaon'),
                              ('Noida - Sector 62', 'Noida - Sector 62')
                          ],
                          validators=[])
    
    submit = SubmitField('Register')
    
    def validate_email(self, email):
        """Check if email already exists"""
        user = User.query.filter_by(email=email.data.lower().strip()).first()
        if user:
            raise ValidationError('Email address already registered. Please use a different one.')
    
    def validate_company_name(self, company_name):
        """Check if company is selected"""
        if not company_name.data:
            raise ValidationError('Please select a company.')
    
    def validate_location(self, location):
        """Check if location is selected"""
        if not location.data:
            raise ValidationError('Please select an office location.')
    



class LoginForm(FlaskForm):
    """User login form"""
    
    email = StringField('Email Address', 
                       validators=[DataRequired(), Email()])
    
    password = PasswordField('Password', 
                            validators=[DataRequired()])
    
    submit = SubmitField('Login')