// Simple JavaScript for Real Estate Website

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Property search form enhancement
    const searchForm = document.getElementById('filter-form');
    if (searchForm) {
        // Auto-submit form when filters change
        const filterInputs = searchForm.querySelectorAll('select, input[type="number"], input[type="text"]');
        filterInputs.forEach(input => {
            input.addEventListener('change', function() {
                setTimeout(() => {
                    searchForm.submit();
                }, 500);
            });
        });
    }

    // Contact form validation
    const contactForm = document.getElementById('contact-form');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            const phone = this.querySelector('input[name="phone"]');
            const email = this.querySelector('input[name="email"]');
            
            // Phone validation
            if (phone && !isValidPhone(phone.value)) {
                e.preventDefault();
                showAlert('Пожалуйста, введите корректный номер телефона', 'danger');
                phone.focus();
                return;
            }
            
            // Email validation
            if (email && email.value && !isValidEmail(email.value)) {
                e.preventDefault();
                showAlert('Пожалуйста, введите корректный email адрес', 'danger');
                email.focus();
                return;
            }
        });
    }

    // Review form validation
    const reviewForm = document.getElementById('review-form');
    if (reviewForm) {
        reviewForm.addEventListener('submit', function(e) {
            const rating = this.querySelector('select[name="rating"]');
            const comment = this.querySelector('textarea[name="comment"]');
            
            if (rating && !rating.value) {
                e.preventDefault();
                showAlert('Пожалуйста, выберите оценку', 'danger');
                rating.focus();
                return;
            }
            
            if (comment && comment.value.trim().length < 10) {
                e.preventDefault();
                showAlert('Комментарий должен содержать минимум 10 символов', 'danger');
                comment.focus();
                return;
            }
        });
    }

    // Add to favorites functionality
    window.addToFavorites = function(propertyId) {
        const favorites = JSON.parse(localStorage.getItem('favorites') || '[]');
        
        if (favorites.includes(propertyId)) {
            favorites.splice(favorites.indexOf(propertyId), 1);
            showAlert('Объект удален из избранного', 'info');
        } else {
            favorites.push(propertyId);
            showAlert('Объект добавлен в избранное', 'success');
        }
        
        localStorage.setItem('favorites', JSON.stringify(favorites));
        updateFavoritesUI();
    };

    // Update favorites UI
    function updateFavoritesUI() {
        const favorites = JSON.parse(localStorage.getItem('favorites') || '[]');
        document.querySelectorAll('[onclick*="addToFavorites"]').forEach(btn => {
            const propertyId = btn.onclick.toString().match(/\d+/)[0];
            const icon = btn.querySelector('i');
            
            if (favorites.includes(parseInt(propertyId))) {
                icon.className = 'fas fa-heart me-2';
                btn.classList.add('btn-danger');
                btn.classList.remove('btn-outline-primary');
            } else {
                icon.className = 'far fa-heart me-2';
                btn.classList.remove('btn-danger');
                btn.classList.add('btn-outline-primary');
            }
        });
    }

    // Initialize favorites UI
    updateFavoritesUI();

    // Back to top button
    const backToTopBtn = document.createElement('button');
    backToTopBtn.innerHTML = '<i class="fas fa-arrow-up"></i>';
    backToTopBtn.className = 'btn btn-primary position-fixed';
    backToTopBtn.style.cssText = 'bottom: 20px; right: 20px; z-index: 1000; display: none; border-radius: 50%; width: 50px; height: 50px;';
    backToTopBtn.onclick = () => window.scrollTo({ top: 0, behavior: 'smooth' });
    document.body.appendChild(backToTopBtn);

    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            backToTopBtn.style.display = 'block';
        } else {
            backToTopBtn.style.display = 'none';
        }
    });
});

// Utility functions
function isValidPhone(phone) {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    return phoneRegex.test(phone.replace(/[\s\-\(\)]/g, ''));
}

function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Contact agent function
window.contactAgent = function(propertyId) {
    const modal = new bootstrap.Modal(document.getElementById('contactModal'));
    modal.show();
};

// Image gallery functionality
function initImageGallery() {
    const carousel = document.getElementById('propertyCarousel');
    if (carousel) {
        const indicators = carousel.querySelector('.carousel-indicators');
        const inner = carousel.querySelector('.carousel-inner');
        
        if (indicators && inner) {
            const items = inner.querySelectorAll('.carousel-item');
            items.forEach((item, index) => {
                const indicator = document.createElement('button');
                indicator.type = 'button';
                indicator.setAttribute('data-bs-target', '#propertyCarousel');
                indicator.setAttribute('data-bs-slide-to', index);
                indicator.className = index === 0 ? 'active' : '';
                indicator.setAttribute('aria-current', index === 0 ? 'true' : 'false');
                indicator.setAttribute('aria-label', `Slide ${index + 1}`);
                indicators.appendChild(indicator);
            });
        }
    }
}

// Initialize image gallery
initImageGallery();