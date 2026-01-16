// Google Translate Integration
// This uses the free Google Translate Element widget

let googleTranslateElementInitCalled = false;

function googleTranslateElementInit() {
    if (googleTranslateElementInitCalled) return;
    googleTranslateElementInitCalled = true;
    
    new google.translate.TranslateElement({
        pageLanguage: 'en',
        includedLanguages: 'en,es,fr,de,it,pt,ru,zh,ja,ko,ar,hi,ta,te,bn,ml,mr,gu',
        layout: google.translate.TranslateElement.InlineLayout.SIMPLE,
        autoDisplay: false
    }, 'google_translate_element');
}

// Load Google Translate script
function loadGoogleTranslate() {
    if (document.getElementById('google_translate_script')) return;
    
    const script = document.createElement('script');
    script.id = 'google_translate_script';
    script.type = 'text/javascript';
    script.src = 'https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';
    document.body.appendChild(script);
}

// Change language programmatically
function changeLanguage(langCode) {
    const selectElement = document.querySelector('.goog-te-combo');
    if (selectElement) {
        selectElement.value = langCode;
        selectElement.dispatchEvent(new Event('change'));
    }
    
    // Save preference
    localStorage.setItem('selectedLanguage', langCode);
}

// Get saved language preference
function getSavedLanguage() {
    return localStorage.getItem('selectedLanguage') || 'en';
}

// Initialize translation on page load
function initTranslation() {
    loadGoogleTranslate();
    
    // Apply saved language after a delay to ensure Google Translate is loaded
    setTimeout(() => {
        const savedLang = getSavedLanguage();
        if (savedLang !== 'en') {
            changeLanguage(savedLang);
        }
    }, 1000);
}

// Hide Google Translate default widget (we'll use our custom selector)
function hideGoogleTranslateWidget() {
    const style = document.createElement('style');
    style.innerHTML = `
        .goog-te-banner-frame.skiptranslate {
            display: none !important;
        }
        body {
            top: 0px !important;
        }
        .goog-te-gadget {
            font-family: inherit;
        }
        .goog-te-gadget .goog-te-combo {
            margin: 0 !important;
            padding: 8px 12px !important;
            border: 1px solid #d1d5db !important;
            border-radius: 8px !important;
            font-size: 14px !important;
            background: white !important;
            color: #374151 !important;
        }
        #google_translate_element {
            display: none;
        }
    `;
    document.head.appendChild(style);
}

// Custom language selector UI
function createLanguageSelector() {
    const languages = [
        { code: 'en', name: 'English', flag: '🇬🇧' },
        { code: 'es', name: 'Español', flag: '🇪🇸' },
        { code: 'fr', name: 'Français', flag: '🇫🇷' },
        { code: 'de', name: 'Deutsch', flag: '🇩🇪' },
        { code: 'it', name: 'Italiano', flag: '🇮🇹' },
        { code: 'pt', name: 'Português', flag: '🇵🇹' },
        { code: 'ru', name: 'Русский', flag: '🇷🇺' },
        { code: 'zh', name: '中文', flag: '🇨🇳' },
        { code: 'ja', name: '日本語', flag: '🇯🇵' },
        { code: 'ko', name: '한국어', flag: '🇰🇷' },
        { code: 'ar', name: 'العربية', flag: '🇸🇦' },
        { code: 'hi', name: 'हिन्दी', flag: '🇮🇳' },
        { code: 'mr', name: 'मराठी', flag: '🇮🇳' },
        { code: 'gu', name: 'ગુજરાતી', flag: '🇮🇳' },
        { code: 'bn', name: 'বাংলা', flag: '🇮🇳' },
        { code: 'ta', name: 'தமிழ்', flag: '🇮🇳' },
        { code: 'te', name: 'తెలుగు', flag: '🇮🇳' },
        { code: 'ml', name: 'മലയാളം', flag: '🇮🇳' }
    ];
    
    return `
        <div class="relative">
            <button onclick="toggleLanguageDropdown()" 
                    class="flex items-center space-x-2 px-4 py-2 bg-white rounded-lg border border-gray-200 hover:border-purple-300 transition shadow-sm">
                <span id="currentLanguageFlag">🇬🇧</span>
                <span id="currentLanguageName" class="text-sm font-medium text-gray-700">English</span>
                <i data-lucide="chevron-down" class="w-4 h-4 text-gray-500"></i>
            </button>
            
            <div id="languageDropdown" class="hidden absolute right-0 mt-2 w-64 bg-white rounded-xl shadow-2xl border border-gray-100 z-50 max-h-96 overflow-y-auto">
                <div class="p-2">
                    ${languages.map(lang => `
                        <button onclick="selectLanguage('${lang.code}', '${lang.name}', '${lang.flag}')"
                                class="w-full flex items-center space-x-3 px-3 py-2 rounded-lg hover:bg-purple-50 transition text-left">
                            <span class="text-2xl">${lang.flag}</span>
                            <span class="text-sm font-medium text-gray-700">${lang.name}</span>
                        </button>
                    `).join('')}
                </div>
            </div>
        </div>
        <div id="google_translate_element"></div>
    `;
}

function toggleLanguageDropdown() {
    const dropdown = document.getElementById('languageDropdown');
    dropdown.classList.toggle('hidden');
}

function selectLanguage(code, name, flag) {
    document.getElementById('currentLanguageFlag').textContent = flag;
    document.getElementById('currentLanguageName').textContent = name;
    document.getElementById('languageDropdown').classList.add('hidden');
    
    changeLanguage(code);
}

// Close dropdown when clicking outside
document.addEventListener('click', function(event) {
    const dropdown = document.getElementById('languageDropdown');
    const button = event.target.closest('button');
    
    if (dropdown && !dropdown.contains(event.target) && 
        (!button || !button.onclick?.toString().includes('toggleLanguageDropdown'))) {
        dropdown.classList.add('hidden');
    }
});

// Initialize on DOM ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        initTranslation();
        hideGoogleTranslateWidget();
    });
} else {
    initTranslation();
    hideGoogleTranslateWidget();
}
