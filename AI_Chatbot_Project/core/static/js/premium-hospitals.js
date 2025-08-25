/*
 * Premium Hospitals Management - Award-winning Interactive Experience
 * Designed for maximum user engagement and conversion optimization
 */

class PremiumHospitalsManager {
    constructor() {
        this.hospitals = [];
        this.filteredHospitals = [];
        this.currentView = 'grid';
        this.filters = {
            search: '',
            type: 'all',
            rating: 'all',
            sort: 'name'
        };
        this.currentPage = 1;
        this.hospitalsPerPage = 12;
        
        this.initializeEventListeners();
        this.initializeAnimations();
        this.initializePerformanceOptimizations();
    }

    // Initialize all event listeners
    initializeEventListeners() {
        // Search functionality with debouncing
        const searchInput = document.querySelector('.search-box input');
        if (searchInput) {
            let searchTimeout;
            searchInput.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    this.handleSearch(e.target.value);
                }, 300);
            });
        }

        // Filter controls
        const filterSelects = document.querySelectorAll('.filter-select');
        filterSelects.forEach(select => {
            select.addEventListener('change', (e) => {
                this.handleFilterChange(e.target.name, e.target.value);
            });
        });

        // View toggle buttons
        const viewButtons = document.querySelectorAll('.view-btn');
        viewButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.toggleView(e.target.dataset.view);
            });
        });

        // Card interactions
        this.initializeCardInteractions();

        // Modal functionality
        this.initializeModals();

        // Intersection Observer for scroll animations
        this.initializeScrollAnimations();

        // Keyboard shortcuts for accessibility
        this.initializeKeyboardShortcuts();
    }

    // Initialize card hover and click interactions
    initializeCardInteractions() {
        const hospitalCards = document.querySelectorAll('.hospital-card');
        console.log(`Found ${hospitalCards.length} hospital cards to initialize`);
        
        hospitalCards.forEach(card => {
            console.log('Initializing card:', card.dataset.hospitalId);
                // Smooth hover effect with micro-interactions
                card.addEventListener('mouseenter', (e) => {
                    this.animateCardHover(e.currentTarget, true);
                });

                card.addEventListener('mouseleave', (e) => {
                    this.animateCardHover(e.currentTarget, false);
                });

                // Quick view functionality
                const quickViewBtn = card.querySelector('.quick-view');
                if (quickViewBtn) {
                    quickViewBtn.addEventListener('click', (e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        const hospitalId = card.dataset.hospitalId;
                        this.showQuickView(hospitalId);
                    });
                }

                // Delete confirmation functionality
                const deleteBtn = card.querySelector('.btn-delete');
                if (deleteBtn) {
                    deleteBtn.addEventListener('click', (e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        
                        const hospitalName = card.querySelector('.hospital-name')?.textContent || 'Unknown Hospital';
                        const hospitalEmail = card.querySelector('.contact-item a[href^="mailto:"]')?.textContent || 'No email available';
                        const deleteUrl = deleteBtn.href;
                        
                        this.showDeleteConfirmation({
                            name: hospitalName,
                            email: hospitalEmail,
                            deleteUrl: deleteUrl
                        });
                    });
                }

                // Rating stars interaction
                const stars = card.querySelectorAll('.stars i');
                stars.forEach((star, index) => {
                    star.addEventListener('mouseenter', () => {
                        this.highlightStars(stars, index + 1);
                    });
                });

                card.querySelector('.stars')?.addEventListener('mouseleave', () => {
                    this.resetStars(stars);
                });
        });
    }

    // Animate card hover effects
    animateCardHover(card, isHovering) {
        const image = card.querySelector('.hospital-image img');
        const overlay = card.querySelector('.image-overlay');
        
        if (isHovering) {
            // Scale image slightly and show overlay
            if (image) {
                image.style.transform = 'scale(1.05)';
            }
            if (overlay) {
                overlay.style.opacity = '1';
            }
            
            // Add subtle shadow animation
            card.style.transform = 'translateY(-5px)';
            card.style.boxShadow = '0 20px 40px -10px rgba(0, 0, 0, 0.15)';
            
            // Animate specialty tags
            const specialtyTags = card.querySelectorAll('.specialty-tag');
            specialtyTags.forEach((tag, index) => {
                setTimeout(() => {
                    tag.style.transform = 'translateY(-2px)';
                    tag.style.backgroundColor = 'var(--primary-color)';
                    tag.style.color = 'white';
                }, index * 50);
            });
        } else {
            // Reset animations
            if (image) {
                image.style.transform = 'scale(1)';
            }
            if (overlay) {
                overlay.style.opacity = '0';
            }
            
            card.style.transform = 'translateY(0)';
            card.style.boxShadow = '0 4px 15px -3px rgba(0, 0, 0, 0.1)';
            
            // Reset specialty tags
            const specialtyTags = card.querySelectorAll('.specialty-tag');
            specialtyTags.forEach(tag => {
                tag.style.transform = 'translateY(0)';
                tag.style.backgroundColor = 'var(--neutral-100)';
                tag.style.color = 'var(--neutral-700)';
            });
        }
    }

    // Handle search functionality
    handleSearch(query) {
        this.filters.search = query.toLowerCase();
        this.filterAndDisplayHospitals();
        
        // Show search feedback
        this.showSearchFeedback(query);
    }

    // Handle filter changes
    handleFilterChange(filterName, filterValue) {
        this.filters[filterName] = filterValue;
        this.filterAndDisplayHospitals();
        
        // Animate filter change
        this.animateFilterChange(filterName);
    }

    // Filter and display hospitals based on current filters
    filterAndDisplayHospitals() {
        const hospitalsGrid = document.querySelector('.hospitals-grid');
        const allCards = document.querySelectorAll('.hospital-card');
        
        let visibleCount = 0;
        
        allCards.forEach(card => {
            const shouldShow = this.shouldShowCard(card);
            
            if (shouldShow) {
                this.showCard(card, visibleCount);
                visibleCount++;
            } else {
                this.hideCard(card);
            }
        });
        
        // Update results count
        this.updateResultsCount(visibleCount);
        
        // Show empty state if no results
        this.toggleEmptyState(visibleCount === 0);
    }

    // Determine if card should be shown based on filters
    shouldShowCard(card) {
        const hospitalName = card.querySelector('.hospital-name')?.textContent.toLowerCase() || '';
        const hospitalType = card.querySelector('.type-badge')?.textContent.toLowerCase() || '';
        const hospitalRating = parseFloat(card.querySelector('.rating-text')?.textContent) || 0;
        
        // Search filter
        if (this.filters.search && !hospitalName.includes(this.filters.search)) {
            return false;
        }
        
        // Type filter
        if (this.filters.type !== 'all' && !hospitalType.includes(this.filters.type)) {
            return false;
        }
        
        // Rating filter
        if (this.filters.rating !== 'all') {
            const minRating = parseFloat(this.filters.rating);
            if (hospitalRating < minRating) {
                return false;
            }
        }
        
        return true;
    }

    // Show card with animation
    showCard(card, index) {
        card.style.display = 'flex';
        
        // Stagger animation
        setTimeout(() => {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 50);
    }

    // Hide card with animation
    hideCard(card) {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.display = 'none';
        }, 200);
    }

    // Toggle view between grid and list
    toggleView(viewType) {
        this.currentView = viewType;
        
        const viewButtons = document.querySelectorAll('.view-btn');
        const hospitalsGrid = document.querySelector('.hospitals-grid');
        
        // Update button states
        viewButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.view === viewType);
        });
        
        // Update grid class
        if (viewType === 'list') {
            hospitalsGrid.classList.add('list-view');
        } else {
            hospitalsGrid.classList.remove('list-view');
        }
        
        // Animate view change
        this.animateViewChange(viewType);
    }

    // Initialize modal functionality
    initializeModals() {
        const modals = document.querySelectorAll('.modal');
        
        modals.forEach(modal => {
            // Close modal on overlay click
            const overlay = modal.querySelector('.modal-overlay');
            if (overlay) {
                overlay.addEventListener('click', () => {
                    this.closeModal(modal);
                });
            }
            
            // Close modal on close button click
            const closeBtn = modal.querySelector('.modal-close');
            if (closeBtn) {
                closeBtn.addEventListener('click', () => {
                    this.closeModal(modal);
                });
            }
            
            // Close modal on escape key
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape' && modal.classList.contains('active')) {
                    this.closeModal(modal);
                }
            });
        });
    }

    // Show quick view modal
    showQuickView(hospitalId) {
        // Create modal content dynamically
        const modalContent = this.generateQuickViewContent(hospitalId);
        this.showModal('quick-view-modal', modalContent);
    }

    // Show delete confirmation modal
    showDeleteConfirmation(hospitalData) {
        // Create or get the delete confirmation modal
        let modal = document.getElementById('deleteConfirmationModal');
        if (!modal) {
            modal = this.createDeleteConfirmationModal();
        }

        // Update modal content with hospital data
        this.updateDeleteModalContent(modal, hospitalData);

        // Show modal with animation
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
        
        setTimeout(() => {
            modal.classList.add('active');
        }, 10);
    }

    // Create delete confirmation modal
    createDeleteConfirmationModal() {
        const modal = document.createElement('div');
        modal.id = 'deleteConfirmationModal';
        modal.className = 'modal delete-confirmation-modal';
        modal.innerHTML = `
            <div class="modal-overlay"></div>
            <div class="modal-content">
                <div class="delete-confirmation-header">
                    <div class="delete-warning-icon">
                        <i class="fas fa-exclamation-triangle"></i>
                    </div>
                    <h3 class="delete-confirmation-title">Confirm Deletion</h3>
                </div>
                
                <div class="hospital-info-card">
                    <div class="hospital-avatar">
                        <span class="hospital-initial">H</span>
                    </div>
                    <div class="hospital-details">
                        <h4 class="hospital-name-display">Hospital Name</h4>
                        <p class="hospital-email-display">hospital@email.com</p>
                    </div>
                </div>
                
                <div class="delete-confirmation-message">
                    <p class="delete-warning-text">Are you sure you want to delete this hospital?</p>
                    <div class="delete-consequences-text">
                        This action is irreversible. All information, appointments, and records associated with this hospital will be permanently removed.
                    </div>
                </div>
                
                <div class="delete-confirmation-actions">
                    <button class="btn-cancel" onclick="window.premiumHospitalsManager.closeDeleteConfirmation()">
                        <i class="fas fa-times"></i>
                        Cancel
                    </button>
                    <button class="btn-delete-confirm" id="confirmDeleteBtn">
                        <i class="fas fa-trash"></i>
                        Delete Hospital
                    </button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // Initialize modal events
        const overlay = modal.querySelector('.modal-overlay');
        overlay.addEventListener('click', () => {
            this.closeDeleteConfirmation();
        });
        
        // Escape key handling
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && modal.classList.contains('active')) {
                this.closeDeleteConfirmation();
            }
        });
        
        return modal;
    }

    // Update delete modal content with hospital data
    updateDeleteModalContent(modal, hospitalData) {
        // Update hospital name
        const nameDisplay = modal.querySelector('.hospital-name-display');
        if (nameDisplay) {
            nameDisplay.textContent = hospitalData.name;
        }
        
        // Update hospital email
        const emailDisplay = modal.querySelector('.hospital-email-display');
        if (emailDisplay) {
            emailDisplay.textContent = hospitalData.email;
        }
        
        // Update avatar initial
        const avatarInitial = modal.querySelector('.hospital-initial');
        if (avatarInitial) {
            avatarInitial.textContent = hospitalData.name.charAt(0).toUpperCase();
        }
        
        // Set up delete confirmation button
        const confirmBtn = modal.querySelector('#confirmDeleteBtn');
        if (confirmBtn) {
            // Remove any existing event listeners
            const newConfirmBtn = confirmBtn.cloneNode(true);
            confirmBtn.parentNode.replaceChild(newConfirmBtn, confirmBtn);
            
            // Add new event listener
            newConfirmBtn.addEventListener('click', () => {
                this.executeHospitalDeletion(hospitalData.deleteUrl);
            });
        }
    }

    // Execute hospital deletion
    executeHospitalDeletion(deleteUrl) {
        // Show loading state
        const confirmBtn = document.querySelector('#confirmDeleteBtn');
        if (confirmBtn) {
            confirmBtn.innerHTML = `
                <i class="fas fa-spinner fa-spin"></i>
                Deleting...
            `;
            confirmBtn.disabled = true;
        }
        
        // Redirect to delete URL (Django will handle the actual deletion)
        window.location.href = deleteUrl;
    }

    // Close delete confirmation modal
    closeDeleteConfirmation() {
        const modal = document.getElementById('deleteConfirmationModal');
        if (modal) {
            modal.classList.remove('active');
            
            setTimeout(() => {
                modal.style.display = 'none';
                document.body.style.overflow = 'auto';
            }, 300);
        }
    }

    // Show modal with smooth animation
    showModal(modalId, content = null) {
        const modal = document.getElementById(modalId) || this.createModal(modalId);
        
        if (content) {
            const modalBody = modal.querySelector('.modal-body');
            if (modalBody) {
                modalBody.innerHTML = content;
            }
        }
        
        // Smooth show animation
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
        
        setTimeout(() => {
            modal.classList.add('active');
        }, 10);
    }

    // Close modal with smooth animation
    closeModal(modal) {
        modal.classList.remove('active');
        
        setTimeout(() => {
            modal.style.display = 'none';
            document.body.style.overflow = 'auto';
        }, 300);
    }

    // Initialize scroll animations
    initializeScrollAnimations() {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate-in');
                    
                    // Stagger animation for multiple elements
                    const siblings = Array.from(entry.target.parentElement?.children || []);
                    const index = siblings.indexOf(entry.target);
                    
                    entry.target.style.animationDelay = `${index * 100}ms`;
                }
            });
        }, observerOptions);

        // Observe all hospital cards
        document.querySelectorAll('.hospital-card').forEach(card => {
            observer.observe(card);
        });
    }

    // Initialize keyboard shortcuts for accessibility
    initializeKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Only if not in an input field
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
                return;
            }

            switch(e.key) {
                case '/':
                    e.preventDefault();
                    document.querySelector('.search-box input')?.focus();
                    break;
                case 'g':
                    if (e.ctrlKey || e.metaKey) {
                        e.preventDefault();
                        this.toggleView('grid');
                    }
                    break;
                case 'l':
                    if (e.ctrlKey || e.metaKey) {
                        e.preventDefault();
                        this.toggleView('list');
                    }
                    break;
            }
        });
    }

    // Initialize performance optimizations
    initializePerformanceOptimizations() {
        // Lazy load images
        this.initializeLazyLoading();
        
        // Virtual scrolling for large datasets
        this.initializeVirtualScrolling();
        
        // Preload critical resources
        this.preloadCriticalResources();
    }

    // Initialize lazy loading for images
    initializeLazyLoading() {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    const src = img.dataset.src;
                    
                    if (src) {
                        img.src = src;
                        img.classList.remove('lazy');
                        observer.unobserve(img);
                    }
                }
            });
        });

        document.querySelectorAll('img[data-src]').forEach(img => {
            imageObserver.observe(img);
        });
    }

    // Show toast notification
    showToast(message, type = 'success', duration = 3000) {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <div class="toast-content">
                <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'}"></i>
                <span>${message}</span>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        // Show toast
        setTimeout(() => toast.classList.add('active'), 100);
        
        // Hide toast
        setTimeout(() => {
            toast.classList.remove('active');
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }

    // Update results count
    updateResultsCount(count) {
        const resultsCount = document.querySelector('.results-count');
        if (resultsCount) {
            const total = document.querySelectorAll('.hospital-card').length;
            resultsCount.textContent = `Showing ${count} of ${total} hospitals`;
        }
    }

    // Show search feedback
    showSearchFeedback(query) {
        if (query.length > 2) {
            const resultsInfo = document.querySelector('.results-info');
            if (resultsInfo) {
                resultsInfo.classList.add('search-active');
            }
        }
    }

    // Animate filter change
    animateFilterChange(filterName) {
        const filterElement = document.querySelector(`[name="${filterName}"]`);
        if (filterElement) {
            filterElement.style.transform = 'scale(0.95)';
            setTimeout(() => {
                filterElement.style.transform = 'scale(1)';
            }, 150);
        }
    }

    // Toggle empty state
    toggleEmptyState(show) {
        let emptyState = document.querySelector('.empty-state');
        
        if (show && !emptyState) {
            emptyState = document.createElement('div');
            emptyState.className = 'empty-state';
            emptyState.innerHTML = `
                <i class="fas fa-hospital empty-icon"></i>
                <h3>No hospitals found</h3>
                <p>Try adjusting your search criteria or filters to find the hospitals you're looking for.</p>
                <button class="cta-primary" onclick="location.reload()">
                    <i class="fas fa-refresh"></i>
                    Reset Filters
                </button>
            `;
            
            document.querySelector('.hospitals-grid').appendChild(emptyState);
        } else if (!show && emptyState) {
            emptyState.remove();
        }
    }

    // Highlight stars on hover
    highlightStars(stars, rating) {
        stars.forEach((star, index) => {
            if (index < rating) {
                star.classList.add('highlighted');
            } else {
                star.classList.remove('highlighted');
            }
        });
    }

    // Reset stars
    resetStars(stars) {
        stars.forEach(star => {
            star.classList.remove('highlighted');
        });
    }

    // Animate view change
    animateViewChange(viewType) {
        const cards = document.querySelectorAll('.hospital-card');
        
        cards.forEach((card, index) => {
            card.style.opacity = '0';
            card.style.transform = 'scale(0.9)';
            
            setTimeout(() => {
                card.style.opacity = '1';
                card.style.transform = 'scale(1)';
            }, index * 50);
        });
    }

    // Generate quick view content
    generateQuickViewContent(hospitalId) {
        // This would typically fetch data from an API
        return `
            <div class="quick-view-content">
                <div class="hospital-quick-info">
                    <h3>Hospital Quick View</h3>
                    <p>Detailed information about the selected hospital...</p>
                </div>
                <div class="quick-actions">
                    <button class="btn btn-primary">Book Appointment</button>
                    <button class="btn btn-outline">View Full Details</button>
                </div>
            </div>
        `;
    }

    // Create modal dynamically
    createModal(modalId) {
        const modal = document.createElement('div');
        modal.id = modalId;
        modal.className = 'modal';
        modal.innerHTML = `
            <div class="modal-overlay"></div>
            <div class="modal-content">
                <div class="modal-header">
                    <h3>Hospital Details</h3>
                    <button class="modal-close">&times;</button>
                </div>
                <div class="modal-body"></div>
            </div>
        `;
        
        document.body.appendChild(modal);
        this.initializeModals(); // Re-initialize modal events
        
        return modal;
    }

    // Preload critical resources
    preloadCriticalResources() {
        const criticalImages = [
            '/static/images/hospital-placeholder.jpg',
            '/static/images/hero-bg.jpg'
        ];

        criticalImages.forEach(src => {
            const link = document.createElement('link');
            link.rel = 'preload';
            link.as = 'image';
            link.href = src;
            document.head.appendChild(link);
        });
    }

    // Initialize virtual scrolling for performance
    initializeVirtualScrolling() {
        // Implementation would depend on the number of hospitals
        // This is a placeholder for large datasets
    }

    // Initialize animations on page load
    initializeAnimations() {
        // Add CSS animation classes dynamically
        const style = document.createElement('style');
        style.textContent = `
            .animate-in {
                animation: slideUp 0.6s ease-out forwards;
            }
            
            .search-active .results-info h2::after {
                content: ' (filtered)';
                font-size: 0.8em;
                color: var(--primary-color);
            }
            
            .stars i.highlighted {
                color: var(--accent-light) !important;
                transform: scale(1.2);
                transition: all 0.2s ease;
            }
            
            .list-view .hospital-card {
                flex-direction: row;
                height: auto;
            }
            
            .list-view .hospital-image {
                width: 200px;
                height: auto;
                flex-shrink: 0;
            }
            
            @media (max-width: 768px) {
                .list-view .hospital-card {
                    flex-direction: column;
                }
                
                .list-view .hospital-image {
                    width: 100%;
                    height: 200px;
                }
            }
        `;
        document.head.appendChild(style);
    }
}

// Initialize the Premium Hospitals Manager
document.addEventListener('DOMContentLoaded', () => {
    console.log('Premium Hospitals Manager - Initializing...');
    window.premiumHospitalsManager = new PremiumHospitalsManager();
    console.log('Premium Hospitals Manager - Initialized successfully!');
    
    // Add loading screen management
    const loadingScreen = document.querySelector('.loading-screen');
    if (loadingScreen) {
        setTimeout(() => {
            loadingScreen.style.opacity = '0';
            setTimeout(() => {
                loadingScreen.remove();
            }, 500);
        }, 1000);
    }
    
    // Initialize smooth scrolling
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
});

// Global utility functions
window.hospitalUtils = {
    // Format rating display
    formatRating: (rating) => {
        return parseFloat(rating).toFixed(1);
    },
    
    // Generate star display
    generateStars: (rating) => {
        let stars = '';
        const fullStars = Math.floor(rating);
        const hasHalfStar = rating % 1 !== 0;
        
        for (let i = 0; i < fullStars; i++) {
            stars += '<i class="fas fa-star"></i>';
        }
        
        if (hasHalfStar) {
            stars += '<i class="fas fa-star-half-alt"></i>';
        }
        
        const emptyStars = 5 - Math.ceil(rating);
        for (let i = 0; i < emptyStars; i++) {
            stars += '<i class="far fa-star"></i>';
        }
        
        return stars;
    },
    
    // Format phone number
    formatPhone: (phone) => {
        return phone.replace(/(\d{3})(\d{3})(\d{4})/, '($1) $2-$3');
    },
    
    // Truncate text
    truncateText: (text, limit) => {
        if (text.length <= limit) return text;
        return text.substring(0, limit) + '...';
    }
};

// Performance monitoring
if ('performance' in window) {
    window.addEventListener('load', () => {
        setTimeout(() => {
            const perfData = performance.getEntriesByType('navigation')[0];
            const loadTime = perfData.loadEventEnd - perfData.loadEventStart;
            
            if (loadTime > 3000) {
                console.warn('Page load time is above optimal threshold');
            }
        }, 0);
    });
}

// Service Worker registration for PWA capabilities
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/static/js/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}
