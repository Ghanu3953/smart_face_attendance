// Global Application Logic

document.addEventListener('DOMContentLoaded', () => {
    initClock();
    initTheme();
});

// Live Clock
function initClock() {
    const clockElement = document.getElementById('live-clock');
    if (!clockElement) return;
    
    function updateClock() {
        const now = new Date();
        clockElement.innerText = now.toLocaleTimeString();
    }
    
    updateClock();
    setInterval(updateClock, 1000);
}

// Theme Management
function initTheme() {
    const themeBtn = document.getElementById('theme-toggle');
    if (!themeBtn) return;
    
    const html = document.documentElement;
    const themeIcon = document.getElementById('theme-icon');
    const themeText = document.getElementById('theme-text');
    
    // Check saved theme or system preference
    const savedTheme = localStorage.getItem('theme');
    const systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    if (savedTheme === 'dark' || (!savedTheme && systemDark)) {
        html.setAttribute('data-theme', 'dark');
        updateThemeUI('dark');
    }
    
    themeBtn.addEventListener('click', () => {
        const isDark = html.getAttribute('data-theme') === 'dark';
        const newTheme = isDark ? 'light' : 'dark';
        
        html.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        updateThemeUI(newTheme);
    });
    
    function updateThemeUI(theme) {
        if (theme === 'dark') {
            themeIcon.setAttribute('data-lucide', 'sun');
            themeText.innerText = 'Light Mode';
        } else {
            themeIcon.setAttribute('data-lucide', 'moon');
            themeText.innerText = 'Dark Mode';
        }
        lucide.createIcons();
    }
}

// Global Notification System
function showNotification(message, type = 'success') {
    const container = document.getElementById('notification-container');
    if (!container) return;
    
    const notif = document.createElement('div');
    notif.className = `notification ${type}`;
    
    let icon = 'info';
    if (type === 'success') icon = 'check-circle';
    if (type === 'error') icon = 'x-circle';
    if (type === 'warning') icon = 'alert-triangle';
    
    notif.innerHTML = `
        <i data-lucide="${icon}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(notif);
    lucide.createIcons();
    
    // Remove after 3 seconds
    setTimeout(() => {
        notif.style.opacity = '0';
        notif.style.transform = 'translateY(10px)';
        notif.style.transition = 'all 0.3s ease';
        
        setTimeout(() => {
            notif.remove();
        }, 300);
    }, 3000);
}
