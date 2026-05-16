/**
 * FreelanceHub - Main JavaScript
 */

// ===== THEME MANAGEMENT =====
const themeToggle = document.getElementById('themeToggle');
const html = document.documentElement;

function setTheme(theme) {
    html.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
    if (themeToggle) {
        themeToggle.querySelector('.theme-icon').textContent = theme === 'dark' ? '☀️' : '🌙';
    }
}

// Load saved theme
const savedTheme = localStorage.getItem('theme') || 'light';
setTheme(savedTheme);

if (themeToggle) {
    themeToggle.addEventListener('click', () => {
        const current = html.getAttribute('data-theme');
        setTheme(current === 'dark' ? 'light' : 'dark');
    });
}

// ===== NAVBAR SCROLL =====
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
    if (navbar) {
        navbar.classList.toggle('scrolled', window.scrollY > 20);
    }
}, { passive: true });

// ===== MOBILE MENU =====
const mobileMenuBtn = document.getElementById('mobileMenuBtn');
const navLinks = document.getElementById('navLinks');

if (mobileMenuBtn && navLinks) {
    mobileMenuBtn.addEventListener('click', () => {
        navLinks.classList.toggle('active');
        const spans = mobileMenuBtn.querySelectorAll('span');
        const isOpen = navLinks.classList.contains('active');
        if (isOpen) {
            spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)';
            spans[1].style.opacity = '0';
            spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)';
        } else {
            spans.forEach(s => { s.style.transform = ''; s.style.opacity = ''; });
        }
    });
}

// ===== DROPDOWN MENUS =====
function setupDropdown(btnId, dropdownId) {
    const btn = document.getElementById(btnId);
    const dropdown = document.getElementById(dropdownId);
    if (!btn || !dropdown) return;

    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        // Close other dropdowns
        document.querySelectorAll('.notif-dropdown, .user-dropdown').forEach(d => {
            if (d !== dropdown) d.classList.remove('active');
        });
        dropdown.classList.toggle('active');
    });
}

setupDropdown('userMenuBtn', 'userDropdown');
setupDropdown('notifBtn', 'notifDropdown');

// Close dropdowns on outside click
document.addEventListener('click', () => {
    document.querySelectorAll('.notif-dropdown, .user-dropdown, .search-dropdown').forEach(d => {
        d.classList.remove('active');
    });
});

// ===== NOTIFICATIONS =====
const notifBtn = document.getElementById('notifBtn');
const notifList = document.getElementById('notifList');
const markAllRead = document.getElementById('markAllRead');

if (notifBtn) {
    notifBtn.addEventListener('click', async () => {
        if (notifList) {
            try {
                const res = await fetch('/api/notifications');
                const data = await res.json();
                if (data.length === 0) {
                    notifList.innerHTML = '<div class="notif-loading">No new notifications</div>';
                } else {
                    notifList.innerHTML = data.map(n => `
                        <div class="notif-item" onclick="window.location='${n.link || '#'}'">
                            <div class="notif-title">${escapeHtml(n.title)}</div>
                            <div class="notif-msg">${escapeHtml(n.message)}</div>
                            <div class="notif-time">${n.created_at}</div>
                        </div>
                    `).join('');
                }
            } catch (e) {
                notifList.innerHTML = '<div class="notif-loading">Failed to load</div>';
            }
        }
    });
}

if (markAllRead) {
    markAllRead.addEventListener('click', async () => {
        await fetch('/api/notifications/mark-read', {
            method: 'POST',
            headers: { 'X-CSRFToken': getCSRFToken() }
        });
        const badge = document.querySelector('.notif-btn .notif-badge');
        if (badge) badge.remove();
        if (notifList) notifList.innerHTML = '<div class="notif-loading">All caught up!</div>';
    });
}

// ===== GLOBAL SEARCH =====
const globalSearch = document.getElementById('globalSearch');
const searchDropdown = document.getElementById('searchDropdown');
let searchTimeout;

if (globalSearch) {
    globalSearch.addEventListener('input', () => {
        clearTimeout(searchTimeout);
        const q = globalSearch.value.trim();
        if (q.length < 2) {
            searchDropdown.classList.remove('active');
            return;
        }
        searchTimeout = setTimeout(async () => {
            try {
                const [jobsRes, freelancersRes] = await Promise.all([
                    fetch(`/api/search/jobs?q=${encodeURIComponent(q)}`),
                    fetch(`/api/search/freelancers?q=${encodeURIComponent(q)}`)
                ]);
                const jobs = await jobsRes.json();
                const freelancers = await freelancersRes.json();

                let html = '';
                if (jobs.length > 0) {
                    html += '<div style="padding:8px 14px;font-size:0.72rem;font-weight:700;text-transform:uppercase;color:var(--text-muted)">Jobs</div>';
                    html += jobs.map(j => `<div class="search-result-item" onclick="window.location='/jobs/${j.id}'">💼 ${escapeHtml(j.title)}</div>`).join('');
                }
                if (freelancers.length > 0) {
                    html += '<div style="padding:8px 14px;font-size:0.72rem;font-weight:700;text-transform:uppercase;color:var(--text-muted)">Freelancers</div>';
                    html += freelancers.map(f => `<div class="search-result-item" onclick="window.location='/profile/${escapeHtml(f.username)}'">👤 ${escapeHtml(f.name)}</div>`).join('');
                }
                if (!html) html = '<div class="search-result-item" style="color:var(--text-muted)">No results found</div>';

                searchDropdown.innerHTML = html;
                searchDropdown.classList.add('active');
            } catch (e) {}
        }, 300);
    });

    globalSearch.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            const q = globalSearch.value.trim();
            if (q) window.location.href = `/jobs?q=${encodeURIComponent(q)}`;
        }
        if (e.key === 'Escape') searchDropdown.classList.remove('active');
    });
}

// ===== AUTO-DISMISS FLASH MESSAGES =====
setTimeout(() => {
    document.querySelectorAll('.flash').forEach(f => {
        f.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => f.remove(), 300);
    });
}, 5000);

// ===== LOADING OVERLAY =====
const loadingOverlay = document.getElementById('loadingOverlay');

document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', () => {
        if (loadingOverlay && !form.classList.contains('no-loading')) {
            loadingOverlay.classList.add('active');
        }
    });
});

// ===== SCROLL ANIMATIONS =====
const observerOptions = { threshold: 0.1, rootMargin: '0px 0px -50px 0px' };
const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

document.querySelectorAll('.card, .freelancer-card, .job-card, .category-card, .step-card, .testimonial-card').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(el);
});

// ===== UTILITIES =====
function escapeHtml(text) {
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
}

function getCSRFToken() {
    return document.querySelector('meta[name="csrf-token"]')?.content || '';
}

// ===== SIDEBAR MOBILE TOGGLE =====
const sidebarToggle = document.getElementById('sidebarToggle');
const sidebar = document.getElementById('sidebar');

if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
}
