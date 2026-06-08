"""
Database utility functions for Personal Finance Tracker
Handles all database connections and queries
"""

import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG
from datetime import datetime, timedelta
from functools import wraps

class Database:
    """Database connection manager"""
    
    @staticmethod
    def get_connection():
        """
        Establish a connection to MySQL database
        Returns: mysql.connector connection object
        """
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            return connection
        except Error as err:
            if err.errno == 2003:
                print("Error: Cannot connect to MySQL Server. Check if it's running.")
            elif err.errno == 1045:
                print("Error: Access denied. Check your username/password.")
            elif err.errno == 1049:
                print("Error: Unknown database. Import finance_tracker.sql first.")
            else:
                print(f"Database Error: {err}")
            return None
    
    @staticmethod
    def execute_query(query, params=None, fetch_one=False):
        """
        Execute a SELECT query
        
        Args:
            query: SQL query string
            params: Query parameters (tuple)
            fetch_one: If True, returns single row. If False, returns all rows
        
        Returns:
            Query result or None if error
        """
        connection = Database.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor(dictionary=True)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()
            
            cursor.close()
            connection.close()
            return result
        
        except Error as err:
            print(f"Query Error: {err}")
            return None
    
    @staticmethod
    def execute_update(query, params=None):
        """
        Execute INSERT, UPDATE, or DELETE query
        
        Args:
            query: SQL query string
            params: Query parameters (tuple)
        
        Returns:
            True if successful, False otherwise
        """
        connection = Database.get_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            connection.commit()
            cursor.close()
            connection.close()
            return True
        
        except Error as err:
            print(f"Update Error: {err}")
            return False

# ============================================================================
# User Operations
# ============================================================================

class UserOperations:
    """User-related database operations"""
    
    @staticmethod
    def create_user(username, email, password_hash, first_name, last_name):
        """Create new user"""
        query = """
            INSERT INTO users (username, email, password, first_name, last_name)
            VALUES (%s, %s, %s, %s, %s)
        """
        return Database.execute_update(query, (username, email, password_hash, first_name, last_name))
    
    @staticmethod
    def get_user_by_username(username):
        """Get user by username"""
        query = "SELECT * FROM users WHERE username = %s"
        return Database.execute_query(query, (username,), fetch_one=True)
    
    @staticmethod
    def get_user_by_email(email):
        """Get user by email"""
        query = "SELECT * FROM users WHERE email = %s"
        return Database.execute_query(query, (email,), fetch_one=True)
    
    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID"""
        query = "SELECT * FROM users WHERE user_id = %s"
        return Database.execute_query(query, (user_id,), fetch_one=True)
    
    @staticmethod
    def update_monthly_budget(user_id, budget_amount):
        """Update user's monthly budget"""
        query = "UPDATE users SET monthly_budget = %s WHERE user_id = %s"
        return Database.execute_update(query, (budget_amount, user_id))

# ============================================================================
# Income Operations
# ============================================================================

class IncomeOperations:
    """Income-related database operations"""
    
    @staticmethod
    def add_income(user_id, amount, source, description, income_date):
        """Add new income record"""
        query = """
            INSERT INTO income (user_id, amount, source, description, income_date)
            VALUES (%s, %s, %s, %s, %s)
        """
        return Database.execute_update(query, (user_id, amount, source, description, income_date))
    
    @staticmethod
    def get_income_by_id(income_id, user_id):
        """Get income record by ID"""
        query = "SELECT * FROM income WHERE income_id = %s AND user_id = %s"
        return Database.execute_query(query, (income_id, user_id), fetch_one=True)
    
    @staticmethod
    def get_all_income(user_id):
        """Get all income records for user"""
        query = "SELECT * FROM income WHERE user_id = %s ORDER BY income_date DESC"
        return Database.execute_query(query, (user_id,))
    
    @staticmethod
    def get_income_by_date_range(user_id, start_date, end_date):
        """Get income records within date range"""
        query = """
            SELECT * FROM income 
            WHERE user_id = %s AND income_date BETWEEN %s AND %s
            ORDER BY income_date DESC
        """
        return Database.execute_query(query, (user_id, start_date, end_date))
    
    @staticmethod
    def update_income(income_id, user_id, amount, source, description, income_date):
        """Update income record"""
        query = """
            UPDATE income 
            SET amount = %s, source = %s, description = %s, income_date = %s
            WHERE income_id = %s AND user_id = %s
        """
        return Database.execute_update(query, (amount, source, description, income_date, income_id, user_id))
    
    @staticmethod
    def delete_income(income_id, user_id):
        """Delete income record"""
        query = "DELETE FROM income WHERE income_id = %s AND user_id = %s"
        return Database.execute_update(query, (income_id, user_id))
    
    @staticmethod
    def get_total_income(user_id, start_date=None, end_date=None):
        """Get total income amount"""
        if start_date and end_date:
            query = """
                SELECT COALESCE(SUM(amount), 0) as total 
                FROM income 
                WHERE user_id = %s AND income_date BETWEEN %s AND %s
            """
            result = Database.execute_query(query, (user_id, start_date, end_date), fetch_one=True)
        else:
            query = "SELECT COALESCE(SUM(amount), 0) as total FROM income WHERE user_id = %s"
            result = Database.execute_query(query, (user_id,), fetch_one=True)
        
        return result['total'] if result else 0
    
    @staticmethod
    def get_income_by_source(user_id):
        """Get income grouped by source"""
        query = """
            SELECT source, SUM(amount) as total, COUNT(*) as count
            FROM income
            WHERE user_id = %s
            GROUP BY source
            ORDER BY total DESC
        """
        return Database.execute_query(query, (user_id,))

# ============================================================================
# Expense Operations
# ============================================================================

class ExpenseOperations:
    """Expense-related database operations"""
    
    @staticmethod
    def add_expense(user_id, amount, category, description, expense_date):
        """Add new expense record"""
        query = """
            INSERT INTO expenses (user_id, amount, category, description, expense_date)
            VALUES (%s, %s, %s, %s, %s)
        """
        return Database.execute_update(query, (user_id, amount, category, description, expense_date))
    
    @staticmethod
    def get_expense_by_id(expense_id, user_id):
        """Get expense record by ID"""
        query = "SELECT * FROM expenses WHERE expense_id = %s AND user_id = %s"
        return Database.execute_query(query, (expense_id, user_id), fetch_one=True)
    
    @staticmethod
    def get_all_expenses(user_id):
        """Get all expense records for user"""
        query = "SELECT * FROM expenses WHERE user_id = %s ORDER BY expense_date DESC"
        return Database.execute_query(query, (user_id,))
    
    @staticmethod
    def get_expenses_by_date_range(user_id, start_date, end_date):
        """Get expense records within date range"""
        query = """
            SELECT * FROM expenses 
            WHERE user_id = %s AND expense_date BETWEEN %s AND %s
            ORDER BY expense_date DESC
        """
        return Database.execute_query(query, (user_id, start_date, end_date))
    
    @staticmethod
    def get_expenses_by_category(user_id, category):
        """Get expenses for specific category"""
        query = """
            SELECT * FROM expenses 
            WHERE user_id = %s AND category = %s
            ORDER BY expense_date DESC
        """
        return Database.execute_query(query, (user_id, category))
    
    @staticmethod
    def update_expense(expense_id, user_id, amount, category, description, expense_date):
        """Update expense record"""
        query = """
            UPDATE expenses 
            SET amount = %s, category = %s, description = %s, expense_date = %s
            WHERE expense_id = %s AND user_id = %s
        """
        return Database.execute_update(query, (amount, category, description, expense_date, expense_id, user_id))
    
    @staticmethod
    def delete_expense(expense_id, user_id):
        """Delete expense record"""
        query = "DELETE FROM expenses WHERE expense_id = %s AND user_id = %s"
        return Database.execute_update(query, (expense_id, user_id))
    
    @staticmethod
    def get_total_expenses(user_id, start_date=None, end_date=None):
        """Get total expense amount"""
        if start_date and end_date:
            query = """
                SELECT COALESCE(SUM(amount), 0) as total 
                FROM expenses 
                WHERE user_id = %s AND expense_date BETWEEN %s AND %s
            """
            result = Database.execute_query(query, (user_id, start_date, end_date), fetch_one=True)
        else:
            query = "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE user_id = %s"
            result = Database.execute_query(query, (user_id,), fetch_one=True)
        
        return result['total'] if result else 0
    
    @staticmethod
    def get_expenses_by_category_summary(user_id, start_date=None, end_date=None):
        """Get expense summary grouped by category"""
        if start_date and end_date:
            query = """
                SELECT category, SUM(amount) as total, COUNT(*) as count
                FROM expenses
                WHERE user_id = %s AND expense_date BETWEEN %s AND %s
                GROUP BY category
                ORDER BY total DESC
            """
            return Database.execute_query(query, (user_id, start_date, end_date))
        else:
            query = """
                SELECT category, SUM(amount) as total, COUNT(*) as count
                FROM expenses
                WHERE user_id = %s
                GROUP BY category
                ORDER BY total DESC
            """
            return Database.execute_query(query, (user_id,))
    
    @staticmethod
    def get_monthly_expense_summary(user_id):
        """Get monthly expense summary"""
        query = """
            SELECT YEAR(expense_date) as year, MONTH(expense_date) as month,
                   SUM(amount) as total
            FROM expenses
            WHERE user_id = %s
            GROUP BY YEAR(expense_date), MONTH(expense_date)
            ORDER BY year DESC, month DESC
            LIMIT 12
        """
        return Database.execute_query(query, (user_id,))

# ============================================================================
# Budget Operations
# ============================================================================

class BudgetOperations:
    """Budget-related database operations"""
    
    @staticmethod
    def set_budget(user_id, category, budget_amount, month, year):
        """Set or update budget for category"""
        query = """
            INSERT INTO budgets (user_id, category, budget_amount, month, year)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE budget_amount = %s
        """
        return Database.execute_update(query, (user_id, category, budget_amount, month, year, budget_amount))
    
    @staticmethod
    def get_budget(user_id, category, month, year):
        """Get budget for specific category"""
        query = """
            SELECT * FROM budgets 
            WHERE user_id = %s AND category = %s AND month = %s AND year = %s
        """
        return Database.execute_query(query, (user_id, category, month, year), fetch_one=True)
    #------------------changes ---------------------------------------------------------------------------------

    ''' 
    @staticmethod
    def get_all_budgets(user_id, month, year):
        """Get all budgets for specific month"""
        query = """
            SELECT * FROM budgets 
            WHERE user_id = %s AND month = %s AND year = %s
            ORDER BY category
        """
        return Database.execute_query(query, (user_id, month, year))
    '''

#------------------changes ---------------------------------------------------------------------------------

    @staticmethod  
    def get_all_budgets(user_id, month, year):  
        """Get all budgets for specific month"""  
        query = """  
          SELECT * FROM budgets   
          WHERE user_id = %s AND month = %s AND year = %s  
          ORDER BY category  
    """  
        budgets = Database.execute_query(query, (user_id, month, year))  
      
    # Convert Decimal to float for consistent type handling  
        if budgets:  
            for budget in budgets:  
              budget['budget_amount'] = float(budget['budget_amount'])  
      
        return budgets
 #------------------changes ---------------------------------------------------------------------------------


    @staticmethod
    def delete_budget(user_id, category, month, year):
        """Delete budget"""
        query = """
            DELETE FROM budgets 
            WHERE user_id = %s AND category = %s AND month = %s AND year = %s
        """
        return Database.execute_update(query, (user_id, category, month, year))

# ============================================================================
# Goal Operations
# ============================================================================

class GoalOperations:
    """Goal-related database operations"""
    
    @staticmethod
    def add_goal(user_id, goal_name, target_amount, target_date, description):
        """Add new financial goal"""
        query = """
            INSERT INTO goals (user_id, goal_name, target_amount, target_date, description)
            VALUES (%s, %s, %s, %s, %s)
        """
        return Database.execute_update(query, (user_id, goal_name, target_amount, target_date, description))
    
    @staticmethod
    def get_goal_by_id(goal_id, user_id):
        """Get goal by ID"""
        query = "SELECT * FROM goals WHERE goal_id = %s AND user_id = %s"
        return Database.execute_query(query, (goal_id, user_id), fetch_one=True)
    
    @staticmethod
    def get_all_goals(user_id):
        """Get all goals for user"""
        query = "SELECT * FROM goals WHERE user_id = %s ORDER BY status DESC, target_date ASC"
        return Database.execute_query(query, (user_id,))
    
    @staticmethod
    def update_goal(goal_id, user_id, goal_name, target_amount, current_amount, target_date, description, status):
        """Update goal"""
        query = """
            UPDATE goals 
            SET goal_name = %s, target_amount = %s, current_amount = %s, 
                target_date = %s, description = %s, status = %s
            WHERE goal_id = %s AND user_id = %s
        """
        return Database.execute_update(query, (goal_name, target_amount, current_amount, target_date, description, status, goal_id, user_id))
    
    @staticmethod
    def delete_goal(goal_id, user_id):
        """Delete goal"""
        query = "DELETE FROM goals WHERE goal_id = %s AND user_id = %s"
        return Database.execute_update(query, (goal_id, user_id))
    
    @staticmethod
    def update_goal_progress(goal_id, user_id, amount):
        """Update goal progress amount"""
        query = "UPDATE goals SET current_amount = %s WHERE goal_id = %s AND user_id = %s"
        return Database.execute_update(query, (amount, goal_id, user_id))
    
    @staticmethod
    def get_goals_summary(user_id):
        """Get goals summary"""
        query = """
            SELECT status, COUNT(*) as count, SUM(current_amount) as total_saved, SUM(target_amount) as total_target
            FROM goals
            WHERE user_id = %s
            GROUP BY status
        """
        return Database.execute_query(query, (user_id,))

# ============================================================================
# Dashboard Helper Functions
# ============================================================================

class DashboardOperations:
    """Dashboard-related calculations and queries"""
    
    @staticmethod
    def get_current_month_year():
        """Get current month and year"""
        now = datetime.now()
        return now.month, now.year
    
    @staticmethod
    def get_month_start_date(month, year):
        """Get first day of month"""
        return datetime(year, month, 1).strftime('%Y-%m-%d')
    
    @staticmethod
    def get_month_end_date(month, year):
        """Get last day of month"""
        if month == 12:
            last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1) - timedelta(days=1)
        return last_day.strftime('%Y-%m-%d')
    
    @staticmethod
    def get_financial_health_score(income, expenses, budget):
        """
        Calculate financial health score (0-100)
        Based on: spending vs budget ratio and savings ratio
        """
        # ---------------------------------------------------
        income = float(income)
        expenses=float(expenses)
        budget = float(budget)
        # ---------------------------------------------------
        if budget == 0:
            return 0
        
        # Budget utilization ratio (0-50 points)
        budget_ratio = min((expenses / budget) * 100, 100)
        budget_score = max(50 - (float(budget_ratio) * 0.5),0)
        
        # Savings ratio (0-50 points)
        if income > 0:
           #savings_ratio = ((income - expenses) / income) * 100
           savings_ratio = (((income)- expenses)/ income)* 100
           savings_score = max(savings_ratio / 2, 0)
        else:
            savings_score = 0
        
        return round(budget_score + savings_score, 2)
        #return round(float(budget_score) + float(savings_score),2)
    
    @staticmethod
    def get_health_status(score):
        """Get health status based on score"""
        if score >= 90:
            return 'Excellent'
        elif score >= 75:
            return 'Good'
        elif score >= 50:
            return 'Fair'
        else:
            return 'Poor'
