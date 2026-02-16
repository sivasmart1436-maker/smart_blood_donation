// ═══════════════════════════════════════════════════════════════════
// SMART BLOOD DONATION — JavaScript
// ═══════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {

    // ─── Navbar Scroll Effect ──────────────────────────────────────
    const navbar = document.getElementById('navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            navbar.classList.toggle('scrolled', window.scrollY > 40);
        });
    }

    // ─── Mobile Nav Toggle ─────────────────────────────────────────
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', () => {
            navToggle.classList.toggle('active');
            navMenu.classList.toggle('active');
        });
        // Close on link click
        navMenu.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', () => {
                navToggle.classList.remove('active');
                navMenu.classList.remove('active');
            });
        });
    }

    // ─── Animated Counter ──────────────────────────────────────────
    const counters = document.querySelectorAll('[data-count]');
    if (counters.length) {
        const animateCounter = (el) => {
            const target = parseInt(el.getAttribute('data-count'));
            const duration = 2000;
            const step = Math.max(1, Math.floor(target / (duration / 16)));
            let current = 0;
            const tick = () => {
                current += step;
                if (current >= target) {
                    el.textContent = target.toLocaleString() + '+';
                } else {
                    el.textContent = current.toLocaleString() + '+';
                    requestAnimationFrame(tick);
                }
            };
            tick();
        };

        const counterObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateCounter(entry.target);
                    counterObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });

        counters.forEach(c => counterObserver.observe(c));
    }

    // ─── Scroll Reveal ─────────────────────────────────────────────
    const reveals = document.querySelectorAll('.reveal');
    if (reveals.length) {
        const revealObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');
                    revealObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.15 });

        reveals.forEach(el => revealObserver.observe(el));
    }

    // ─── Auto-dismiss Flash Messages ───────────────────────────────
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(flash => {
        setTimeout(() => {
            flash.style.opacity = '0';
            flash.style.transform = 'translateX(100%)';
            setTimeout(() => flash.remove(), 400);
        }, 5000);
    });

    // ─── Admin Tabs ────────────────────────────────────────────────
    const tabs = document.querySelectorAll('.admin-tab');
    const panels = document.querySelectorAll('.admin-panel');
    if (tabs.length && panels.length) {
        tabs.forEach(tab => {
            tab.addEventListener('click', () => {
                const target = tab.getAttribute('data-tab');
                tabs.forEach(t => t.classList.remove('active'));
                panels.forEach(p => p.classList.remove('active'));
                tab.classList.add('active');
                document.getElementById(target)?.classList.add('active');
            });
        });
    }

    // ─── Form Validation Highlight ─────────────────────────────────
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', (e) => {
            const required = form.querySelectorAll('[required]');
            let isValid = true;
            required.forEach(input => {
                if (!input.value.trim()) {
                    input.style.borderColor = '#EF5350';
                    input.style.boxShadow = '0 0 0 3px rgba(239, 83, 80, 0.2)';
                    isValid = false;
                } else {
                    input.style.borderColor = '';
                    input.style.boxShadow = '';
                }
            });
            if (!isValid) {
                e.preventDefault();
            }
        });
    });

    // ─── Smooth scroll for anchor links ────────────────────────────
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });
});
