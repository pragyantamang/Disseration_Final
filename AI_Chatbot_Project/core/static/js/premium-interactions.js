/**
 * Premium Healthcare Portal - Interactive Experience
 * Award-winning micro-interactions and smooth animations
 * Version: 2024.1.0
 * Author: Premium Design Team
 */

class PremiumPortal {
  constructor() {
    this.isLoaded = false;
    this.observers = new Map();
    this.counters = new Map();
    this.init();
  }

  /**
   * Initialize all premium interactions
   */
  init() {
    // Wait for DOM to be ready
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => this.setupPortal());
    } else {
      this.setupPortal();
    }
  }

  /**
   * Setup the premium portal experience
   */
  setupPortal() {
    this.setupLoader();
    this.setupScrollAnimations();
    this.setupCounters();
    this.setupParallax();
    this.setupInteractiveElements();
    this.setupFormEnhancements();
    this.setupPerformanceOptimizations();
    this.setupAccessibility();
    
    console.log('🚀 Premium Healthcare Portal Loaded Successfully!');
    this.isLoaded = true;
  }

  /**
   * Premium loading experience
   */
  setupLoader() {
    const loader = document.querySelector('.premium-loader');
    if (!loader) return;

    const progressBar = loader.querySelector('.loader-bar');
    const loadingText = loader.querySelector('.loader-text');

    // Simulate loading progress
    let progress = 0;
    const loadingMessages = [
      'Preparing your premium healthcare experience...',
      'Loading AI-powered diagnostics...',
      'Connecting to expert physicians...',
      'Optimizing for your device...',
      'Ready to transform your health journey!'
    ];

    const progressInterval = setInterval(() => {
      progress += Math.random() * 15 + 5;
      
      if (progress >= 100) {
        progress = 100;
        clearInterval(progressInterval);
        
        // Final message
        if (loadingText) {
          loadingText.textContent = loadingMessages[loadingMessages.length - 1];
        }
        
        // Hide loader after completion
        setTimeout(() => {
          loader.classList.add('hidden');
          setTimeout(() => {
            loader.style.display = 'none';
          }, 1000);
        }, 500);
      } else {
        // Update message based on progress
        const messageIndex = Math.min(
          Math.floor((progress / 100) * (loadingMessages.length - 1)),
          loadingMessages.length - 2
        );
        if (loadingText) {
          loadingText.textContent = loadingMessages[messageIndex];
        }
      }

      if (progressBar) {
        progressBar.style.width = `${Math.min(progress, 100)}%`;
      }
    }, 150);
  }

  /**
   * Setup smooth scroll animations
   */
  setupScrollAnimations() {
    const observerOptions = {
      threshold: 0.1,
      rootMargin: '0px 0px -50px 0px'
    };

    const animationObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const element = entry.target;
          const delay = parseInt(element.dataset.delay || '0');
          
          setTimeout(() => {
            element.classList.add('animate');
          }, delay);
          
          animationObserver.unobserve(element);
        }
      });
    }, observerOptions);

    // Observe all animatable elements
    document.querySelectorAll('.fade-in-up, .fade-in, .scale-in').forEach(el => {
      animationObserver.observe(el);
    });

    this.observers.set('animation', animationObserver);
  }

  /**
   * Setup animated counters
   */
  setupCounters() {
    const counterObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const counter = entry.target;
          this.animateCounter(counter);
          counterObserver.unobserve(counter);
        }
      });
    }, { threshold: 0.3 });

    document.querySelectorAll('[data-target]').forEach(counter => {
      counterObserver.observe(counter);
    });

    this.observers.set('counter', counterObserver);
  }

  /**
   * Animate a counter element
   */
  animateCounter(element) {
    const target = parseInt(element.dataset.target);
    const duration = parseInt(element.dataset.duration || '2000');
    const suffix = element.dataset.suffix || '';
    const prefix = element.dataset.prefix || '';
    
    let current = 0;
    const increment = target / (duration / 16);
    const startTime = Date.now();

    const updateCounter = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);
      
      // Easing function for smooth animation
      const easeOut = 1 - Math.pow(1 - progress, 3);
      current = target * easeOut;
      
      element.textContent = `${prefix}${Math.floor(current).toLocaleString()}${suffix}`;
      
      if (progress < 1) {
        requestAnimationFrame(updateCounter);
      } else {
        element.textContent = `${prefix}${target.toLocaleString()}${suffix}`;
      }
    };

    requestAnimationFrame(updateCounter);
  }

  /**
   * Setup parallax effects
   */
  setupParallax() {
    let ticking = false;
    
    const updateParallax = () => {
      const scrolled = window.pageYOffset;
      const rate = scrolled * -0.3;
      
      // Hero background parallax
      const heroBackground = document.querySelector('.hero-background');
      if (heroBackground) {
        heroBackground.style.transform = `translate3d(0, ${rate}px, 0)`;
      }

      // Floating elements
      const floatingElements = document.querySelectorAll('.floating-orbs, .floating-elements');
      floatingElements.forEach((element, index) => {
        const speed = 0.2 + (index * 0.1);
        element.style.transform = `translate3d(0, ${scrolled * speed}px, 0)`;
      });

      ticking = false;
    };

    window.addEventListener('scroll', () => {
      if (!ticking) {
        requestAnimationFrame(updateParallax);
        ticking = true;
      }
    });
  }

  /**
   * Setup interactive elements
   */
  setupInteractiveElements() {
    this.setupButtonInteractions();
    this.setupCardInteractions();
    this.setupTooltips();
    this.setupSmoothScrolling();
  }

  /**
   * Enhanced button interactions
   */
  setupButtonInteractions() {
    document.querySelectorAll('.btn-primary, .cta-button-primary').forEach(button => {
      button.addEventListener('click', (e) => {
        this.createRippleEffect(e, button);
      });

      // Add hover sound effect (optional)
      button.addEventListener('mouseenter', () => {
        button.style.transform = 'translateY(-2px) scale(1.02)';
      });

      button.addEventListener('mouseleave', () => {
        button.style.transform = 'translateY(0) scale(1)';
      });
    });
  }

  /**
   * Create ripple effect on button click
   */
  createRippleEffect(event, button) {
    const ripple = document.createElement('div');
    const rect = button.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const x = event.clientX - rect.left - size / 2;
    const y = event.clientY - rect.top - size / 2;

    ripple.style.cssText = `
      position: absolute;
      width: ${size}px;
      height: ${size}px;
      left: ${x}px;
      top: ${y}px;
      background: rgba(255, 255, 255, 0.3);
      border-radius: 50%;
      transform: scale(0);
      animation: ripple 0.6s linear;
      pointer-events: none;
      z-index: 1000;
    `;

    // Add ripple animation
    if (!document.querySelector('#ripple-style')) {
      const style = document.createElement('style');
      style.id = 'ripple-style';
      style.textContent = `
        @keyframes ripple {
          to {
            transform: scale(4);
            opacity: 0;
          }
        }
      `;
      document.head.appendChild(style);
    }

    button.style.position = 'relative';
    button.style.overflow = 'hidden';
    button.appendChild(ripple);

    setTimeout(() => {
      ripple.remove();
    }, 600);
  }

  /**
   * Enhanced card interactions
   */
  setupCardInteractions() {
    document.querySelectorAll('.feature-card, .testimonial-card, .stat-card').forEach(card => {
      card.addEventListener('mouseenter', (e) => {
        this.createCardGlow(e, card);
      });

      card.addEventListener('mousemove', (e) => {
        this.updateCardTilt(e, card);
      });

      card.addEventListener('mouseleave', (e) => {
        this.resetCardEffects(card);
      });
    });
  }

  /**
   * Create glow effect on card hover
   */
  createCardGlow(event, card) {
    const glow = card.querySelector('.card-glow') || document.createElement('div');
    glow.className = 'card-glow';
    glow.style.cssText = `
      position: absolute;
      inset: -2px;
      background: linear-gradient(45deg, transparent, rgba(59, 130, 246, 0.2), transparent);
      border-radius: inherit;
      z-index: -1;
      opacity: 0;
      transition: opacity 0.3s ease;
      pointer-events: none;
    `;

    if (!card.querySelector('.card-glow')) {
      card.appendChild(glow);
    }

    glow.style.opacity = '1';
  }

  /**
   * Update card tilt based on mouse position
   */
  updateCardTilt(event, card) {
    const rect = card.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    const centerX = rect.width / 2;
    const centerY = rect.height / 2;
    
    const rotateX = (y - centerY) / centerY * 10;
    const rotateY = (centerX - x) / centerX * 10;
    
    card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateZ(20px)`;
  }

  /**
   * Reset card effects
   */
  resetCardEffects(card) {
    card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateZ(0px)';
    
    const glow = card.querySelector('.card-glow');
    if (glow) {
      glow.style.opacity = '0';
      setTimeout(() => {
        glow.remove();
      }, 300);
    }
  }

  /**
   * Setup tooltips
   */
  setupTooltips() {
    document.querySelectorAll('[data-tooltip]').forEach(element => {
      element.addEventListener('mouseenter', (e) => {
        this.showTooltip(e, element);
      });

      element.addEventListener('mouseleave', () => {
        this.hideTooltip();
      });
    });
  }

  /**
   * Show tooltip
   */
  showTooltip(event, element) {
    const tooltipText = element.dataset.tooltip;
    const tooltip = document.createElement('div');
    
    tooltip.className = 'premium-tooltip';
    tooltip.textContent = tooltipText;
    tooltip.style.cssText = `
      position: absolute;
      background: rgba(0, 0, 0, 0.9);
      color: white;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 14px;
      white-space: nowrap;
      z-index: 10000;
      opacity: 0;
      transform: translateY(10px);
      transition: all 0.2s ease;
      pointer-events: none;
    `;

    document.body.appendChild(tooltip);

    const rect = element.getBoundingClientRect();
    tooltip.style.left = `${rect.left + rect.width / 2 - tooltip.offsetWidth / 2}px`;
    tooltip.style.top = `${rect.top - tooltip.offsetHeight - 10}px`;

    // Show with animation
    requestAnimationFrame(() => {
      tooltip.style.opacity = '1';
      tooltip.style.transform = 'translateY(0)';
    });

    this.activeTooltip = tooltip;
  }

  /**
   * Hide tooltip
   */
  hideTooltip() {
    if (this.activeTooltip) {
      this.activeTooltip.style.opacity = '0';
      this.activeTooltip.style.transform = 'translateY(10px)';
      
      setTimeout(() => {
        if (this.activeTooltip && this.activeTooltip.parentNode) {
          this.activeTooltip.remove();
        }
        this.activeTooltip = null;
      }, 200);
    }
  }

  /**
   * Setup smooth scrolling
   */
  setupSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', (e) => {
        e.preventDefault();
        const target = document.querySelector(anchor.getAttribute('href'));
        
        if (target) {
          const headerOffset = 80;
          const elementPosition = target.getBoundingClientRect().top;
          const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

          window.scrollTo({
            top: offsetPosition,
            behavior: 'smooth'
          });
        }
      });
    });
  }

  /**
   * Form enhancements
   */
  setupFormEnhancements() {
    document.querySelectorAll('input, textarea, select').forEach(field => {
      // Floating labels
      this.setupFloatingLabel(field);
      
      // Real-time validation
      this.setupRealTimeValidation(field);
      
      // Enhanced focus effects
      this.setupFocusEffects(field);
    });
  }

  /**
   * Setup floating label effect
   */
  setupFloatingLabel(field) {
    const wrapper = field.closest('.form-group');
    if (!wrapper) return;

    const label = wrapper.querySelector('label');
    if (!label) return;

    const checkFloat = () => {
      if (field.value || field === document.activeElement) {
        wrapper.classList.add('floating');
      } else {
        wrapper.classList.remove('floating');
      }
    };

    field.addEventListener('focus', checkFloat);
    field.addEventListener('blur', checkFloat);
    field.addEventListener('input', checkFloat);
    
    // Initial check
    checkFloat();
  }

  /**
   * Setup real-time validation
   */
  setupRealTimeValidation(field) {
    let validationTimeout;
    
    field.addEventListener('input', () => {
      clearTimeout(validationTimeout);
      validationTimeout = setTimeout(() => {
        this.validateField(field);
      }, 300);
    });
  }

  /**
   * Validate field
   */
  validateField(field) {
    const wrapper = field.closest('.form-group');
    if (!wrapper) return;

    let isValid = field.checkValidity();
    let message = '';

    // Custom validation rules
    if (field.type === 'email' && field.value) {
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      isValid = emailRegex.test(field.value);
      message = isValid ? '' : 'Please enter a valid email address';
    }

    if (field.type === 'tel' && field.value) {
      const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
      isValid = phoneRegex.test(field.value.replace(/\s/g, ''));
      message = isValid ? '' : 'Please enter a valid phone number';
    }

    // Update UI
    wrapper.classList.toggle('valid', isValid && field.value);
    wrapper.classList.toggle('invalid', !isValid && field.value);
    
    let errorElement = wrapper.querySelector('.field-error');
    if (message && !isValid) {
      if (!errorElement) {
        errorElement = document.createElement('div');
        errorElement.className = 'field-error';
        wrapper.appendChild(errorElement);
      }
      errorElement.textContent = message;
    } else if (errorElement) {
      errorElement.remove();
    }
  }

  /**
   * Setup enhanced focus effects
   */
  setupFocusEffects(field) {
    field.addEventListener('focus', () => {
      const wrapper = field.closest('.form-group');
      if (wrapper) {
        wrapper.classList.add('focused');
      }
    });

    field.addEventListener('blur', () => {
      const wrapper = field.closest('.form-group');
      if (wrapper) {
        wrapper.classList.remove('focused');
      }
    });
  }

  /**
   * Performance optimizations
   */
  setupPerformanceOptimizations() {
    // Lazy load images
    if ('IntersectionObserver' in window) {
      const imageObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            const img = entry.target;
            if (img.dataset.src) {
              img.src = img.dataset.src;
              img.classList.remove('lazy');
              imageObserver.unobserve(img);
            }
          }
        });
      });

      document.querySelectorAll('img[data-src]').forEach(img => {
        imageObserver.observe(img);
      });
    }

    // Preload critical resources
    this.preloadCriticalResources();
    
    // Setup resource hints
    this.setupResourceHints();
  }

  /**
   * Preload critical resources
   */
  preloadCriticalResources() {
    const criticalResources = [
      { href: '/static/css/premium-styles.css', as: 'style' },
      { href: '/static/css/premium-features.css', as: 'style' },
      { href: 'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap', as: 'style' }
    ];

    criticalResources.forEach(resource => {
      const link = document.createElement('link');
      link.rel = 'preload';
      link.href = resource.href;
      link.as = resource.as;
      if (resource.crossorigin) link.crossOrigin = resource.crossorigin;
      document.head.appendChild(link);
    });
  }

  /**
   * Setup resource hints
   */
  setupResourceHints() {
    const hints = [
      { rel: 'dns-prefetch', href: '//fonts.googleapis.com' },
      { rel: 'dns-prefetch', href: '//fonts.gstatic.com' },
      { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
      { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: true }
    ];

    hints.forEach(hint => {
      const link = document.createElement('link');
      link.rel = hint.rel;
      link.href = hint.href;
      if (hint.crossorigin) link.crossOrigin = 'anonymous';
      document.head.appendChild(link);
    });
  }

  /**
   * Accessibility enhancements
   */
  setupAccessibility() {
    // Enhanced keyboard navigation
    this.setupKeyboardNavigation();
    
    // ARIA live regions
    this.setupLiveRegions();
    
    // Focus management
    this.setupFocusManagement();
    
    // Screen reader announcements
    this.setupScreenReaderAnnouncements();
  }

  /**
   * Setup keyboard navigation
   */
  setupKeyboardNavigation() {
    document.addEventListener('keydown', (e) => {
      // Escape key handling
      if (e.key === 'Escape') {
        this.hideTooltip();
        // Close any modals or overlays
        document.querySelectorAll('.modal, .overlay').forEach(modal => {
          if (modal.classList.contains('active')) {
            modal.classList.remove('active');
          }
        });
      }

      // Enter key on buttons
      if (e.key === 'Enter' && e.target.matches('.btn-primary, .btn-secondary')) {
        e.target.click();
      }
    });
  }

  /**
   * Setup ARIA live regions
   */
  setupLiveRegions() {
    if (!document.querySelector('#live-region')) {
      const liveRegion = document.createElement('div');
      liveRegion.id = 'live-region';
      liveRegion.setAttribute('aria-live', 'polite');
      liveRegion.setAttribute('aria-atomic', 'true');
      liveRegion.style.cssText = `
        position: absolute;
        left: -10000px;
        width: 1px;
        height: 1px;
        overflow: hidden;
      `;
      document.body.appendChild(liveRegion);
    }
  }

  /**
   * Setup focus management
   */
  setupFocusManagement() {
    // Skip to main content link
    if (!document.querySelector('#skip-link')) {
      const skipLink = document.createElement('a');
      skipLink.id = 'skip-link';
      skipLink.href = '#main-content';
      skipLink.textContent = 'Skip to main content';
      skipLink.style.cssText = `
        position: absolute;
        top: -40px;
        left: 6px;
        background: #000;
        color: #fff;
        padding: 8px;
        text-decoration: none;
        z-index: 10000;
        border-radius: 4px;
        transition: top 0.2s ease;
      `;
      
      skipLink.addEventListener('focus', () => {
        skipLink.style.top = '6px';
      });
      
      skipLink.addEventListener('blur', () => {
        skipLink.style.top = '-40px';
      });
      
      document.body.insertBefore(skipLink, document.body.firstChild);
    }

    // Focus visible indicators
    document.addEventListener('mousedown', () => {
      document.body.classList.add('mouse-user');
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Tab') {
        document.body.classList.remove('mouse-user');
      }
    });
  }

  /**
   * Setup screen reader announcements
   */
  setupScreenReaderAnnouncements() {
    this.announce = (message, priority = 'polite') => {
      const liveRegion = document.querySelector('#live-region');
      if (liveRegion) {
        liveRegion.setAttribute('aria-live', priority);
        liveRegion.textContent = message;
        
        // Clear after announcement
        setTimeout(() => {
          liveRegion.textContent = '';
        }, 1000);
      }
    };
  }

  /**
   * Utility method to announce to screen readers
   */
  announceToScreenReader(message, priority = 'polite') {
    if (this.announce) {
      this.announce(message, priority);
    }
  }

  /**
   * Cleanup method
   */
  destroy() {
    // Clear all observers
    this.observers.forEach(observer => observer.disconnect());
    this.observers.clear();
    
    // Clear counters
    this.counters.clear();
    
    // Remove event listeners
    window.removeEventListener('scroll', this.updateParallax);
    
    // Hide tooltips
    this.hideTooltip();
    
    this.isLoaded = false;
  }
}

// Initialize the premium portal when the script loads
const premiumPortal = new PremiumPortal();

// Export for potential external use
if (typeof module !== 'undefined' && module.exports) {
  module.exports = PremiumPortal;
} else if (typeof window !== 'undefined') {
  window.PremiumPortal = PremiumPortal;
  window.premiumPortal = premiumPortal;
}

// Add premium form styles
const formStyles = document.createElement('style');
formStyles.textContent = `
  .form-group {
    position: relative;
    margin-bottom: 1.5rem;
  }

  .form-group input,
  .form-group textarea,
  .form-group select {
    width: 100%;
    padding: 1rem;
    border: 2px solid #e5e5e5;
    border-radius: 12px;
    font-size: 1rem;
    background: white;
    transition: all 0.3s ease;
  }

  .form-group label {
    position: absolute;
    left: 1rem;
    top: 1rem;
    background: white;
    padding: 0 0.5rem;
    color: #737373;
    transition: all 0.3s ease;
    pointer-events: none;
  }

  .form-group.floating label,
  .form-group.focused label {
    top: -0.5rem;
    left: 0.75rem;
    font-size: 0.875rem;
    color: #0284c7;
  }

  .form-group.focused input,
  .form-group.focused textarea,
  .form-group.focused select {
    border-color: #0284c7;
    box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.1);
  }

  .form-group.valid input,
  .form-group.valid textarea,
  .form-group.valid select {
    border-color: #10b981;
  }

  .form-group.invalid input,
  .form-group.invalid textarea,
  .form-group.invalid select {
    border-color: #ef4444;
  }

  .field-error {
    color: #ef4444;
    font-size: 0.875rem;
    margin-top: 0.5rem;
    animation: shake 0.3s ease-in-out;
  }

  @keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-5px); }
    75% { transform: translateX(5px); }
  }

  /* Accessibility improvements */
  body.mouse-user *:focus {
    outline: none;
  }

  body:not(.mouse-user) *:focus {
    outline: 2px solid #0284c7;
    outline-offset: 2px;
  }

  /* Lazy loading images */
  img.lazy {
    opacity: 0;
    transition: opacity 0.3s ease;
  }

  img:not(.lazy) {
    opacity: 1;
  }
`;

document.head.appendChild(formStyles);

console.log('✨ Premium Healthcare Portal JavaScript Loaded');
