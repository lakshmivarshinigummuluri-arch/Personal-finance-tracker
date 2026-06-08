"""
Personal Finance Tracker - Flask Application
Main application file with all routes and business logic
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
from config import *
from database import (
    UserOperations, IncomeOperations, ExpenseOperations, 
    BudgetOperations, GoalOperations, DashboardOperations
)
import csv
from io import StringIO
import json

# ============================================================================
# Initialize Flask Application
# ============================================================================

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['DEBUG'] = DEBUG
app.config['PERMANENT_SESSION_LIFETIME'] = PERMANENT_SESSION_LIFETIME

# ============================================================================
# Authentication Decorators
# ============================================================================

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================================================
# Authentication Routes
# ============================================================================

@app.route('/')
def index():
    """Redirect to dashboard if logged in, else to login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not all([username, email, password, confirm_password]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('register'))
        
        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('register'))
        
        # Check if user exists
        if UserOperations.get_user_by_username(username):
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
        
        if UserOperations.get_user_by_email(email):
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
        
        # Create user
        password_hash = generate_password_hash(password)
        if UserOperations.create_user(username, email, password_hash, first_name, last_name):
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username and password required.', 'danger')
            return redirect(url_for('login'))
        
        user = UserOperations.get_user_by_username(username)
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['first_name'] = user['first_name']
            session.permanent = True
            flash(f'Welcome back, {user["first_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# ============================================================================
# Dashboard Route
# ============================================================================

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    user_id = session['user_id']
    user = UserOperations.get_user_by_id(user_id)
    
    # Get current month and year
    month, year = DashboardOperations.get_current_month_year()
    month_start = DashboardOperations.get_month_start_date(month, year)
    month_end = DashboardOperations.get_month_end_date(month, year)
    
    # Get totals
    total_income = IncomeOperations.get_total_income(user_id, month_start, month_end)
    total_expenses = ExpenseOperations.get_total_expenses(user_id, month_start, month_end)
    balance = total_income - total_expenses
    
    # Get budget information
    budgets = BudgetOperations.get_all_budgets(user_id, month, year)
    budget_used = total_expenses
    total_budget = sum(b['budget_amount'] for b in budgets) if budgets else user['monthly_budget']

    #------------------changes ---------------------------------------------------------------------------------
    total_budget = float(total_budget)
    budget_used= float(budget_used)
#------------------changes ---------------------------------------------------------------------------------

    budget_remaining = total_budget - budget_used
    budget_percentage = (budget_used / total_budget * 100) if total_budget > 0 else 0
    
    # Calculate financial health score
    health_score = DashboardOperations.get_financial_health_score(total_income, total_expenses, total_budget)
    health_status = DashboardOperations.get_health_status(health_score)
    
    # Get expense breakdown by category
    expense_categories = ExpenseOperations.get_expenses_by_category_summary(user_id, month_start, month_end)
    
    # Get monthly summary
    monthly_summary = ExpenseOperations.get_monthly_expense_summary(user_id)
    
    # Get recent transactions
    recent_income = IncomeOperations.get_income_by_date_range(user_id, month_start, month_end)[:5]
    recent_expenses = ExpenseOperations.get_expenses_by_date_range(user_id, month_start, month_end)[:5]
    
    # Get goals
    goals = GoalOperations.get_all_goals(user_id)
    
    # Prepare chart data
    categories_labels = [cat['category'] for cat in expense_categories] if expense_categories else []
    categories_amounts = [float(cat['total']) for cat in expense_categories] if expense_categories else []
    
    months_labels = [f"{int(m['month'])}/{int(m['year'])}" for m in monthly_summary] if monthly_summary else []
    months_amounts = [float(m['total']) for m in reversed(monthly_summary)] if monthly_summary else []
    
    return render_template('dashboard.html',
        user=user,
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance,
        total_budget=total_budget,
        budget_used=budget_used,
        budget_remaining=budget_remaining,
        budget_percentage=budget_percentage,
        health_score=health_score,
        health_status=health_status,
        expense_categories=expense_categories,
        recent_income=recent_income,
        recent_expenses=recent_expenses,
        goals=goals,
        categories_labels=json.dumps(categories_labels),
        categories_amounts=json.dumps(categories_amounts),
        months_labels=json.dumps(months_labels),
        months_amounts=json.dumps(months_amounts),
        budget_warning=budget_percentage > BUDGET_WARNING_THRESHOLD
    )

# ============================================================================
# Income Routes
# ============================================================================

@app.route('/income')
@login_required
def income_list():
    """List all income records"""
    user_id = session['user_id']
    search_date = request.args.get('date')
    search_source = request.args.get('source')
    
    if search_date:
        try:
            search_date = datetime.strptime(search_date, '%Y-%m-%d').strftime('%Y-%m-%d')
            income_records = IncomeOperations.get_income_by_date_range(user_id, search_date, search_date)
        except:
            income_records = IncomeOperations.get_all_income(user_id)
    else:
        income_records = IncomeOperations.get_all_income(user_id)
    
    if search_source:
        income_records = [r for r in income_records if r['source'].lower() == search_source.lower()]
    
    return render_template('income.html', 
        income_records=income_records,
        income_sources=INCOME_SOURCES
    )

@app.route('/income/add', methods=['GET', 'POST'])
@login_required
def add_income():
    """Add new income"""
    if request.method == 'POST':
        user_id = session['user_id']
        try:
            amount = float(request.form.get('amount', 0))
            source = request.form.get('source', '').strip()
            description = request.form.get('description', '').strip()
            income_date = request.form.get('income_date', datetime.now().strftime('%Y-%m-%d'))
            
            if amount <= 0:
                flash('Amount must be greater than 0.', 'danger')
                return redirect(url_for('add_income'))
            
            if not source:
                flash('Source is required.', 'danger')
                return redirect(url_for('add_income'))
            
            if IncomeOperations.add_income(user_id, amount, source, description, income_date):
                flash(f'Income of {CURRENCY_SYMBOL}{amount:,.2f} added successfully!', 'success')
                return redirect(url_for('income_list'))
            else:
                flash('Failed to add income.', 'danger')
        except ValueError:
            flash('Invalid amount entered.', 'danger')
    
    return render_template('income.html', page='add', income_sources=INCOME_SOURCES)

@app.route('/income/edit/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit_income(income_id):
    """Edit income record"""
    user_id = session['user_id']
    income = IncomeOperations.get_income_by_id(income_id, user_id)
    
    if not income:
        flash('Income record not found.', 'danger')
        return redirect(url_for('income_list'))
    
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            source = request.form.get('source', '').strip()
            description = request.form.get('description', '').strip()
            income_date = request.form.get('income_date')
            
            if amount <= 0:
                flash('Amount must be greater than 0.', 'danger')
                return redirect(url_for('edit_income', income_id=income_id))
            
            if not source:
                flash('Source is required.', 'danger')
                return redirect(url_for('edit_income', income_id=income_id))
            
            if IncomeOperations.update_income(income_id, user_id, amount, source, description, income_date):
                flash('Income record updated successfully!', 'success')
                return redirect(url_for('income_list'))
            else:
                flash('Failed to update income.', 'danger')
        except ValueError:
            flash('Invalid amount entered.', 'danger')
    
    return render_template('income.html', page='edit', income=income, income_sources=INCOME_SOURCES)

@app.route('/income/delete/<int:income_id>', methods=['POST'])
@login_required
def delete_income(income_id):
    """Delete income record"""
    user_id = session['user_id']
    if IncomeOperations.delete_income(income_id, user_id):
        flash('Income record deleted successfully!', 'success')
    else:
        flash('Failed to delete income.', 'danger')
    return redirect(url_for('income_list'))

# ============================================================================
# Expense Routes
# ============================================================================

@app.route('/expense')
@login_required
def expense_list():
    """List all expenses"""
    user_id = session['user_id']
    search_date = request.args.get('date')
    search_category = request.args.get('category')
    
    if search_date:
        try:
            search_date = datetime.strptime(search_date, '%Y-%m-%d').strftime('%Y-%m-%d')
            expense_records = ExpenseOperations.get_expenses_by_date_range(user_id, search_date, search_date)
        except:
            expense_records = ExpenseOperations.get_all_expenses(user_id)
    else:
        expense_records = ExpenseOperations.get_all_expenses(user_id)
    
    if search_category:
        expense_records = [r for r in expense_records if r['category'] == search_category]
    
    return render_template('expense.html', 
        expense_records=expense_records,
        expense_categories=EXPENSE_CATEGORIES
    )

@app.route('/expense/add', methods=['GET', 'POST'])
@login_required
def add_expense():
    """Add new expense"""
    if request.method == 'POST':
        user_id = session['user_id']
        try:
            amount = float(request.form.get('amount', 0))
            category = request.form.get('category', '').strip()
            description = request.form.get('description', '').strip()
            expense_date = request.form.get('expense_date', datetime.now().strftime('%Y-%m-%d'))
            
            if amount <= 0:
                flash('Amount must be greater than 0.', 'danger')
                return redirect(url_for('add_expense'))
            
            if not category:
                flash('Category is required.', 'danger')
                return redirect(url_for('add_expense'))
            
            if ExpenseOperations.add_expense(user_id, amount, category, description, expense_date):
                flash(f'Expense of {CURRENCY_SYMBOL}{amount:,.2f} added successfully!', 'success')
                return redirect(url_for('expense_list'))
            else:
                flash('Failed to add expense.', 'danger')
        except ValueError:
            flash('Invalid amount entered.', 'danger')
    
    return render_template('expense.html', page='add', expense_categories=EXPENSE_CATEGORIES)

@app.route('/expense/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):
    """Edit expense record"""
    user_id = session['user_id']
    expense = ExpenseOperations.get_expense_by_id(expense_id, user_id)
    
    if not expense:
        flash('Expense record not found.', 'danger')
        return redirect(url_for('expense_list'))
    
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            category = request.form.get('category', '').strip()
            description = request.form.get('description', '').strip()
            expense_date = request.form.get('expense_date')
            
            if amount <= 0:
                flash('Amount must be greater than 0.', 'danger')
                return redirect(url_for('edit_expense', expense_id=expense_id))
            
            if not category:
                flash('Category is required.', 'danger')
                return redirect(url_for('edit_expense', expense_id=expense_id))
            
            if ExpenseOperations.update_expense(expense_id, user_id, amount, category, description, expense_date):
                flash('Expense record updated successfully!', 'success')
                return redirect(url_for('expense_list'))
            else:
                flash('Failed to update expense.', 'danger')
        except ValueError:
            flash('Invalid amount entered.', 'danger')
    
    return render_template('expense.html', page='edit', expense=expense, expense_categories=EXPENSE_CATEGORIES)

@app.route('/expense/delete/<int:expense_id>', methods=['POST'])
@login_required
def delete_expense(expense_id):
    """Delete expense record"""
    user_id = session['user_id']
    if ExpenseOperations.delete_expense(expense_id, user_id):
        flash('Expense record deleted successfully!', 'success')
    else:
        flash('Failed to delete expense.', 'danger')
    return redirect(url_for('expense_list'))

# ============================================================================
# Budget Routes
# ============================================================================

#------------------changes ---------------------------------------------------------------------------------

''' 
@app.route('/budget')
@login_required
def budget_list():
    """List budgets"""
    user_id = session['user_id']
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year', datetime.now().year, type=int)
    
    budgets = BudgetOperations.get_all_budgets(user_id, month, year)
    
    # Get current spending for comparison
    month_start = DashboardOperations.get_month_start_date(month, year)
    month_end = DashboardOperations.get_month_end_date(month, year)
    expenses_by_category = ExpenseOperations.get_expenses_by_category_summary(user_id, month_start, month_end)
    
    expenses_dict = {e['category']: float(e['total']) for e in expenses_by_category} if expenses_by_category else {}
    
    for budget in budgets:
        budget['spent'] = expenses_dict.get(budget['category'], 0)
        #budget['remaining'] = budget['budget_amount'] - budget['spent']
        budget['remaining'] = float(budget['budget_amount'])-float(budget['spent'])
        #budget['percentage'] = (budget['spent'] / budget['budget_amount'] * 100) if budget['budget_amount'] > 0 else 0
        budget['percentage']=((float(budget['spent'])/ float(budget['budget_amount']) * 100) if float(budget['budget_amount']) > 0 else 0  )
    

    return render_template('budget.html', 
        budgets=budgets,
        month=month,
        year=year,
        expense_categories=EXPENSE_CATEGORIES
    )

    '''
#------------------changes ---------------------------------------------------------------------------------

@app.route('/budget')  
@login_required  
def budget_list():  
    """List budgets"""  
    user_id = session['user_id']  
    month = request.args.get('month', datetime.now().month, type=int)  
    year = request.args.get('year', datetime.now().year, type=int)  
      
    budgets = BudgetOperations.get_all_budgets(user_id, month, year)  
      
    # Get current spending for comparison  
    month_start = DashboardOperations.get_month_start_date(month, year)  
    month_end = DashboardOperations.get_month_end_date(month, year)  
    expenses_by_category = ExpenseOperations.get_expenses_by_category_summary(user_id, month_start, month_end)  
      
    # Convert all expenses to float for consistent type handling  
    expenses_dict = {e['category']: float(e['total']) for e in expenses_by_category} if expenses_by_category else {}  
      
    if budgets:  
        for budget in budgets:  
            # Ensure all values are float type  
            spent_amount = float(expenses_dict.get(budget['category'], 0))  
            budget_amount = float(budget['budget_amount'])  
              
            # Now all arithmetic operations use float  
            budget['spent'] = spent_amount  
            budget['remaining'] = budget_amount - spent_amount  
            budget['percentage'] = (spent_amount / budget_amount * 100) if budget_amount > 0 else 0.0  
      
    return render_template('budget.html',   
        budgets=budgets,  
        month=month,  
        year=year,  
        expense_categories=EXPENSE_CATEGORIES  
    )

#------------------changes ---------------------------------------------------------------------------------

@app.route('/budget/set', methods=['POST'])
@login_required
def set_budget():
    """Set budget for category"""
    user_id = session['user_id']
    month = request.form.get('month', datetime.now().month, type=int)
    year = request.form.get('year', datetime.now().year, type=int)
    
    try:
        for category in EXPENSE_CATEGORIES:
            amount = request.form.get(f'budget_{category}', '').strip()
            if amount:
                amount = float(amount)
                if amount > 0:
                    BudgetOperations.set_budget(user_id, category, amount, month, year)
        
        flash('Budgets updated successfully!', 'success')
    except ValueError:
        flash('Invalid budget amount.', 'danger')
    
    return redirect(url_for('budget_list', month=month, year=year))

@app.route('/budget/delete/<category>', methods=['POST'])
@login_required
def delete_budget(category):
    """Delete budget"""
    user_id = session['user_id']
    month = request.form.get('month', datetime.now().month, type=int)
    year = request.form.get('year', datetime.now().year, type=int)
    
    if BudgetOperations.delete_budget(user_id, category, month, year):
        flash('Budget deleted successfully!', 'success')
    else:
        flash('Failed to delete budget.', 'danger')
    
    return redirect(url_for('budget_list', month=month, year=year))

# ============================================================================
# Goal Routes
# ============================================================================

@app.route('/goals')
@login_required
def goals_list():
    """List all goals"""
    user_id = session['user_id']
    goals = GoalOperations.get_all_goals(user_id)
    return render_template('goals.html', goals=goals)

@app.route('/goals/add', methods=['POST'])
@login_required
def add_goal():
    """Add new goal"""
    user_id = session['user_id']
    try:
        goal_name = request.form.get('goal_name', '').strip()
        target_amount = float(request.form.get('target_amount', 0))
        target_date = request.form.get('target_date', '')
        description = request.form.get('description', '').strip()
        
        if not goal_name or target_amount <= 0:
            flash('Invalid goal details.', 'danger')
            return redirect(url_for('goals_list'))
        
        if GoalOperations.add_goal(user_id, goal_name, target_amount, target_date, description):
            flash('Goal added successfully!', 'success')
        else:
            flash('Failed to add goal.', 'danger')
    except ValueError:
        flash('Invalid amount entered.', 'danger')
    
    return redirect(url_for('goals_list'))

@app.route('/goals/edit/<int:goal_id>', methods=['POST'])
@login_required
def edit_goal(goal_id):
    """Edit goal"""
    user_id = session['user_id']
    goal = GoalOperations.get_goal_by_id(goal_id, user_id)
    
    if not goal:
        flash('Goal not found.', 'danger')
        return redirect(url_for('goals_list'))
    
    try:
        goal_name = request.form.get('goal_name', '').strip()
        target_amount = float(request.form.get('target_amount', 0))
        current_amount = float(request.form.get('current_amount', 0))
        target_date = request.form.get('target_date', '')
        status = request.form.get('status', 'active')
        description = request.form.get('description', '').strip()
        
        if not goal_name or target_amount <= 0:
            flash('Invalid goal details.', 'danger')
            return redirect(url_for('goals_list'))
        
        if GoalOperations.update_goal(goal_id, user_id, goal_name, target_amount, current_amount, target_date, description, status):
            flash('Goal updated successfully!', 'success')
        else:
            flash('Failed to update goal.', 'danger')
    except ValueError:
        flash('Invalid amount entered.', 'danger')
    
    return redirect(url_for('goals_list'))

@app.route('/goals/delete/<int:goal_id>', methods=['POST'])
@login_required
def delete_goal(goal_id):
    """Delete goal"""
    user_id = session['user_id']
    if GoalOperations.delete_goal(goal_id, user_id):
        flash('Goal deleted successfully!', 'success')
    else:
        flash('Failed to delete goal.', 'danger')
    return redirect(url_for('goals_list'))

# ============================================================================
# Export Routes
# ============================================================================

@app.route('/export/income')
@login_required
def export_income():
    """Export income data as CSV"""
    user_id = session['user_id']
    income_records = IncomeOperations.get_all_income(user_id)
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Income ID', 'Amount', 'Source', 'Description', 'Date'])
    
    for income in income_records:
        writer.writerow([
            income['income_id'],
            f"{CURRENCY_SYMBOL}{income['amount']}",
            income['source'],
            income['description'] or '',
            income['income_date']
        ])
    
    output.seek(0)
    response = app.make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=income_{datetime.now().strftime("%Y%m%d")}.csv'
    return response

@app.route('/export/expense')
@login_required
def export_expense():
    """Export expense data as CSV"""
    user_id = session['user_id']
    expense_records = ExpenseOperations.get_all_expenses(user_id)
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Expense ID', 'Amount', 'Category', 'Description', 'Date'])
    
    for expense in expense_records:
        writer.writerow([
            expense['expense_id'],
            f"{CURRENCY_SYMBOL}{expense['amount']}",
            expense['category'],
            expense['description'] or '',
            expense['expense_date']
        ])
    
    output.seek(0)
    response = app.make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=expense_{datetime.now().strftime("%Y%m%d")}.csv'
    return response

# ============================================================================
# API Routes for AJAX requests
# ============================================================================

@app.route('/api/chart-data')
@login_required
def chart_data():
    """Get chart data for dashboard"""
    user_id = session['user_id']
    month, year = DashboardOperations.get_current_month_year()
    month_start = DashboardOperations.get_month_start_date(month, year)
    month_end = DashboardOperations.get_month_end_date(month, year)
    
    expense_categories = ExpenseOperations.get_expenses_by_category_summary(user_id, month_start, month_end)
    
    data = {
        'categories': [c['category'] for c in expense_categories] if expense_categories else [],
        'amounts': [float(c['total']) for c in expense_categories] if expense_categories else []
    }
    
    return jsonify(data)

# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    flash('Page not found.', 'danger')
    return redirect(url_for('dashboard'))

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    flash('An error occurred. Please try again.', 'danger')
    return redirect(url_for('dashboard'))

# ============================================================================
# Context Processors
# ============================================================================

@app.context_processor
def inject_config():
    """Inject config variables into all templates"""
    return {
        'CURRENCY_SYMBOL': CURRENCY_SYMBOL,
        'APP_TITLE': APP_TITLE
    }

# ============================================================================
# Run Application
# ============================================================================

if __name__ == '__main__':
    print(f"Starting {APP_TITLE}...")
    print("Server running at http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    app.run(debug=True, host='localhost', port=5000)
