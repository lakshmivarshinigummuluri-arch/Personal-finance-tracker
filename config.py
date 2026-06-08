"""
Configuration file for Personal Finance Tracker
Database and Flask settings
"""

import os
from datetime import timedelta

# Flask Configuration
SECRET_KEY = 'your-secret-key-change-this-in-production'
DEBUG = True
JSON_SORT_KEYS = False

# Session Configuration
PERMANENT_SESSION_LIFETIME = timedelta(days=7)
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'khushbutoto@69',  # Change this to your MySQL password
    'database': 'finance_tracker',
    'port': 3306,
    'autocommit': True,
    'raise_on_warnings': False
}

# Application Configuration
APP_TITLE = 'Personal Finance Tracker'
ITEMS_PER_PAGE = 10

# Currency Configuration
CURRENCY_SYMBOL = '₹'
CURRENCY_CODE = 'INR'

# Date Format
DATE_FORMAT = '%Y-%m-%d'
DISPLAY_DATE_FORMAT = '%d-%m-%Y'

# Expense Categories
EXPENSE_CATEGORIES = [
    'Food',
    'Travel',
    'Shopping',
    'Education',
    'Bills',
    'Medical',
    'Entertainment',
    'Others'
]

# Income Sources
INCOME_SOURCES = [
    'Salary',
    'Freelance',
    'Investment',
    'Business',
    'Gift',
    'Other'
]

# Financial Health Score Thresholds
FINANCIAL_HEALTH_THRESHOLDS = {
    'excellent': 90,
    'good': 75,
    'fair': 50,
    'poor': 0
}

# Budget Warning Threshold (percentage)
BUDGET_WARNING_THRESHOLD = 80
