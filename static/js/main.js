// ==========================================
// Enhanced Canteen Management System
// Modern JavaScript with Animations
// ==========================================

document.addEventListener('DOMContentLoaded', function() {
    
    // ==========================================
    // 1. ENHANCED ALERTS WITH ANIMATIONS
    // ==========================================
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach((alert, index) => {
        // Stagger animation for multiple alerts
        alert.style.animationDelay = `${index * 0.1}s`;
        alert.classList.add('animate-fade-in-up');
        
        setTimeout(() => {
            if (alert && !alert.classList.contains('alert-permanent')) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 6000); // Auto-dismiss after 6 seconds
    });

    // ==========================================
    // 2. CONFIRM DELETE ACTIONS
    // ==========================================
    const deleteButtons = document.querySelectorAll('[data-confirm-delete]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm-delete') || 'Are you sure you want to delete this item?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });

    // ==========================================
    // 3. ENHANCED QUANTITY CONTROLS
    // ==========================================
    const quantityInputs = document.querySelectorAll('.quantity-input');
    quantityInputs.forEach(input => {
        const minusBtn = input.previousElementSibling;
        const plusBtn = input.nextElementSibling;

        if (minusBtn) {
            minusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                if (value > 1) {
                    input.value = value - 1;
                    input.dispatchEvent(new Event('change'));
                    animateButton(this);
                }
            });
        }

        if (plusBtn) {
            plusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                if (value < 50) {
                    input.value = value + 1;
                    input.dispatchEvent(new Event('change'));
                    animateButton(this);
                }
            });
        }
    });

    // ==========================================
    // 4. LIVE ORDER STATUS POLLING
    // ==========================================
    const orderStatusPage = document.getElementById('order-status-page');
    if (orderStatusPage) {
        const orderId = orderStatusPage.getAttribute('data-order-id');
        
        setInterval(function() {
            fetch(`/user/order-status/${orderId}`)
                .then(response => response.text())
                .then(html => {
                    const parser = new DOMParser();
                    const doc = parser.parseFromString(html, 'text/html');
                    const newStatus = doc.querySelector('.order-status-badge');
                    const currentStatus = document.querySelector('.order-status-badge');
                    
                    if (newStatus && currentStatus && newStatus.textContent !== currentStatus.textContent) {
                        showNotification('Order status updated!', 'info');
                        setTimeout(() => location.reload(), 1000);
                    }
                })
                .catch(error => console.error('Error polling order status:', error));
        }, 15000); // 15 seconds
    }

    // ==========================================
    // 5. ENHANCED SEARCH WITH DEBOUNCE
    // ==========================================
    const searchInput = document.getElementById('menu-search');
    if (searchInput) {
        const debouncedSearch = debounce(() => {
            const form = searchInput.closest('form');
            if (form) {
                form.submit();
            }
        }, 500);
        
        searchInput.addEventListener('input', debouncedSearch);
    }

    // ==========================================
    // 6. FORM VALIDATION ENHANCEMENT
    // ==========================================
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
                showNotification('Please fill in all required fields correctly.', 'warning');
            }
            form.classList.add('was-validated');
        });
    });

    // ==========================================
    // 7. ENHANCED LOADING STATE FOR BUTTONS
    // ==========================================
    const submitButtons = document.querySelectorAll('button[type="submit"]');
    submitButtons.forEach(button => {
        const form = button.closest('form');
        if (form) {
            form.addEventListener('submit', function(e) {
                if (form.checkValidity()) {
                    button.disabled = true;
                    const originalText = button.innerHTML;
                    button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';
                    button.classList.add('loading');
                    
                    setTimeout(() => {
                        button.disabled = false;
                        button.innerHTML = originalText;
                        button.classList.remove('loading');
                    }, 8000);
                }
            });
        }
    });

    // ==========================================
    // 8. ENHANCED CART FUNCTIONALITY
    // ==========================================
    const addToCartButtons = document.querySelectorAll('.add-to-cart-btn');
    addToCartButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            const originalText = this.innerHTML;
            this.innerHTML = '<i class="bi bi-check-circle me-2"></i>Added!';
            this.classList.add('btn-success');
            this.classList.remove('btn-primary');
            
            const form = this.closest('form');
            if (form) {
                form.submit();
            }
            
            setTimeout(() => {
                this.innerHTML = originalText;
                this.classList.remove('btn-success');
                this.classList.add('btn-primary');
            }, 2000);
        });
    });

    // ==========================================
    // 9. SCROLL ANIMATIONS
    // ==========================================
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-fade-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    document.querySelectorAll('.card, .stat-card, .empty-state').forEach(el => {
        observer.observe(el);
    });

    // ==========================================
    // 10. TOOLTIP & POPOVER INITIALIZATION
    // ==========================================
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // ==========================================
    // 11. SMOOTH SCROLL FOR ANCHOR LINKS
    // ==========================================
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href !== '#' && href !== '#!') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });

    // ==========================================
    // 12. COUNTER ANIMATIONS FOR STATS
    // ==========================================
    const statValues = document.querySelectorAll('.stat-value');
    statValues.forEach(element => {
        const target = parseInt(element.textContent);
        if (!isNaN(target)) {
            animateCounter(element, target);
        }
    });

    // ==========================================
    // 13. NOTIFICATION PERMISSION
    // ==========================================
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }

    // ==========================================
    // 14. INITIALIZE COMPLETE
    // ==========================================
    console.log('🚀 Enhanced Canteen Management System initialized successfully!');
    document.body.classList.add('loaded');
    addPageTransitions();
});

// ==========================================
// HELPER FUNCTIONS
// ==========================================

// Enhanced notification system
function showNotification(message, type = 'info', duration = 5000) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show animate-fade-in-up`;
    alertDiv.role = 'alert';
    alertDiv.style.position = 'fixed';
    alertDiv.style.top = '20px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '9999';
    alertDiv.style.minWidth = '300px';
    alertDiv.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="bi bi-${getIconForType(type)} me-2"></i>
            <div>${message}</div>
        </div>
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        if (alertDiv && alertDiv.parentNode) {
            const bsAlert = new bootstrap.Alert(alertDiv);
            bsAlert.close();
        }
    }, duration);
}

// Get icon for notification type
function getIconForType(type) {
    const icons = {
        'success': 'check-circle-fill',
        'danger': 'exclamation-triangle-fill',
        'warning': 'exclamation-circle-fill',
        'info': 'info-circle-fill'
    };
    return icons[type] || 'info-circle-fill';
}

// Enhanced currency formatting
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 2
    }).format(amount);
}

// Animate counter numbers
function animateCounter(element, target, duration = 2000) {
    const start = 0;
    const increment = target / (duration / 16);
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(timer);
        }
        element.textContent = Math.floor(current);
    }, 16);
}

// Debounce function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Animate button clicks
function animateButton(button) {
    button.style.transform = 'scale(0.95)';
    setTimeout(() => {
        button.style.transform = 'scale(1)';
    }, 150);
}

// Add smooth page transitions
function addPageTransitions() {
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.style.opacity = '0';
        mainContent.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            mainContent.style.transition = 'all 0.5s ease';
            mainContent.style.opacity = '1';
            mainContent.style.transform = 'translateY(0)';
        }, 100);
    }
}

// Validate email
function isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

// Validate phone number (Indian format)
function isValidPhone(phone) {
    const re = /^[6-9]\d{9}$/;
    return re.test(phone);
}

// Add dynamic CSS for enhanced animations
const style = document.createElement('style');
style.textContent = `
    .btn.loading {
        position: relative;
        pointer-events: none;
    }
    
    .btn.loading::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(255, 255, 255, 0.1);
        border-radius: inherit;
    }
    
    body:not(.loaded) * {
        animation-play-state: paused !important;
    }
    
    .animate-fade-in-up {
        animation: fadeInUp 0.6s ease-out forwards;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .hover-lift {
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .hover-lift:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
`;
document.head.appendChild(style);