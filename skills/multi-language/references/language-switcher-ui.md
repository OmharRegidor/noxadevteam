# Language Switcher UI Reference

Detailed UI patterns and CSS for language switcher components across different design patterns.

## Table of Contents

1. [Switcher Types](#1-switcher-types)
2. [Styling Per Design Pattern](#2-styling-per-pattern)
3. [Full Component Code](#3-full-component-code)
4. [Accessibility](#4-accessibility)
5. [Mobile Behaviour](#5-mobile-behaviour)

---

## 1. Switcher Types

### Pill Toggle (2 Languages — Default)

Best for bilingual sites. A compact pill-shaped button that shows the other language.

```html
<button class="lang-switch" 
        onclick="switchLanguage(document.documentElement.lang === 'en' ? 'zh' : 'en')"
        aria-label="Switch language">
  <span data-lang="en">中文</span>
  <span data-lang="zh">EN</span>
</button>
```

```css
.lang-switch {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 14px;
  border: 1px solid currentColor;
  border-radius: 20px;
  background: transparent;
  color: inherit;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.03em;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
  white-space: nowrap;
  min-width: 48px;
  min-height: 36px; /* touch target */
}

.lang-switch:hover {
  background: rgba(255, 255, 255, 0.1); /* adjust for light themes */
}
```

### Segmented Control (2 Languages — Alternative)

Shows both languages side by side with the active one highlighted.

```html
<div class="lang-segmented" role="radiogroup" aria-label="Language selection">
  <button class="lang-seg-btn active" onclick="switchLanguage('en')" 
          role="radio" aria-checked="true" data-lang-btn="en">EN</button>
  <button class="lang-seg-btn" onclick="switchLanguage('zh')" 
          role="radio" aria-checked="false" data-lang-btn="zh">中文</button>
</div>
```

```css
.lang-segmented {
  display: inline-flex;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 6px;
  overflow: hidden;
}

.lang-seg-btn {
  padding: 6px 12px;
  border: none;
  background: transparent;
  color: rgba(255, 255, 255, 0.5);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
  min-height: 36px;
}

.lang-seg-btn.active {
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
}
```

Update the active state in the `switchLanguage` function:

```javascript
document.querySelectorAll('.lang-seg-btn').forEach(btn => {
  btn.classList.toggle('active', btn.dataset.langBtn === lang);
  btn.setAttribute('aria-checked', btn.dataset.langBtn === lang);
});
```

### Dropdown (3+ Languages)

For sites with 3 or more languages, use a dropdown:

```html
<div class="lang-dropdown">
  <button class="lang-dropdown-trigger" 
          aria-haspopup="listbox" aria-expanded="false"
          onclick="this.parentElement.classList.toggle('open')">
    <span class="lang-current">EN</span>
    <svg width="12" height="12" viewBox="0 0 12 12" fill="currentColor" aria-hidden="true">
      <path d="M3 4.5L6 7.5L9 4.5"/>
    </svg>
  </button>
  <ul class="lang-dropdown-menu" role="listbox">
    <li role="option" onclick="switchLanguage('en')" aria-selected="true">English</li>
    <li role="option" onclick="switchLanguage('zh')">中文</li>
    <li role="option" onclick="switchLanguage('ms')">Bahasa Melayu</li>
  </ul>
</div>
```

```css
.lang-dropdown {
  position: relative;
}

.lang-dropdown-trigger {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 6px;
  background: transparent;
  color: inherit;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  min-height: 36px;
}

.lang-dropdown-menu {
  position: absolute;
  top: calc(100% + 4px);
  right: 0;
  min-width: 140px;
  background: var(--bg, #1a1a1a);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 4px;
  list-style: none;
  opacity: 0;
  visibility: hidden;
  transform: translateY(-4px);
  transition: opacity 0.2s, visibility 0.2s, transform 0.2s;
  z-index: 100;
}

.lang-dropdown.open .lang-dropdown-menu {
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
}

.lang-dropdown-menu li {
  padding: 8px 12px;
  font-size: 14px;
  cursor: pointer;
  border-radius: 4px;
  transition: background 0.15s;
}

.lang-dropdown-menu li:hover {
  background: rgba(255, 255, 255, 0.08);
}

.lang-dropdown-menu li[aria-selected="true"] {
  color: var(--accent, #fff);
  font-weight: 600;
}
```

Close on outside click:

```javascript
document.addEventListener('click', function(e) {
  if (!e.target.closest('.lang-dropdown')) {
    document.querySelectorAll('.lang-dropdown.open').forEach(d => d.classList.remove('open'));
  }
});
```

---

## 2. Styling Per Pattern

### Pattern A (Clean Aura)
```css
.lang-switch {
  border-color: rgba(0, 0, 0, 0.15);
  color: var(--text, #333);
  font-size: 13px;
}
.lang-switch:hover {
  background: rgba(0, 0, 0, 0.04);
}
```

### Pattern B (Dark Prestige)
```css
.lang-switch {
  border-color: rgba(255, 255, 255, 0.2);
  color: rgba(255, 255, 255, 0.7);
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.lang-switch:hover {
  border-color: var(--accent);
  color: var(--accent);
}
```

### Pattern C (Editorial Minimal)
```css
/* No pill border — just text */
.lang-switch {
  border: none;
  padding: 6px 8px;
  color: var(--text-muted, #888);
  font-size: 13px;
  text-decoration: underline;
  text-underline-offset: 3px;
}
.lang-switch:hover {
  color: var(--text, #111);
}
```

### Pattern D (Dynamic Pulse)
```css
.lang-switch {
  border: 2px solid var(--accent);
  color: var(--accent);
  font-size: 13px;
  font-weight: 700;
  border-radius: 4px;
}
.lang-switch:hover {
  background: var(--accent);
  color: #fff;
}
```

### Pattern E (Cinematic Luxe)
```css
.lang-switch {
  border: 1px solid rgba(255, 255, 255, 0.15);
  color: rgba(255, 255, 255, 0.5);
  font-size: 12px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  font-family: var(--font-body);
}
.lang-switch:hover {
  color: rgba(255, 255, 255, 0.9);
  border-color: rgba(255, 255, 255, 0.4);
}
```

---

## 3. Full Component Code

Complete language switcher with localStorage persistence and analytics:

```javascript
(function() {
  'use strict';

  const SUPPORTED_LANGS = ['en', 'zh'];
  const DEFAULT_LANG = 'en';
  const STORAGE_KEY = 'preferred_lang';

  function getPreferredLang() {
    // 1. Check localStorage
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored && SUPPORTED_LANGS.includes(stored)) return stored;
    } catch(e) {}

    // 2. Check browser language
    const browserLang = navigator.language?.substring(0, 2);
    if (browserLang && SUPPORTED_LANGS.includes(browserLang)) return browserLang;

    // 3. Default
    return DEFAULT_LANG;
  }

  function switchLanguage(lang) {
    if (!SUPPORTED_LANGS.includes(lang)) return;

    const html = document.documentElement;

    // Update HTML lang attribute
    html.setAttribute('lang', lang);

    // Update body class for CSS selectors
    SUPPORTED_LANGS.forEach(l => html.classList.remove('lang-' + l));
    html.classList.add('lang-' + lang);

    // Update image alt text
    document.querySelectorAll('img[data-alt-' + lang + ']').forEach(img => {
      img.alt = img.getAttribute('data-alt-' + lang);
    });

    // Update form placeholders
    document.querySelectorAll('[data-placeholder-' + lang + ']').forEach(el => {
      el.placeholder = el.getAttribute('data-placeholder-' + lang);
    });

    // Update page title
    const titleEl = document.querySelector('title');
    if (titleEl && titleEl.dataset['title' + lang.charAt(0).toUpperCase() + lang.slice(1)]) {
      document.title = titleEl.dataset['title' + lang.charAt(0).toUpperCase() + lang.slice(1)];
    }

    // Update meta description
    const metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc && metaDesc.dataset['desc' + lang.charAt(0).toUpperCase() + lang.slice(1)]) {
      metaDesc.content = metaDesc.dataset['desc' + lang.charAt(0).toUpperCase() + lang.slice(1)];
    }

    // Update WhatsApp links
    const waMessages = {
      'en': 'Hi, I\'d like to enquire about your services.',
      'zh': '你好，我想咨询你们的服务。'
    };
    document.querySelectorAll('a[href*="wa.me"]').forEach(link => {
      const base = link.href.split('?')[0];
      link.href = base + '?text=' + encodeURIComponent(waMessages[lang] || waMessages[DEFAULT_LANG]);
    });

    // Update segmented control state (if used)
    document.querySelectorAll('.lang-seg-btn').forEach(btn => {
      const isActive = btn.dataset.langBtn === lang;
      btn.classList.toggle('active', isActive);
      btn.setAttribute('aria-checked', isActive);
    });

    // Store preference
    try { localStorage.setItem(STORAGE_KEY, lang); } catch(e) {}

    // Track event
    if (window.dataLayer) {
      dataLayer.push({
        'event': 'language_switch',
        'event_category': 'engagement',
        'event_label': lang
      });
    }
  }

  // Make globally accessible
  window.switchLanguage = switchLanguage;

  // Initialise on DOM ready
  document.addEventListener('DOMContentLoaded', function() {
    switchLanguage(getPreferredLang());
  });
})();
```

---

## 4. Accessibility

### Required ARIA Attributes

- Language switcher button: `aria-label="Switch language"` or `aria-label="切换语言"`
- Dropdown trigger: `aria-haspopup="listbox"` and `aria-expanded="true/false"`
- Dropdown options: `role="option"` and `aria-selected="true/false"`
- Segmented control: `role="radiogroup"` on container, `role="radio"` and `aria-checked` on buttons

### Keyboard Navigation

- Pill toggle: focusable with Tab, activatable with Enter/Space
- Segmented control: focusable, Arrow keys switch between options
- Dropdown: Tab to trigger, Enter/Space to open, Arrow keys to navigate, Enter to select, Escape to close

### Screen Reader Announcements

When the language switches, announce it:

```javascript
// After switching
const announcement = document.createElement('div');
announcement.setAttribute('aria-live', 'polite');
announcement.setAttribute('aria-atomic', 'true');
announcement.className = 'sr-only';
announcement.textContent = lang === 'en' ? 'Language switched to English' : '语言已切换为中文';
document.body.appendChild(announcement);
setTimeout(() => announcement.remove(), 1000);
```

```css
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}
```

---

## 5. Mobile Behaviour

### Navigation Hamburger Menu

In mobile navigation (hamburger menu), the language switcher should be:
- Positioned at the TOP of the mobile menu (before navigation links)
- OR at the BOTTOM of the mobile menu (after all links, before close)
- Full-width for easy tapping
- Minimum 48px touch target height

```css
@media (max-width: 767px) {
  .lang-switch {
    width: 100%;
    justify-content: center;
    padding: 12px 16px;
    min-height: 48px;
    font-size: 15px;
  }
}
```

### Switcher Position on Mobile

If the navigation is a fixed/sticky header on mobile:
- The switcher should stay in the visible header (not hidden in the hamburger)
- Reduce its size to fit: `padding: 4px 10px; font-size: 12px;`
- It should not compete visually with the primary CTA button

If the navigation collapses to hamburger:
- Move the switcher inside the hamburger menu
- Make it the first or last item for easy access
