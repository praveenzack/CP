// Theme toggle management
(function() {
  const STORAGE_KEY = 'cp-theme';
  const root = document.documentElement;

  function applyTheme(theme) {
    if (theme === 'dark') {
      root.setAttribute('data-theme', 'dark');
    } else {
      root.setAttribute('data-theme', 'light');
    }
    const btn = document.getElementById('themeToggle');
    const icon = document.getElementById('themeToggleIcon');
    const text = document.getElementById('themeToggleText');
    if (btn && icon) {
      const dark = theme === 'dark';
      btn.setAttribute('aria-pressed', String(dark));
      icon.className = dark ? 'fas fa-sun' : 'fas fa-moon';
      if (text) text.textContent = dark ? 'Light' : 'Dark';
    }
  }

  function getPreferred() {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) return stored;
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  document.addEventListener('DOMContentLoaded', () => {
    try {
      applyTheme(getPreferred());
      const toggle = document.getElementById('themeToggle');
      if (toggle) {
        toggle.addEventListener('click', () => {
          const current = root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
            const next = current === 'dark' ? 'light' : 'dark';
            localStorage.setItem(STORAGE_KEY, next);
            applyTheme(next);
        });
      }
    } catch (e) {
      console.warn('Theme initialization failed', e);
    }
  });
})();
