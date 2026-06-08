/* ============================================================================
   Personal Finance Tracker - JavaScript Functions
   ============================================================================ */

// Initialize tooltips and popovers
document.addEventListener('DOMContentLoaded', function() {
    // Bootstrap tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Format currency on load
    formatCurrencyDisplay();

    // Add animation to stat cards
    animateStatCards();
});

/* ============================================================================
   Currency Formatting
   ============================================================================ */

function formatCurrencyDisplay() {
    const currencyElements = document.querySelectorAll('[data-currency]');
    currencyElements.forEach(function(element) {
        const value = parseFloat(element.getAttribute('data-currency'));
        if (!isNaN(value)) {
            element.textContent = formatCurrency(value);
        }
    });
}

function formatCurrency(value) {
    return '₹' + value.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

/* ============================================================================
   Chart Functions
   ============================================================================ */

function createPieChart(canvasId, labels, data, title) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const backgroundColors = [
        '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0',
        '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF'
    ];

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: backgroundColors,
                borderColor: '#fff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ₹' + context.parsed.toFixed(2);
                        }
                    }
                }
            }
        }
    });
}

function createBarChart(canvasId, labels, data, title) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: data,
                backgroundColor: [
                    '#667eea', '#764ba2', '#667eea', '#764ba2',
                    '#667eea', '#764ba2', '#667eea', '#764ba2'
                ],
                borderColor: '#667eea',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '₹' + value.toFixed(0);
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return '₹' + context.parsed.y.toFixed(2);
                        }
                    }
                }
            }
        }
    });
}

function createLineChart(canvasId, labels, data, title) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: data,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 5,
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '₹' + value.toFixed(0);
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'bottom'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return '₹' + context.parsed.y.toFixed(2);
                        }
                    }
                }
            }
        }
    });
}

/* ============================================================================
   Animation Functions
   ============================================================================ */

function animateStatCards() {
    const cards = document.querySelectorAll('.stat-box');
    cards.forEach(function(card, index) {
        setTimeout(function() {
            card.style.animation = 'fadeIn 0.6s ease forwards';
        }, index * 100);
    });
}

function animateProgressBar(elementId, targetValue) {
    const element = document.getElementById(elementId);
    if (!element) return;

    let currentValue = 0;
    const increment = targetValue / 30;
    const interval = setInterval(function() {
        currentValue += increment;
        if (currentValue >= targetValue) {
            currentValue = targetValue;
            clearInterval(interval);
        }
        element.style.width = currentValue + '%';
        element.textContent = Math.round(currentValue) + '%';
    }, 30);
}

/* ============================================================================
   Table Functions
   ============================================================================ */

function sortTable(columnIndex) {
    const table = document.querySelector('table');
    if (!table) return;

    const rows = Array.from(table.querySelectorAll('tbody tr'));
    const isAscending = table.dataset.sortDirection === 'asc';
    
    rows.sort(function(a, b) {
        const aValue = a.cells[columnIndex].textContent.trim();
        const bValue = b.cells[columnIndex].textContent.trim();
        
        const aNum = parseFloat(aValue.replace(/[^0-9.-]/g, ''));
        const bNum = parseFloat(bValue.replace(/[^0-9.-]/g, ''));
        
        if (!isNaN(aNum) && !isNaN(bNum)) {
            return isAscending ? aNum - bNum : bNum - aNum;
        }
        
        return isAscending ? 
            aValue.localeCompare(bValue) : 
            bValue.localeCompare(aValue);
    });
    
    rows.forEach(row => table.querySelector('tbody').appendChild(row));
    table.dataset.sortDirection = isAscending ? 'desc' : 'asc';
}

function filterTable(inputId, tableId) {
    const input = document.getElementById(inputId);
    const table = document.getElementById(tableId);
    
    if (!input || !table) return;
    
    const filter = input.value.toUpperCase();
    const rows = table.querySelectorAll('tbody tr');
    
    rows.forEach(function(row) {
        let match = false;
        const cells = row.querySelectorAll('td');
        
        cells.forEach(function(cell) {
            if (cell.textContent.toUpperCase().indexOf(filter) > -1) {
                match = true;
            }
        });
        
        row.style.display = match ? '' : 'none';
    });
}

/* ============================================================================
   Form Validation
   ============================================================================ */

function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;

    const inputs = form.querySelectorAll('[required]');
    let isValid = true;

    inputs.forEach(function(input) {
        if (!input.value.trim()) {
            input.classList.add('is-invalid');
            isValid = false;
        } else {
            input.classList.remove('is-invalid');
        }

        input.addEventListener('change', function() {
            if (this.value.trim()) {
                this.classList.remove('is-invalid');
            }
        });
    });

    return isValid;
}

function validateAmount(elementId) {
    const element = document.getElementById(elementId);
    if (!element) return false;

    const value = parseFloat(element.value);
    if (isNaN(value) || value <= 0) {
        element.classList.add('is-invalid');
        return false;
    }

    element.classList.remove('is-invalid');
    return true;
}

function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/* ============================================================================
   Modal Functions
   ============================================================================ */

function openModal(modalId) {
    const modal = new bootstrap.Modal(document.getElementById(modalId));
    modal.show();
}

function closeModal(modalId) {
    const modal = bootstrap.Modal.getInstance(document.getElementById(modalId));
    if (modal) modal.hide();
}

/* ============================================================================
   Delete Confirmation
   ============================================================================ */

function confirmDelete(message = 'Are you sure you want to delete this item?') {
    return confirm(message);
}

/* ============================================================================
   Date Functions
   ============================================================================ */

function getDateRange(days) {
    const endDate = new Date();
    const startDate = new Date(endDate.getTime() - days * 24 * 60 * 60 * 1000);
    
    return {
        start: formatDate(startDate),
        end: formatDate(endDate)
    };
}

function formatDate(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return year + '-' + month + '-' + day;
}

function getMonthStartDate() {
    const today = new Date();
    return new Date(today.getFullYear(), today.getMonth(), 1);
}

function getMonthEndDate() {
    const today = new Date();
    return new Date(today.getFullYear(), today.getMonth() + 1, 0);
}

/* ============================================================================
   Dashboard Functions
   ============================================================================ */

function calculateBudgetHealth(spent, budget) {
    if (budget <= 0) return 0;
    return Math.round((spent / budget) * 100);
}

function calculateSavingsPercentage(income, expenses) {
    if (income <= 0) return 0;
    return Math.round(((income - expenses) / income) * 100);
}

function getHealthStatus(score) {
    if (score >= 90) return 'Excellent';
    if (score >= 75) return 'Good';
    if (score >= 50) return 'Fair';
    return 'Poor';
}

function getHealthColor(score) {
    if (score >= 90) return '#28a745'; // Green
    if (score >= 75) return '#ffc107'; // Yellow
    if (score >= 50) return '#fd7e14'; // Orange
    return '#dc3545'; // Red
}

/* ============================================================================
   API Calls
   ============================================================================ */

function fetchChartData() {
    fetch('/api/chart-data')
        .then(response => response.json())
        .then(data => {
            if (data.categories.length > 0) {
                createPieChart('categoryChart', data.categories, data.amounts, 'Expenses by Category');
            }
        })
        .catch(error => console.error('Error fetching chart data:', error));
}

function exportData(type) {
    if (type === 'income') {
        window.location.href = '/export/income';
    } else if (type === 'expense') {
        window.location.href = '/export/expense';
    }
}

/* ============================================================================
   Notification Functions
   ============================================================================ */

function showNotification(message, type = 'info', duration = 5000) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('main') || document.body;
    container.insertBefore(alertDiv, container.firstChild);
    
    if (duration > 0) {
        setTimeout(() => {
            alertDiv.remove();
        }, duration);
    }
}

/* ============================================================================
   Utility Functions
   ============================================================================ */

function debounce(func, delay) {
    let timeoutId;
    return function(...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func(...args), delay);
    };
}

function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func(...args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/* ============================================================================
   End of JavaScript
   ============================================================================ */
