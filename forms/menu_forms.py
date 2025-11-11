from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, FloatField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, ValidationError


class MenuItemForm(FlaskForm):
    """Form for adding/editing menu items"""
    
    name = StringField('Item Name', 
                      validators=[DataRequired(), Length(min=2, max=100)])
    
    category = SelectField('Category', 
                          choices=[
                              ('Breakfast', 'Breakfast'),
                              ('Lunch', 'Lunch'),
                              ('Snacks', 'Snacks'),
                              ('Beverages', 'Beverages'),
                              ('Desserts', 'Desserts')
                          ],
                          validators=[DataRequired()])
    
    price = FloatField('Price (₹)', 
                      validators=[DataRequired(), NumberRange(min=0.01, message='Price must be greater than 0')])
    
    description = TextAreaField('Description', 
                               validators=[Length(max=500)])
    
    availability_status = BooleanField('Available for Order', default=True)
    
    submit = SubmitField('Save Item')
    
    def validate_price(self, price):
        """Validate price is positive"""
        if price.data <= 0:
            raise ValidationError('Price must be greater than zero.')