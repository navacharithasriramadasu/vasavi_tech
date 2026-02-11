// Government Portal JavaScript - ILRS

// ====== GLOBAL VARIABLES ======
let isFeaturePhone = false;
let currentLanguage = 'en';
let accessibilityMode = false;

// ====== INITIALIZATION ======
document.addEventListener('DOMContentLoaded', function() {
    initializePortal();
    setupEventListeners();
    detectDeviceType();
    loadUserPreferences();
});

// ====== PORTAL INITIALIZATION ======
function initializePortal() {
    // Check if user is logged in
    checkUserSession();
    
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize popovers
    initializePopovers();
    
    // Setup language detection
    detectLanguage();
    
    // Setup accessibility
    setupAccessibility();
    
    // Initialize feature phone mode
    initializeFeaturePhoneMode();
    
    // Setup form validations
    setupFormValidations();
    
    // Initialize loading states
    initializeLoadingStates();
}

// ====== FEATURE PHONE DETECTION ======
function detectDeviceType() {
    const userAgent = navigator.userAgent.toLowerCase();
    const isMobile = /android|webos|iphone|ipad|ipod|blackberry|iemobile|opera mini/i.test(userAgent);
    const hasTouchScreen = 'ontouchstart' in window || navigator.maxTouchPoints > 0;
    const smallScreen = window.innerWidth <= 480;
    
    // Check for feature phone characteristics
    const hasLimitedBrowser = /nokia|samsung|lg|sonyericsson|motorola|alcatel|zte|huawei/i.test(userAgent);
    const hasNoJavaScript = typeof window === 'undefined';
    
    isFeaturePhone = isMobile && hasTouchScreen && smallScreen && hasLimitedBrowser;
    
    if (isFeaturePhone) {
        document.body.classList.add('feature-phone');
        initializeFeaturePhoneUI();
    }
}

// ====== FEATURE PHONE UI ======
function initializeFeaturePhoneUI() {
    // Simplify navigation
    simplifyNavigation();
    
    // Optimize forms for feature phones
    optimizeFormsForFeaturePhone();
    
    // Setup USSD/IVR integration
    setupFeaturePhoneIntegration();
    
    // Load feature phone specific styles
    loadFeaturePhoneStyles();
}

function simplifyNavigation() {
    const nav = document.querySelector('.govt-nav');
    if (nav) {
        // Create simplified navigation
        nav.innerHTML = `
            <div class="feature-phone-nav">
                <button class="nav-btn" onclick="showMainMenu()">
                    <i class="fas fa-bars"></i> Menu
                </button>
                <button class="nav-btn" onclick="showSearch()">
                    <i class="fas fa-search"></i> Search
                </button>
                <button class="nav-btn" onclick="showHelp()">
                    <i class="fas fa-phone"></i> Help
                </button>
            </div>
        `;
    }
}

function optimizeFormsForFeaturePhone() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        // Add feature phone specific attributes
        form.setAttribute('autocomplete', 'on');
        form.setAttribute('autocorrect', 'off');
        form.setAttribute('autocapitalize', 'off');
        form.setAttribute('spellcheck', 'false');
        
        // Optimize input fields
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.setAttribute('inputmode', 'numeric');
            input.setAttribute('pattern', '[0-9]*');
            
            // Add feature phone specific classes
            input.classList.add('feature-phone-input');
        });
    });
}

function setupFeaturePhoneIntegration() {
    // Setup USSD integration
    setupUSSDIntegration();
    
    // Setup IVR integration
    setupIVRIntegration();
    
    // Setup SMS integration
    setupSMSIntegration();
}

function setupUSSDIntegration() {
    // Create USSD menu system
    window.ussdMenu = {
        main: {
            title: 'ILRS Main Menu',
            options: [
                { key: '1', text: 'Search Land Records', action: 'showSearch' },
                { key: '2', text: 'Apply for Mutation', action: 'showMutation' },
                { key: '3', text: 'Get Certificate', action: 'showCertificates' },
                { key: '4', text: 'Help & Support', action: 'showHelp' },
                { key: '0', text: 'Exit', action: 'exit' }
            ]
        }
    };
}

function setupIVRIntegration() {
    // Setup IVR call functionality
    window.ivrSystem = {
        callNumber: '1800-123-4567',
        initiateCall: function() {
            window.location.href = 'tel:' + this.callNumber;
        },
        getIVRMenu: function() {
            return {
                welcome: 'Welcome to ILRS. Press 1 for English, 2 for Hindi',
                main: 'Press 1 for Search, 2 for Mutation, 3 for Certificates, 4 for Help'
            };
        }
    };
}

function setupSMSIntegration() {
    // Setup SMS functionality
    window.smsSystem = {
        sendSMS: function(number, message) {
            // In production, this would call the SMS gateway
            console.log('SMS to:', number, 'Message:', message);
            return true;
        },
        getSMSTemplates: function() {
            return {
                search: 'SEARCH <ULPID>',
                mutation: 'MUTATION <APPLICATION_ID>',
                certificate: 'CERT <CERTIFICATE_ID>'
            };
        }
    };
}

// ====== LANGUAGE DETECTION ======
function detectLanguage() {
    const savedLanguage = localStorage.getItem('ilrs_language');
    const browserLanguage = navigator.language || navigator.userLanguage;
    
    if (savedLanguage) {
        currentLanguage = savedLanguage;
    } else {
        // Detect from browser or default to English
        if (browserLanguage.includes('hi')) {
            currentLanguage = 'hi';
        } else if (browserLanguage.includes('te')) {
            currentLanguage = 'te';
        } else if (browserLanguage.includes('ta')) {
            currentLanguage = 'ta';
        } else if (browserLanguage.includes('kn')) {
            currentLanguage = 'kn';
        } else if (browserLanguage.includes('ml')) {
            currentLanguage = 'ml';
        } else {
            currentLanguage = 'en';
        }
    }
    
    applyLanguage(currentLanguage);
}

function applyLanguage(language) {
    // Apply language to the interface
    document.documentElement.lang = language;
    
    // Update language selector
    const langSelector = document.getElementById('languageDropdown');
    if (langSelector) {
        const langText = langSelector.querySelector('.d-none');
        if (langText) {
            const langNames = {
                'en': 'English',
                'hi': 'हिन्दी',
                'te': 'తెలుగు',
                'ta': 'தமிழ்',
                'kn': 'ಕನ್ನಡ',
                'ml': 'മലയാളം'
            };
            langText.textContent = langNames[language] || 'English';
        }
    }
    
    // Load language-specific content
    loadLanguageContent(language);
}

function loadLanguageContent(language) {
    // Load translations
    const translations = {
        'en': {
            'home': 'Home',
            'search': 'Search',
            'services': 'Services',
            'help': 'Help',
            'login': 'Login',
            'logout': 'Logout'
        },
        'hi': {
            'home': 'होम',
            'search': 'खोजें',
            'services': 'सेवाएं',
            'help': 'सहायता',
            'login': 'लॉगिन',
            'logout': 'लॉगआउट'
        },
        'te': {
            'home': 'హోమ్',
            'search': 'వెతకండి',
            'services': 'సేవలు',
            'help': 'సహాయం',
            'login': 'లాగిన్',
            'logout': 'లాగ్అవుట్'
        }
        // Add more languages as needed
    };
    
    // Apply translations to UI elements
    const langData = translations[language] || translations['en'];
    
    document.querySelectorAll('[data-translate]').forEach(element => {
        const key = element.getAttribute('data-translate');
        if (langData[key]) {
            element.textContent = langData[key];
        }
    });
}

// ====== ACCESSIBILITY ======
function setupAccessibility() {
    // Setup keyboard navigation
    setupKeyboardNavigation();
    
    // Setup screen reader support
    setupScreenReaderSupport();
    
    // Setup high contrast mode
    setupHighContrastMode();
    
    // Setup font size controls
    setupFontSizeControls();
}

function setupKeyboardNavigation() {
    // Add keyboard navigation for all interactive elements
    document.addEventListener('keydown', function(e) {
        // Handle escape key
        if (e.key === 'Escape') {
            closeModals();
        }
        
        // Handle tab navigation
        if (e.key === 'Tab') {
            // Ensure focus is visible
            document.body.classList.add('keyboard-nav');
        }
    });
    
    // Remove keyboard-nav class on mouse click
    document.addEventListener('mousedown', function() {
        document.body.classList.remove('keyboard-nav');
    });
}

function setupScreenReaderSupport() {
    // Add ARIA labels to interactive elements
    const interactiveElements = document.querySelectorAll('button, a, input, select, textarea');
    interactiveElements.forEach(element => {
        if (!element.getAttribute('aria-label')) {
            const text = element.textContent || element.getAttribute('placeholder') || '';
            if (text) {
                element.setAttribute('aria-label', text);
            }
        }
    });
    
    // Add live regions for dynamic content
    const liveRegion = document.createElement('div');
    liveRegion.setAttribute('aria-live', 'polite');
    liveRegion.setAttribute('aria-atomic', 'true');
    liveRegion.className = 'sr-only';
    liveRegion.id = 'live-region';
    document.body.appendChild(liveRegion);
}

function setupHighContrastMode() {
    const contrastToggle = document.getElementById('contrastToggle');
    if (contrastToggle) {
        contrastToggle.addEventListener('change', function(e) {
            if (e.target.checked) {
                document.body.classList.add('high-contrast');
            } else {
                document.body.classList.remove('high-contrast');
            }
        });
    }
}

function setupFontSizeControls() {
    const fontSizeSelect = document.getElementById('fontSize');
    if (fontSizeSelect) {
        fontSizeSelect.addEventListener('change', function(e) {
            changeFontSize(e.target.value);
        });
    }
}

function changeFontSize(size) {
    document.body.classList.remove('font-normal', 'font-large', 'font-extra-large');
    document.body.classList.add('font-' + size);
    localStorage.setItem('ilrs_font_size', size);
}

// ====== FORM VALIDATIONS ======
function setupFormValidations() {
    // Setup ULPID validation
    setupULPIDValidation();
    
    // Setup mobile number validation
    setupMobileValidation();
    
    // Setup Aadhaar validation
    setupAadhaarValidation();
    
    // Setup form submission
    setupFormSubmission();
}

function setupULPIDValidation() {
    const ulpidInputs = document.querySelectorAll('input[name="ulpid"]');
    ulpidInputs.forEach(input => {
        input.addEventListener('input', function() {
            validateULPID(this);
        });
    });
}

function validateULPID(input) {
    const ulpid = input.value.trim();
    const ulpidPattern = /^[A-Z]{2}-[A-Z]{3}-\d{3}-\d{2}-\d{3}-\d{3}-[A-Z0-9]{8}$/;
    
    if (ulpid === '') {
        input.classList.remove('is-valid', 'is-invalid');
        return false;
    }
    
    if (ulpidPattern.test(ulpid)) {
        input.classList.remove('is-invalid');
        input.classList.add('is-valid');
        return true;
    } else {
        input.classList.remove('is-valid');
        input.classList.add('is-invalid');
        return false;
    }
}

function setupMobileValidation() {
    const mobileInputs = document.querySelectorAll('input[name="mobile"], input[name="owner_mobile"]');
    mobileInputs.forEach(input => {
        input.addEventListener('input', function() {
            validateMobile(this);
        });
    });
}

function validateMobile(input) {
    const mobile = input.value.trim();
    const mobilePattern = /^[6-9]\d{9}$/;
    
    if (mobile === '') {
        input.classList.remove('is-valid', 'is-invalid');
        return false;
    }
    
    if (mobilePattern.test(mobile)) {
        input.classList.remove('is-invalid');
        input.classList.add('is-valid');
        return true;
    } else {
        input.classList.remove('is-valid');
        input.classList.add('is-invalid');
        return false;
    }
}

function setupAadhaarValidation() {
    const aadhaarInputs = document.querySelectorAll('input[name="aadhaar"], input[name="owner_aadhaar"]');
    aadhaarInputs.forEach(input => {
        input.addEventListener('input', function() {
            validateAadhaar(this);
        });
    });
}

function validateAadhaar(input) {
    const aadhaar = input.value.trim();
    const aadhaarPattern = /^\d{12}$/;
    
    if (aadhaar === '') {
        input.classList.remove('is-valid', 'is-invalid');
        return false;
    }
    
    if (aadhaarPattern.test(aadhaar)) {
        input.classList.remove('is-invalid');
        input.classList.add('is-valid');
        return true;
    } else {
        input.classList.remove('is-valid');
        input.classList.add('is-invalid');
        return false;
    }
}

function setupFormSubmission() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(form)) {
                e.preventDefault();
                return false;
            }
            
            showLoading();
            return true;
        });
    });
}

function validateForm(form) {
    let isValid = true;
    
    // Check all required fields
    const requiredFields = form.querySelectorAll('[required]');
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    
    // Check specific validations
    const ulpidInput = form.querySelector('input[name="ulpid"]');
    if (ulpidInput && !validateULPID(ulpidInput)) {
        isValid = false;
    }
    
    const mobileInput = form.querySelector('input[name="mobile"], input[name="owner_mobile"]');
    if (mobileInput && mobileInput.value && !validateMobile(mobileInput)) {
        isValid = false;
    }
    
    const aadhaarInput = form.querySelector('input[name="aadhaar"], input[name="owner_aadhaar"]');
    if (aadhaarInput && aadhaarInput.value && !validateAadhaar(aadhaarInput)) {
        isValid = false;
    }
    
    if (!isValid) {
        showError('Please correct the errors in the form');
    }
    
    return isValid;
}

// ====== LOADING STATES ======
function initializeLoadingStates() {
    // Setup loading overlay
    const loadingOverlay = document.getElementById('loadingOverlay');
    if (loadingOverlay) {
        loadingOverlay.addEventListener('click', function(e) {
            e.preventDefault();
        });
    }
}

function showLoading(message = 'Please wait...') {
    const loadingOverlay = document.getElementById('loadingOverlay');
    const loadingText = document.querySelector('.loading-text');
    
    if (loadingOverlay) {
        if (loadingText) {
            loadingText.textContent = message;
        }
        loadingOverlay.style.display = 'flex';
    }
}

function hideLoading() {
    const loadingOverlay = document.getElementById('loadingOverlay');
    if (loadingOverlay) {
        loadingOverlay.style.display = 'none';
    }
}

// ====== MODAL FUNCTIONS ======
function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    }
}

function hideModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        const bsModal = bootstrap.Modal.getInstance(modal);
        if (bsModal) {
            bsModal.hide();
        }
    }
}

function closeModals() {
    const modals = document.querySelectorAll('.modal.show');
    modals.forEach(modal => {
        const bsModal = bootstrap.Modal.getInstance(modal);
        if (bsModal) {
            bsModal.hide();
        }
    });
}

// ====== ERROR AND SUCCESS MESSAGES ======
function showError(message, title = 'Error') {
    const errorModal = document.getElementById('errorModal');
    const errorMessage = document.getElementById('errorMessage');
    const errorTitle = document.getElementById('errorModalLabel');
    
    if (errorModal && errorMessage) {
        errorMessage.innerHTML = message;
        if (errorTitle) {
            errorTitle.textContent = title;
        }
        showModal('errorModal');
    } else {
        // Fallback to alert
        alert(title + ': ' + message);
    }
}

function showSuccess(message, title = 'Success') {
    const successModal = document.getElementById('successModal');
    const successMessage = document.getElementById('successMessage');
    const successTitle = document.getElementById('successModalLabel');
    
    if (successModal && successMessage) {
        successMessage.innerHTML = message;
        if (successTitle) {
            successTitle.textContent = title;
        }
        showModal('successModal');
    } else {
        // Fallback to alert
        alert(title + ': ' + message);
    }
}

// ====== API FUNCTIONS ======
async function apiCall(url, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            }
        };
        
        if (data && method !== 'GET') {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(url, options);
        const result = await response.json();
        
        if (response.ok) {
            return result;
        } else {
            throw new Error(result.message || 'Request failed');
        }
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

function getCSRFToken() {
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
    return csrfToken ? csrfToken.value : '';
}

// ====== USER SESSION ======
function checkUserSession() {
    // Check if user is logged in
    const userMenu = document.getElementById('userDropdown');
    const loginButton = document.querySelector('a[href*="login"]');
    
    if (userMenu) {
        // User is logged in
        if (loginButton) {
            loginButton.style.display = 'none';
        }
    } else {
        // User is not logged in
        if (loginButton) {
            loginButton.style.display = 'block';
        }
    }
}

// ====== EVENT LISTENERS ======
function setupEventListeners() {
    // Setup language change
    const languageLinks = document.querySelectorAll('[href*="lang="]');
    languageLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const lang = this.getAttribute('href').split('lang=')[1];
            changeLanguage(lang);
        });
    });
    
    // Setup accessibility toggle
    const accessibilityBtn = document.querySelector('[onclick="toggleAccessibility()"]');
    if (accessibilityBtn) {
        accessibilityBtn.addEventListener('click', toggleAccessibility);
    }
    
    // Setup search functionality
    setupSearchFunctionality();
    
    // Setup mobile menu
    setupMobileMenu();
}

function setupSearchFunctionality() {
    const searchInputs = document.querySelectorAll('.search-input');
    searchInputs.forEach(input => {
        input.addEventListener('input', debounce(function() {
            handleSearchInput(this);
        }, 300));
    });
}

function handleSearchInput(input) {
    const query = input.value.trim();
    if (query.length > 2) {
        // Show search suggestions
        showSearchSuggestions(query);
    } else {
        hideSearchSuggestions();
    }
}

function showSearchSuggestions(query) {
    // Implement search suggestions
    console.log('Search suggestions for:', query);
}

function hideSearchSuggestions() {
    // Hide search suggestions
    console.log('Hide search suggestions');
}

function setupMobileMenu() {
    const mobileMenuToggle = document.querySelector('.navbar-toggler');
    const mobileMenu = document.querySelector('.navbar-collapse');
    
    if (mobileMenuToggle && mobileMenu) {
        mobileMenuToggle.addEventListener('click', function() {
            mobileMenu.classList.toggle('show');
        });
    }
}

// ====== UTILITY FUNCTIONS ======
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

function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

function formatDate(date) {
    return new Intl.DateTimeFormat('en-IN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(new Date(date));
}

function formatNumber(number) {
    return new Intl.NumberFormat('en-IN').format(number);
}

// ====== ACCESSIBILITY FUNCTIONS ======
function toggleAccessibility() {
    const accessibilityModal = document.getElementById('accessibilityModal');
    if (accessibilityModal) {
        showModal('accessibilityModal');
    }
}

function changeFontSize(size) {
    document.body.classList.remove('font-normal', 'font-large', 'font-extra-large');
    document.body.classList.add('font-' + size);
    localStorage.setItem('ilrs_font_size', size);
}

function changeContrast(mode) {
    document.body.classList.remove('contrast-normal', 'contrast-high', 'contrast-dark');
    document.body.classList.add('contrast-' + mode);
    localStorage.setItem('ilrs_contrast', mode);
}

function toggleScreenReader() {
    document.body.classList.toggle('screen-reader-mode');
    localStorage.setItem('ilrs_screen_reader', document.body.classList.contains('screen-reader-mode'));
}

// ====== USER PREFERENCES ======
function loadUserPreferences() {
    // Load font size
    const fontSize = localStorage.getItem('ilrs_font_size');
    if (fontSize) {
        changeFontSize(fontSize);
    }
    
    // Load contrast mode
    const contrast = localStorage.getItem('ilrs_contrast');
    if (contrast) {
        changeContrast(contrast);
    }
    
    // Load screen reader mode
    const screenReader = localStorage.getItem('ilrs_screen_reader');
    if (screenReader === 'true') {
        toggleScreenReader();
    }
    
    // Load language
    const language = localStorage.getItem('ilrs_language');
    if (language) {
        applyLanguage(language);
    }
}

// ====== FEATURE PHONE SPECIFIC ======
function isFeaturePhone() {
    return isFeaturePhone;
}

function loadFeaturePhoneUI() {
    // Load feature phone specific UI elements
    console.log('Loading feature phone UI');
}

function showMainMenu() {
    // Show main menu for feature phones
    console.log('Show main menu');
}

function showSearch() {
    // Show search interface for feature phones
    console.log('Show search');
}

function showHelp() {
    // Show help interface for feature phones
    console.log('Show help');
}

// ====== INITIALIZATION HELPERS ======
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

function initializePopovers() {
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// ====== GLOBAL FUNCTIONS ======
window.govtPortal = {
    isFeaturePhone: isFeaturePhone,
    showError: showError,
    showSuccess: showSuccess,
    showLoading: showLoading,
    hideLoading: hideLoading,
    apiCall: apiCall,
    changeLanguage: function(lang) {
        currentLanguage = lang;
        localStorage.setItem('ilrs_language', lang);
        applyLanguage(lang);
    },
    toggleAccessibility: toggleAccessibility
};

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = window.govtPortal;
}
