from flask_wtf import FlaskForm
from wtforms import IntegerField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired, NumberRange, Optional, Length


class OrderItemForm(FlaskForm):
    """Form for adding items to cart"""
    
    quantity = IntegerField('Quantity', 
                           validators=[DataRequired(), NumberRange(min=1, max=50, message='Quantity must be between 1 and 50')],
                           default=1)
    
    submit = SubmitField('Add to Cart')


class CheckoutForm(FlaskForm):
    """Form for order checkout"""
    
    notes = TextAreaField('Special Instructions (Optional)', 
                         validators=[Optional(), Length(max=500)])
    
    submit = SubmitField('Place Order')


class OrderStatusForm(FlaskForm):
    """Form for updating order status (provider)"""
    
    status = SelectField('Order Status',
                        choices=[
                            ('Pending', 'Pending'),
                            ('Preparing', 'Preparing'),
                            ('Ready', 'Ready for Pickup'),
                            ('Completed', 'Completed')
                        ],
                        validators=[DataRequired()])
    
    submit = SubmitField('Update Status')