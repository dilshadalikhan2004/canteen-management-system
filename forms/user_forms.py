from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired

class ProfileUpdateForm(FlaskForm):
    """Form for updating user profile (company and location)"""
    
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
                              validators=[DataRequired()])
    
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
                          validators=[DataRequired()])
    
    submit = SubmitField('Update Profile')