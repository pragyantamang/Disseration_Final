/**
 * PREMIUM ADMIN DASHBOARD - JAVASCRIPT
 * Award-winning interactions and animations for top 1% user experience
 * Optimized for performance and accessibility
 */

class PremiumAdminDashboard {
  constructor() {
    this.isLoaded = false;
    this.observers = new Map();
    this.counters = new Map();
    this.init();
  }

  init() {
    this.setupEventListeners();
    this.initializeAnimations();
    this.initializeCounters();
    this.initializeTooltips();
    this.initializeProgressiveEnhancement();
    this.optimizePerformance();
    
    // Mark as loaded after initialization
    setTimeout(() => {
      this.isLoaded = true;
      document.body.classList.add('premium-loaded');
    }, 100);
  }

  /**
   * Setup all event listeners with debouncing for performance
   */
  setupEventListeners() {
    // Smooth scroll for internal links
    document.addEventListener('click', this.handleSmoothScroll.bind(this));
    
    // Optimize scroll performance with requestAnimationFrame
    let scrollTimeout;
    window.addEventListener('scroll', () => {
      if (scrollTimeout) {
        window.cancelAnimationFrame(scrollTimeout);
      }
      scrollTimeout = window.requestAnimationFrame(this.handleScroll.bind(this));
    });

    // Resize handler with debouncing
    let resizeTimeout;
    window.addEventListener('resize', () => {
      clearTimeout(resizeTimeout);
      resizeTimeout = setTimeout(this.handleResize.bind(this), 150);
    });

    // Enhanced keyboard navigation
    document.addEventListener('keydown', this.handleKeyboardNavigation.bind(this));

    // Focus management for accessibility
    document.addEventListener('focusin', this.handleFocusIn.bind(this));
    document.addEventListener('focusout', this.handleFocusOut.bind(this));
  }

  /**
   * Initialize intersection observer for smooth entrance animations
   */
  initializeAnimations() {
    if (!window.IntersectionObserver) return;

    const options = {
      threshold: 0.1,
      rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          this.animateElement(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, options);

    // Observe all animatable elements
    const animatableElements = document.querySelectorAll(
      '.premium-stat-card, .premium-activity-card, .premium-action-button'
    );

    animatableElements.forEach(el => {
      observer.observe(el);
    });

    this.observers.set('animation', observer);
  }

  /**
   * Animate element with smooth entrance effects
   */
  animateElement(element) {
    // Add entrance animation class
    element.classList.add('animate-in');
    
    // Trigger any custom animations
    if (element.classList.contains('premium-stat-card')) {
      this.animateStatCard(element);
    }

    // Create ripple effect for interactive elements
    if (element.classList.contains('premium-action-button')) {
      this.addRippleEffect(element);
    }
  }

  /**
   * Animate stat card with number counting effect
   */
  animateStatCard(card) {
    const valueElement = card.querySelector('.premium-stat-value');
    if (!valueElement) return;

    const finalValue = parseInt(valueElement.textContent) || 0;
    const duration = 2000;
    const startTime = performance.now();

    const animate = (currentTime) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      
      // Use easing function for smooth animation
      const easedProgress = this.easeOutExpo(progress);
      const currentValue = Math.floor(finalValue * easedProgress);
      
      valueElement.textContent = this.formatNumber(currentValue);

      if (progress < 1) {
        requestAnimationFrame(animate);
      } else {
        valueElement.textContent = this.formatNumber(finalValue);
        this.addSparkleEffect(card);
      }
    };

    requestAnimationFrame(animate);
  }

  /**
   * Add ripple effect to interactive elements
   */
  addRippleEffect(button) {
    button.addEventListener('click', (e) => {
      const ripple = document.createElement('span');
      const rect = button.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height);
      const x = e.clientX - rect.left - size / 2;
      const y = e.clientY - rect.top - size / 2;

      ripple.style.cssText = `
        position: absolute;
        width: ${size}px;
        height: ${size}px;
        left: ${x}px;
        top: ${y}px;
        background: rgba(255, 255, 255, 0.3);
        border-radius: 50%;
        transform: scale(0);
        animation: ripple 0.6s ease-out;
        pointer-events: none;
        z-index: 1;
      `;

      button.style.position = 'relative';
      button.style.overflow = 'hidden';
      button.appendChild(ripple);

      setTimeout(() => {
        ripple.remove();
      }, 600);
    });
  }

  /**
   * Add subtle sparkle effect to completed animations
   */
  addSparkleEffect(element) {
    const sparkles = document.createElement('div');
    sparkles.className = 'sparkles';
    
    for (let i = 0; i < 5; i++) {
      const sparkle = document.createElement('div');
      sparkle.className = 'sparkle';
      sparkle.style.cssText = `
        position: absolute;
        width: 4px;
        height: 4px;
        background: linear-gradient(45deg, #667eea, #764ba2);
        border-radius: 50%;
        animation: sparkle 1.5s ease-out ${i * 0.1}s;
        top: ${Math.random() * 100}%;
        left: ${Math.random() * 100}%;
        pointer-events: none;
        z-index: 10;
      `;
      sparkles.appendChild(sparkle);
    }

    element.style.position = 'relative';
    element.appendChild(sparkles);

    setTimeout(() => {
      sparkles.remove();
    }, 1500);
  }

  /**
   * Initialize animated counters for statistics
   */
  initializeCounters() {
    const counterElements = document.querySelectorAll('.premium-stat-value');
    
    counterElements.forEach(element => {
      const finalValue = parseInt(element.textContent) || 0;
      element.textContent = '0';
      this.counters.set(element, { current: 0, target: finalValue });
    });
    
    // Start real-time data updates
    this.initializeRealTimeUpdates();
  }

  /**
   * Initialize real-time data updates
   */
  initializeRealTimeUpdates() {
    // Update data every 30 seconds
    this.updateInterval = setInterval(() => {
      this.fetchRealTimeData();
    }, 30000);
    
    // Also update on page focus
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) {
        this.fetchRealTimeData();
      }
    });
  }

  /**
   * Fetch real-time data from the API
   */
  async fetchRealTimeData() {
    try {
      const response = await fetch('/admin-dashboard/api/', {
        method: 'GET',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
        },
        credentials: 'same-origin'
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      
      if (data.success) {
        this.updateDashboardData(data);
        this.showUpdateNotification('Dashboard updated with latest data');
      }
    } catch (error) {
      console.error('Failed to fetch real-time data:', error);
      this.showUpdateNotification('Failed to update data', 'error');
    }
  }

  /**
   * Update dashboard elements with new data
   */
  updateDashboardData(data) {
    const { core_stats, appointment_stats, today_stats, system } = data;
    
    // Update core statistics
    this.updateStatValue('total-users', core_stats.total_users);
    this.updateStatValue('total-doctors', core_stats.total_doctors);
    this.updateStatValue('total-appointments', core_stats.total_appointments);
    this.updateStatValue('total-hospitals', core_stats.total_hospitals);
    
    // Update appointment statistics
    this.updateStatValue('pending-appointments', appointment_stats.pending);
    this.updateStatValue('completed-appointments', appointment_stats.completed);
    this.updateStatValue('cancelled-appointments', appointment_stats.cancelled);
    this.updateStatValue('scheduled-appointments', appointment_stats.scheduled);
    
    // Update active users display
    const activeUsersElement = document.querySelector('[data-stat="active-users"]');
    if (activeUsersElement) {
      activeUsersElement.textContent = `${core_stats.total_active_users} active users`;
    }
    
    // Update last updated timestamp
    const lastUpdatedElement = document.querySelector('.last-updated');
    if (lastUpdatedElement) {
      lastUpdatedElement.textContent = `Last updated: ${system.last_updated}`;
    }
    
    // Update system uptime
    const uptimeElement = document.querySelector('.system-uptime');
    if (uptimeElement) {
      uptimeElement.textContent = `Uptime: ${system.uptime}`;
    }
  }

  /**
   * Update individual stat value with animation
   */
  updateStatValue(identifier, newValue) {
    const element = document.querySelector(`[data-stat-id="${identifier}"]`);
    if (!element) {
      // Fallback: try to find by class or other selectors
      const selectors = [
        `.premium-stat-value[data-stat="${identifier}"]`,
        `.premium-status-value[data-stat="${identifier}"]`,
        `#${identifier}`
      ];
      
      for (const selector of selectors) {
        const fallbackElement = document.querySelector(selector);
        if (fallbackElement) {
          this.animateValueChange(fallbackElement, newValue);
          return;
        }
      }
      
      console.warn(`Element not found for stat: ${identifier}`);
      return;
    }
    
    this.animateValueChange(element, newValue);
  }

  /**
   * Animate value change
   */
  animateValueChange(element, newValue) {
    const currentValue = parseInt(element.textContent) || 0;
    
    if (currentValue === newValue) {
      return; // No change needed
    }
    
    // Add update highlight
    element.classList.add('updating');
    
    // Animate the change
    const duration = 1000;
    const startTime = performance.now();
    const startValue = currentValue;
    const difference = newValue - startValue;
    
    const animate = (currentTime) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      
      const easedProgress = this.easeOutExpo(progress);
      const currentDisplayValue = Math.round(startValue + (difference * easedProgress));
      
      element.textContent = this.formatNumber(currentDisplayValue);
      
      if (progress < 1) {
        requestAnimationFrame(animate);
      } else {
        element.textContent = this.formatNumber(newValue);
        element.classList.remove('updating');
        
        // Add a subtle flash to indicate update
        element.classList.add('updated');
        setTimeout(() => {
          element.classList.remove('updated');
        }, 1000);
      }
    };
    
    requestAnimationFrame(animate);
  }

  /**
   * Show update notification
   */
  showUpdateNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `premium-notification premium-notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: ${type === 'success' ? '#10b981' : '#ef4444'};
      color: white;
      padding: 12px 20px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 500;
      z-index: 10000;
      transform: translateX(100%);
      transition: transform 0.3s ease;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    `;
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
      notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Remove after delay
    setTimeout(() => {
      notification.style.transform = 'translateX(100%)';
      setTimeout(() => {
        notification.remove();
      }, 300);
    }, 3000);
  }

  /**
   * Initialize tooltips for enhanced UX
   */
  initializeTooltips() {
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
      const tooltip = this.createTooltip(element.dataset.tooltip);
      
      element.addEventListener('mouseenter', (e) => {
        this.showTooltip(tooltip, e.target);
      });

      element.addEventListener('mouseleave', () => {
        this.hideTooltip(tooltip);
      });

      element.addEventListener('focus', (e) => {
        this.showTooltip(tooltip, e.target);
      });

      element.addEventListener('blur', () => {
        this.hideTooltip(tooltip);
      });
    });
  }

  /**
   * Create tooltip element
   */
  createTooltip(text) {
    const tooltip = document.createElement('div');
    tooltip.className = 'premium-tooltip';
    tooltip.textContent = text;
    tooltip.style.cssText = `
      position: absolute;
      background: rgba(0, 0, 0, 0.9);
      color: white;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 14px;
      font-weight: 500;
      pointer-events: none;
      z-index: 1000;
      opacity: 0;
      transform: translateY(8px);
      transition: opacity 0.2s ease, transform 0.2s ease;
      white-space: nowrap;
    `;
    
    document.body.appendChild(tooltip);
    return tooltip;
  }

  /**
   * Show tooltip with smooth animation
   */
  showTooltip(tooltip, target) {
    const rect = target.getBoundingClientRect();
    tooltip.style.left = `${rect.left + rect.width / 2}px`;
    tooltip.style.top = `${rect.top - tooltip.offsetHeight - 8}px`;
    tooltip.style.transform = 'translateX(-50%) translateY(0)';
    tooltip.style.opacity = '1';
  }

  /**
   * Hide tooltip
   */
  hideTooltip(tooltip) {
    tooltip.style.opacity = '0';
    tooltip.style.transform = 'translateX(-50%) translateY(8px)';
  }

  /**
   * Initialize progressive enhancement features
   */
  initializeProgressiveEnhancement() {
    // Add loading states
    this.initializeLoadingStates();
    
    // Enhance forms with real-time validation
    this.enhanceForms();
    
    // Add micro-interactions
    this.addMicroInteractions();
    
    // Initialize lazy loading for images
    this.initializeLazyLoading();
  }

  /**
   * Add loading states to interactive elements
   */
  initializeLoadingStates() {
    const buttons = document.querySelectorAll('.premium-action-button');
    
    buttons.forEach(button => {
      button.addEventListener('click', (e) => {
        if (button.href && !button.href.startsWith('javascript:')) {
          this.showLoadingState(button);
        }
      });
    });
  }

  /**
   * Show loading state on button
   */
  showLoadingState(button) {
    const originalText = button.innerHTML;
    button.innerHTML = `
      <div class="premium-loading">
        <div class="premium-spinner"></div>
        <span>Loading...</span>
      </div>
    `;
    
    button.disabled = true;
    button.style.pointerEvents = 'none';
    
    // Restore after navigation
    setTimeout(() => {
      button.innerHTML = originalText;
      button.disabled = false;
      button.style.pointerEvents = 'auto';
    }, 3000);
  }

  /**
   * Enhance forms with real-time validation
   */
  enhanceForms() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
      const inputs = form.querySelectorAll('input, textarea, select');
      
      inputs.forEach(input => {
        input.addEventListener('blur', () => this.validateField(input));
        input.addEventListener('input', () => this.clearValidationError(input));
      });
    });
  }

  /**
   * Validate form field
   */
  validateField(field) {
    const value = field.value.trim();
    const isValid = field.checkValidity();
    
    if (!isValid) {
      this.showFieldError(field, field.validationMessage);
    } else {
      this.showFieldSuccess(field);
    }
  }

  /**
   * Show field validation error
   */
  showFieldError(field, message) {
    field.classList.add('error');
    
    let errorElement = field.parentNode.querySelector('.field-error');
    if (!errorElement) {
      errorElement = document.createElement('div');
      errorElement.className = 'field-error';
      field.parentNode.appendChild(errorElement);
    }
    
    errorElement.textContent = message;
    errorElement.style.cssText = `
      color: #dc2626;
      font-size: 0.875rem;
      margin-top: 4px;
      animation: slideInDown 0.3s ease;
    `;
  }

  /**
   * Show field validation success
   */
  showFieldSuccess(field) {
    field.classList.remove('error');
    field.classList.add('success');
    
    const errorElement = field.parentNode.querySelector('.field-error');
    if (errorElement) {
      errorElement.remove();
    }
  }

  /**
   * Clear validation error
   */
  clearValidationError(field) {
    field.classList.remove('error', 'success');
    
    const errorElement = field.parentNode.querySelector('.field-error');
    if (errorElement) {
      errorElement.remove();
    }
  }

  /**
   * Add micro-interactions to enhance user experience
   */
  addMicroInteractions() {
    // Card hover effects
    const cards = document.querySelectorAll('.premium-stat-card, .premium-activity-card');
    
    cards.forEach(card => {
      card.addEventListener('mouseenter', () => {
        card.style.transform = 'translateY(-8px) scale(1.02)';
      });
      
      card.addEventListener('mouseleave', () => {
        card.style.transform = '';
      });
    });

    // Button press effects
    const buttons = document.querySelectorAll('.premium-action-button');
    
    buttons.forEach(button => {
      button.addEventListener('mousedown', () => {
        button.style.transform = 'translateY(-2px) scale(0.98)';
      });
      
      button.addEventListener('mouseup', () => {
        button.style.transform = 'translateY(-2px)';
      });
      
      button.addEventListener('mouseleave', () => {
        button.style.transform = '';
      });
    });
  }

  /**
   * Initialize lazy loading for better performance
   */
  initializeLazyLoading() {
    if (!window.IntersectionObserver) return;

    const images = document.querySelectorAll('img[data-src]');
    
    const imageObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const img = entry.target;
          img.src = img.dataset.src;
          img.removeAttribute('data-src');
          imageObserver.unobserve(img);
        }
      });
    });

    images.forEach(img => imageObserver.observe(img));
    this.observers.set('images', imageObserver);
  }

  /**
   * Handle smooth scrolling for internal links
   */
  handleSmoothScroll(e) {
    const target = e.target.closest('a');
    if (!target || !target.hash) return;

    const targetElement = document.querySelector(target.hash);
    if (!targetElement) return;

    e.preventDefault();
    
    targetElement.scrollIntoView({
      behavior: 'smooth',
      block: 'start'
    });
  }

  /**
   * Handle scroll events for header transparency and parallax effects
   */
  handleScroll() {
    const scrollY = window.scrollY;
    const header = document.querySelector('.premium-header');
    
    if (header) {
      if (scrollY > 50) {
        header.style.background = 'rgba(255, 255, 255, 0.95)';
        header.style.backdropFilter = 'blur(20px) saturate(180%)';
      } else {
        header.style.background = 'rgba(255, 255, 255, 0.95)';
      }
    }

    // Parallax effect for background elements
    const parallaxElements = document.querySelectorAll('[data-parallax]');
    
    parallaxElements.forEach(element => {
      const speed = parseFloat(element.dataset.parallax) || 0.5;
      const yPos = -(scrollY * speed);
      element.style.transform = `translateY(${yPos}px)`;
    });
  }

  /**
   * Handle window resize events
   */
  handleResize() {
    // Update any size-dependent calculations
    this.updateLayoutCalculations();
    
    // Refresh observers if needed
    this.refreshObservers();
  }

  /**
   * Update layout calculations on resize
   */
  updateLayoutCalculations() {
    // Update container dimensions if needed
    const containers = document.querySelectorAll('.premium-dashboard');
    containers.forEach(container => {
      container.style.setProperty('--viewport-width', `${window.innerWidth}px`);
      container.style.setProperty('--viewport-height', `${window.innerHeight}px`);
    });
  }

  /**
   * Refresh intersection observers
   */
  refreshObservers() {
    this.observers.forEach(observer => {
      observer.disconnect();
    });
    
    // Reinitialize observers
    this.initializeAnimations();
    this.initializeLazyLoading();
  }

  /**
   * Enhanced keyboard navigation for accessibility
   */
  handleKeyboardNavigation(e) {
    if (e.key === 'Tab') {
      document.body.classList.add('keyboard-navigation');
    }
    
    if (e.key === 'Escape') {
      // Close any open modals or dropdowns
      this.closeAllOverlays();
    }
  }

  /**
   * Handle focus events for accessibility
   */
  handleFocusIn(e) {
    e.target.classList.add('focused');
  }

  /**
   * Handle focus out events
   */
  handleFocusOut(e) {
    e.target.classList.remove('focused');
  }

  /**
   * Close all overlay elements
   */
  closeAllOverlays() {
    const overlays = document.querySelectorAll('.modal, .dropdown, .tooltip');
    overlays.forEach(overlay => {
      overlay.classList.remove('active', 'open');
    });
  }

  /**
   * Optimize performance with various techniques
   */
  optimizePerformance() {
    // Preload critical resources
    this.preloadCriticalResources();
    
    // Optimize animations for 60fps
    this.optimizeAnimations();
    
    // Implement virtual scrolling for large lists
    this.implementVirtualScrolling();
    
    // Add service worker for caching (if supported)
    this.registerServiceWorker();
  }

  /**
   * Preload critical resources
   */
  preloadCriticalResources() {
    const criticalFonts = [
      '/static/fonts/Inter-Regular.woff2',
      '/static/fonts/Poppins-SemiBold.woff2'
    ];
    
    criticalFonts.forEach(fontUrl => {
      const link = document.createElement('link');
      link.rel = 'preload';
      link.as = 'font';
      link.href = fontUrl;
      link.crossOrigin = 'anonymous';
      document.head.appendChild(link);
    });
  }

  /**
   * Optimize animations for smooth 60fps performance
   */
  optimizeAnimations() {
    // Use CSS transforms instead of changing layout properties
    const style = document.createElement('style');
    style.textContent = `
      .animate-in {
        animation: fadeInUp 0.6s cubic-bezier(0.4, 0, 0.2, 1) forwards;
      }
      
      @keyframes fadeInUp {
        from {
          opacity: 0;
          transform: translate3d(0, 30px, 0);
        }
        to {
          opacity: 1;
          transform: translate3d(0, 0, 0);
        }
      }
      
      @keyframes ripple {
        to {
          transform: scale(2);
          opacity: 0;
        }
      }
      
      @keyframes sparkle {
        0% {
          transform: scale(0) rotate(0deg);
          opacity: 1;
        }
        50% {
          transform: scale(1) rotate(180deg);
          opacity: 0.8;
        }
        100% {
          transform: scale(0) rotate(360deg);
          opacity: 0;
        }
      }
      
      @keyframes slideInDown {
        from {
          transform: translateY(-10px);
          opacity: 0;
        }
        to {
          transform: translateY(0);
          opacity: 1;
        }
      }
    `;
    document.head.appendChild(style);
  }

  /**
   * Implement virtual scrolling for large data sets
   */
  implementVirtualScrolling() {
    const largeContainers = document.querySelectorAll('[data-virtual-scroll]');
    
    largeContainers.forEach(container => {
      // Implementation would depend on specific requirements
      // This is a placeholder for virtual scrolling logic
      console.log('Virtual scrolling initialized for:', container);
    });
  }

  /**
   * Register service worker for caching
   */
  registerServiceWorker() {
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/static/js/sw.js')
        .then(registration => {
          console.log('SW registered successfully');
        })
        .catch(error => {
          console.log('SW registration failed');
        });
    }
  }

  /**
   * Utility functions
   */
  
  /**
   * Ease out expo function for smooth animations
   */
  easeOutExpo(t) {
    return t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
  }

  /**
   * Format numbers with appropriate separators
   */
  formatNumber(num) {
    return new Intl.NumberFormat('en-US').format(num);
  }

  /**
   * Throttle function calls for performance
   */
  throttle(func, delay) {
    let inThrottle;
    return function() {
      const args = arguments;
      const context = this;
      if (!inThrottle) {
        func.apply(context, args);
        inThrottle = true;
        setTimeout(() => inThrottle = false, delay);
      }
    };
  }

  /**
   * Debounce function calls for performance
   */
  debounce(func, delay) {
    let debounceTimer;
    return function() {
      const context = this;
      const args = arguments;
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => func.apply(context, args), delay);
    };
  }

  /**
   * Clean up resources when needed
   */
  destroy() {
    // Disconnect all observers
    this.observers.forEach(observer => observer.disconnect());
    this.observers.clear();
    
    // Clear counters
    this.counters.clear();
    
    // Remove event listeners
    document.removeEventListener('click', this.handleSmoothScroll);
    window.removeEventListener('scroll', this.handleScroll);
    window.removeEventListener('resize', this.handleResize);
  }
}

// Initialize dashboard when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  window.premiumDashboard = new PremiumAdminDashboard();
});

// Add CSS animation keyframes
const animationStyles = document.createElement('style');
animationStyles.textContent = `
  .premium-loaded .premium-stat-card,
  .premium-loaded .premium-activity-card {
    opacity: 1;
    transform: translateY(0);
  }
  
  .keyboard-navigation *:focus {
    outline: 3px solid rgba(66, 153, 225, 0.5) !important;
    outline-offset: 2px !important;
  }
  
  .field-error {
    animation: slideInDown 0.3s ease;
  }
  
  .focused {
    position: relative;
    z-index: 1;
  }
  
  @keyframes pulse {
    0%, 100% {
      opacity: 1;
    }
    50% {
      opacity: 0.7;
    }
  }
  
  .loading-pulse {
    animation: pulse 1.5s ease-in-out infinite;
  }
`;
document.head.appendChild(animationStyles);
