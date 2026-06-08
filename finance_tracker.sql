-- ============================================================================
-- Personal Finance Tracker - MySQL Database Schema
-- Database: finance_tracker
-- ============================================================================

-- Drop existing database if it exists
DROP DATABASE IF EXISTS finance_tracker;

-- Create database
CREATE DATABASE finance_tracker;
USE finance_tracker;

-- ============================================================================
-- Table: users
-- Purpose: Store user account information
-- ============================================================================
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    monthly_budget DECIMAL(10, 2) DEFAULT 50000.00,
    profile_picture VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: income
-- Purpose: Store all income records
-- ============================================================================
CREATE TABLE income (
    income_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    source VARCHAR(100) NOT NULL,
    description TEXT,
    income_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_date (user_id, income_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: expenses
-- Purpose: Store all expense records
-- ============================================================================
CREATE TABLE expenses (
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    expense_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_date (user_id, expense_date),
    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: budgets
-- Purpose: Store monthly budget information
-- ============================================================================
CREATE TABLE budgets (
    budget_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category VARCHAR(50) NOT NULL,
    budget_amount DECIMAL(10, 2) NOT NULL,
    month INT NOT NULL,
    year INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_category_month (user_id, category, month, year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: goals
-- Purpose: Store financial goals
-- ============================================================================
CREATE TABLE goals (
    goal_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    goal_name VARCHAR(100) NOT NULL,
    target_amount DECIMAL(10, 2) NOT NULL,
    current_amount DECIMAL(10, 2) DEFAULT 0.00,
    target_date DATE,
    status ENUM('active', 'completed', 'abandoned') DEFAULT 'active',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_status (user_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Sample Data for Testing
-- ============================================================================

-- Insert sample users
INSERT INTO users (username, email, password, first_name, last_name, monthly_budget) VALUES
('john_doe', 'john@example.com', 'hashed_password_here', 'John', 'Doe', 50000.00),
('jane_smith', 'jane@example.com', 'hashed_password_here', 'Jane', 'Smith', 60000.00);

-- Insert sample income
INSERT INTO income (user_id, amount, source, description, income_date) VALUES
(1, 75000.00, 'Salary', 'Monthly salary', '2024-01-01'),
(1, 8000.00, 'Freelance', 'Web development project', '2024-01-15'),
(1, 5000.00, 'Investment', 'Stock dividends', '2024-01-20'),
(2, 80000.00, 'Salary', 'Monthly salary', '2024-01-01'),
(2, 12000.00, 'Freelance', 'Consulting work', '2024-01-18');

-- Insert sample expenses
INSERT INTO expenses (user_id, amount, category, description, expense_date) VALUES
(1, 3500.00, 'Food', 'Groceries and dining', '2024-01-05'),
(1, 1200.00, 'Travel', 'Fuel and transportation', '2024-01-08'),
(1, 2500.00, 'Shopping', 'Clothes and accessories', '2024-01-12'),
(1, 1800.00, 'Bills', 'Electricity and internet', '2024-01-15'),
(1, 2000.00, 'Entertainment', 'Movies and subscriptions', '2024-01-18'),
(1, 3000.00, 'Medical', 'Health insurance', '2024-01-20'),
(1, 1500.00, 'Education', 'Online courses', '2024-01-22'),
(2, 4000.00, 'Food', 'Groceries and dining', '2024-01-05'),
(2, 1500.00, 'Travel', 'Car maintenance', '2024-01-10'),
(2, 3000.00, 'Bills', 'House rent and utilities', '2024-01-15');

-- Insert sample budgets
INSERT INTO budgets (user_id, category, budget_amount, month, year) VALUES
(1, 'Food', 8000.00, 1, 2024),
(1, 'Travel', 3000.00, 1, 2024),
(1, 'Shopping', 5000.00, 1, 2024),
(1, 'Bills', 4000.00, 1, 2024),
(1, 'Entertainment', 2000.00, 1, 2024),
(1, 'Medical', 2000.00, 1, 2024),
(1, 'Education', 1000.00, 1, 2024),
(2, 'Food', 10000.00, 1, 2024),
(2, 'Travel', 3500.00, 1, 2024),
(2, 'Bills', 5000.00, 1, 2024);

-- Insert sample goals
INSERT INTO goals (user_id, goal_name, target_amount, current_amount, target_date, status, description) VALUES
(1, 'Emergency Fund', 100000.00, 45000.00, '2024-12-31', 'active', 'Build an emergency fund of 6 months expenses'),
(1, 'Vacation Fund', 50000.00, 15000.00, '2024-06-30', 'active', 'Save for summer vacation'),
(1, 'Car Purchase', 300000.00, 80000.00, '2025-06-30', 'active', 'Save for a new car'),
(2, 'Home Down Payment', 500000.00, 150000.00, '2025-12-31', 'active', 'Save for house down payment'),
(2, 'Vacation Fund', 75000.00, 25000.00, '2024-07-31', 'active', 'Save for international trip');

-- ============================================================================
-- Create Indexes for Better Performance
-- ============================================================================
CREATE INDEX idx_income_user_date ON income(user_id, income_date);
CREATE INDEX idx_expenses_user_date ON expenses(user_id, expense_date);
CREATE INDEX idx_budgets_user ON budgets(user_id);
CREATE INDEX idx_goals_user ON goals(user_id);

-- ============================================================================
-- End of Database Schema
-- ============================================================================
