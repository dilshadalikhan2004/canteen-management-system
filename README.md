# Canteen Management System

A Flask-based canteen management system with company-based isolation, allowing employees to order food from their company's canteen providers.

## Features

- **Multi-role System**: Admin, Provider, and Employee roles
- **Company Isolation**: Users only see data from their own company
- **Location-based Matching**: Employees see providers from their office location
- **Order Management**: Complete order lifecycle from cart to delivery
- **Menu Management**: Providers can manage their menu items
- **Admin Dashboard**: Company-specific analytics and user management
- **Responsive Design**: Mobile-friendly interface

## Project Structure

```
canteen--MS-main/
├── app.py                 # Application factory
├── run.py                 # Production entry point
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore rules
├── README.md             # Project documentation
├── forms/                # WTForms form definitions
│   ├── auth_forms.py     # Authentication forms
│   ├── menu_forms.py     # Menu management forms
│   ├── order_forms.py    # Order forms
│   └── user_forms.py     # User profile forms
├── models/               # SQLAlchemy models
│   ├── user.py           # User model
│   ├── menu_item.py      # Menu item model
│   ├── order.py          # Order model
│   ├── order_detail.py   # Order detail model
│   ├── company.py        # Company model
│   └── provider_mapping.py # Provider mapping model
├── routes/               # Flask blueprints
│   ├── auth.py           # Authentication routes
│   ├── user.py           # Employee routes
│   ├── provider.py       # Provider routes
│   └── admin.py          # Admin routes
├── templates/            # Jinja2 templates
│   ├── base.html         # Base template
│   ├── index.html        # Landing page
│   ├── auth/             # Authentication templates
│   ├── user/             # Employee templates
│   ├── provider/         # Provider templates
│   ├── admin/            # Admin templates
│   └── errors/           # Error pages
├── static/               # Static assets
│   ├── css/              # Stylesheets
│   └── js/               # JavaScript files
├── utils/                # Utility functions
│   ├── decorators.py     # Custom decorators
│   └── helpers.py        # Helper functions
├── scripts/              # Utility scripts
│   └── init_db.py        # Database initialization
└── instance/             # Instance folder (SQLite database)
    └── canteen.db        # SQLite database file
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd canteen--MS-main
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database**:
   ```bash
   python scripts/init_db.py
   ```

5. **Run the application**:
   ```bash
   # Development
   python run.py
   
   # Or using Flask CLI
   flask run
   ```

6. **Access the application**:
   Open your browser and go to `http://localhost:5000`

## Usage

### User Roles

1. **Admin**:
   - Manage users within their company
   - View company-specific analytics
   - Generate reports

2. **Provider**:
   - Manage menu items
   - Process orders
   - View order analytics

3. **Employee**:
   - Browse company canteen menu
   - Place orders
   - Track order status
   - Update profile settings

### Registration

1. Visit the registration page
2. Select your role (Admin, Provider, or Employee)
3. Fill in required details including company and location
4. Submit the form to create your account

### Company Isolation

The system ensures complete data isolation between companies:
- Employees only see menu items from their company's providers
- Providers only manage orders from their company's employees
- Admins only access data from their own company

## Configuration

The application supports multiple environments through `config.py`:

- **Development**: Debug mode enabled, SQLite database
- **Production**: Optimized for deployment
- **Testing**: Isolated testing environment

Set the `FLASK_ENV` environment variable to switch between configurations.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.