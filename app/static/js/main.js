// Main application utilities extracted from inline script
window.ContextPulse = {
  showLoading(message = 'Loading...') {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
      const h5 = overlay.querySelector('h5');
      const p = overlay.querySelector('p');
      if (h5) h5.textContent = 'Processing Request';
      if (p) p.textContent = message;
      overlay.style.display = 'flex';
    }
  },
  hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) overlay.style.display = 'none';
  },
  formatNumber(num) {
    if (num === null || num === undefined) return '-';
    return num.toLocaleString();
  },
  formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    if (bytes === null || bytes === undefined) return '-';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  },
  showToast(message, type = 'info') {
    const toastHtml = `
      <div class="toast align-items-center text-white bg-${type} border-0" role="alert">
        <div class="d-flex">
          <div class="toast-body">${message}</div>
          <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
      </div>`;
    let toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) {
      toastContainer = document.createElement('div');
      toastContainer.id = 'toastContainer';
      toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
      document.body.appendChild(toastContainer);
    }
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastElement = toastContainer.lastElementChild;
    // bootstrap may not yet be available with defer; use a polling fallback
    const initToast = () => {
      if (window.bootstrap && window.bootstrap.Toast) {
        const toast = new bootstrap.Toast(toastElement);
        toast.show();
        toastElement.addEventListener('hidden.bs.toast', () => toastElement.remove());
      } else {
        setTimeout(initToast, 50);
      }
    };
    initToast();
  },
  updateSystemStatus(status) {
    const indicator = document.getElementById('systemStatus');
    const text = document.getElementById('systemStatusText');
    const announce = document.getElementById('systemStatusAnnounce');
    if (!indicator || !text) return;
    indicator.className = 'status-indicator';
    let human = '';
    switch (status) {
      case 'online':
        indicator.classList.add('status-online');
        text.textContent = 'System Online';
        human = 'System status online';
        break;
      case 'warning':
        indicator.classList.add('status-warning');
        text.textContent = 'System Warning';
        human = 'System status warning';
        break;
      case 'offline':
        indicator.classList.add('status-offline');
        text.textContent = 'System Offline';
        human = 'System status offline';
        break;
    }
    if (announce) announce.textContent = human;
  }
};

// DOM Ready behaviors
window.addEventListener('DOMContentLoaded', () => {
  // Auto close alerts
  setTimeout(() => {
    document.querySelectorAll('.alert:not(.alert-permanent)').forEach(alert => {
      try {
        if (window.bootstrap && window.bootstrap.Alert) {
          const bsAlert = new bootstrap.Alert(alert);
          bsAlert.close();
        } else {
          alert.remove();
        }
      } catch (_) {}
    });
  }, 5000);

  // Tooltips / Popovers
  if (window.bootstrap) {
    [...document.querySelectorAll('[data-bs-toggle="tooltip"]')].forEach(el => new bootstrap.Tooltip(el));
    [...document.querySelectorAll('[data-bs-toggle="popover"]')].forEach(el => new bootstrap.Popover(el));
  }
});

// Global error handling
window.addEventListener('error', (e) => {
  console.error('Global error:', e.error || e.message);
  window.ContextPulse.hideLoading();
});
window.addEventListener('unhandledrejection', (e) => {
  console.error('Unhandled promise rejection:', e.reason);
  window.ContextPulse.hideLoading();
});
