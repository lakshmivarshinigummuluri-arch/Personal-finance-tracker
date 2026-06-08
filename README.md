# Personal Finance Tracker

A complete web-based personal finance management application built with Flask, MySQL, Bootstrap 5, and Chart.js.

## Features

### 1. **Authentication**
- User registration and login
- Secure password hashing
- Session management

### 2. **Dashboard**
- Real-time financial overview
- Key metrics: Total Income, Total Expenses, Current Balance
- Financial health score calculation
- Monthly budget tracking with progress bars
- Recent transactions overview
- Financial goals summary

### 3. **Income Management**
- Add/Edit/Delete income records
- Track multiple income sources
- Filter by date and source
- Income history with detailed view

### 4. **Expense Management**
- Add/Edit/Delete expense records
- 8 expense categories (Food, Travel, Shopping, Education, Bills, Medical, Entertainment, Others)
- Advanced filtering options
- Category-wise expense tracking

### 5. **Budget Tracker**
- Set monthly budgets by category
- Visual budget progress bars
- Budget alerts and warnings
- Compare actual spending vs planned budget
- Monthly summary with remaining budget calculation

### 6. **Goal Tracker**
- Create financial goals
- Track progress percentage
- Update goal amounts
- Mark goals as active, completed, or abandoned
- Set target dates for goals

### 7. **Reports & Analytics**
- Expense breakdown by category (Pie Chart)
- Monthly expense trends (Line Chart)
- Monthly financial summary (Bar Chart)
- Date range filtering
- Category-wise filtering

### 8. **Data Export**
- Export income data to CSV
- Export expense data to CSV
- Timestamped file names

### 9. **User Interface**
- Modern, responsive Bootstrap 5 design
- Interactive charts with Chart.js
- Professional color scheme
- Mobile-friendly layout
- Intuitive navigation

## Technology Stack

### Backend
- **Python 3.7+**
- **Flask 3.0.0** - Web framework
- **mysql-connector-python** - MySQL database connector
- **Werkzeug** - Security and utilities

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling
- **Bootstrap 5** - UI Framework
- **JavaScript** - Interactivity
- **Chart.js** - Data visualization

### Database
- **MySQL 8.0+** - Relational database
- **MySQL Workbench** - Database management tool

## Project Structure

```
PersonalFinanceTracker/
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── database.py                     # Database operations
├── requirements.txt                # Python dependencies
├── README.md                       # Documentation
│
├── database/
│   └── finance_tracker.sql         # Database schema & sample data
│
├── templates/
│   ├── base.html                   # Base template (navbar, footer)
│   ├── login.html                  # Login page
│   ├── register.html               # Registration page
│   ├── dashboard.html              # Dashboard with charts
│   ├── income.html                 # Income management
│   ├── expense.html                # Expense management
│   ├── budget.html                 # Budget tracking
│   └── goals.html                  # Goal tracker
│
└── static/
    ├── css/
    │   └── style.css               # Custom styles
    ├── js/
    │   └── dashboard.js            # JavaScript functions
    └── images/                     # Images folder
```

## Installation & Setup Guide

### Prerequisites
- **Python 3.7 or higher** - [Download](https://www.python.org/downloads/)
- **MySQL Server 8.0+** - [Download](https://dev.mysql.com/downloads/mysql/)
- **MySQL Workbench** (Optional) - [Download](https://dev.mysql.com/downloads/workbench/)
- **Git** (Optional) - For cloning the repository

### Step 1: Install Python Packages

```bash
# Navigate to project directory
cd FinanceTracker

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Create MySQL Database

```bash
# Open MySQL Command Line or MySQL Workbench
mysql -u root -p

# Create database and user (optional)
CREATE DATABASE finance_tracker;
CREATE USER 'finance_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON finance_tracker.* TO 'finance_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### Step 3: Import SQL Schema

**Using MySQL Workbench:**
1. Open MySQL Workbench
2. Go to File → Open SQL Script
3. Select `database/finance_tracker.sql`
4. Click Execute
5. Confirm database and tables are created

**Using MySQL Command Line:**
```bash
mysql -u root -p finance_tracker < database/finance_tracker.sql
```

### Step 4: Update Database Configuration

Edit `config.py` and update these lines:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',                    # Change if you created a different user
    'password': 'your_mysql_password', # Enter your MySQL password here
    'database': 'finance_tracker',
    'port': 3306
}
```

### Step 5: Run Flask Application

```bash
# Make sure virtual environment is activated
python app.py

# Server will start at http://localhost:5000
```

### Step 6: Access the Application

1. Open your web browser
2. Go to `http://localhost:5000`
3. You'll be redirected to the login page
4. Click "Register" to create a new account
5. Fill in the registration form:
   - First Name & Last Name (optional)
   - Username (minimum 3 characters)
   - Email
   - Password (minimum 6 characters)
6. Click "Create Account"
7. Log in with your credentials
8. You'll see the Dashboard with sample data

## Default Test Account

If you want to test with pre-loaded data:

**Database comes with sample users:**
- Username: `john_doe`
- Password: Check the password field (you'll need to set one)

**Sample Data Included:**
- Income records for different sources
- Expense records across all categories
- Monthly budgets set for each category
- Financial goals with progress tracking

## Features Usage Guide

### Dashboard
- View all financial metrics at a glance
- See expense breakdown in pie chart
- Track monthly trends with line chart
- Monitor goals progress
- Budget status with visual alerts

### Income Management
- **Add Income**: Click "Add Income" and fill details
- **Edit Income**: Click edit button in the table
- **Delete Income**: Click delete button (with confirmation)
- **Filter**: Use date or source filters
- **Export**: Download income CSV from navbar

### Expense Management
- **Add Expense**: Click "Add Expense" and select category
- **Edit Expense**: Click edit button in the table
- **Delete Expense**: Click delete button (with confirmation)
- **Filter**: Filter by date or category
- **Export**: Download expense CSV from navbar

### Budget Tracker
- **Set Budgets**: Enter amount for each category
- **View Progress**: See visual progress bars
- **Monitor**: Get alerts when budget exceeds 80%
- **Monthly View**: Select month and year to view

### Goal Tracker
- **Add Goal**: Click "Add Goal" button
- **Update Progress**: Edit goal to update current amount
- **Track Status**: Mark as active, completed, or abandoned
- **View Timeline**: See target dates for each goal

## Important Notes

⚠️ **Security Considerations:**
- Change `SECRET_KEY` in `config.py` before production
- Use strong MySQL password
- Never commit sensitive information to version control
- Use HTTPS in production
- Implement rate limiting for login attempts

📝 **Database Tips:**
- Backups are recommended for important data
- Use MySQL Workbench for data management
- Regular maintenance improves performance
- Foreign keys ensure data integrity

🐛 **Troubleshooting:**

**Issue: "Cannot connect to MySQL Server"**
- Check if MySQL is running
- Verify host, user, and password in `config.py`
- Ensure port 3306 is not blocked

**Issue: "Unknown database 'finance_tracker'"**
- Run the SQL import script again
- Verify the database was created successfully

**Issue: "ModuleNotFoundError: No module named 'flask'"**
- Activate virtual environment
- Run `pip install -r requirements.txt` again

**Issue: Port 5000 already in use**
- Change port in app.py: `app.run(port=5001)`
- Or close the application using port 5000

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Performance Optimization

- Database indexes on frequently queried columns
- Caching for dashboard calculations
- Responsive images and optimized CSS
- Minimal JavaScript dependencies

## Future Enhancements

- [ ] Multi-currency support
- [ ] Recurring transactions
- [ ] Receipt upload and storage
- [ ] Financial forecasting
- [ ] Mobile app version
- [ ] Email notifications
- [ ] Budget sharing (family/group)
- [ ] Investment tracking
- [ ] Tax report generation
- [ ] API for third-party integrations

## Contributing

This project is ready for college submissions and educational purposes. Modifications are welcome!

## License

Free for educational and personal use.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Flask documentation: https://flask.palletsprojects.com/
3. MySQL documentation: https://dev.mysql.com/doc/

## Author

Personal Finance Tracker - A Complete Finance Management System

---

**Last Updated:** 2024

**Version:** 1.0.0

**Status:** Production Ready ✅
