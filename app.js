/* ============================================================
   TRECELO LANDING PAGE — app.js
   ============================================================ */

'use strict';

/* ---------- AOS Init ---------- */
AOS.init({
  duration: 700,
  once: true,
  offset: 60,
  easing: 'ease-out-cubic',
});

/* ---------- Navbar Scroll ---------- */
(function initNavbar() {
  const navbar = document.getElementById('navbar');
  let lastScroll = 0;

  window.addEventListener('scroll', () => {
    const y = window.scrollY;
    if (y > 20) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }
    lastScroll = y;
  }, { passive: true });
})();

/* ---------- Mobile Menu ---------- */
(function initMobileMenu() {
  const btn = document.getElementById('menuBtn');
  const menu = document.getElementById('mobileMenu');
  const links = menu.querySelectorAll('.mobile-link, a');

  btn.addEventListener('click', () => {
    menu.classList.toggle('hidden');
  });

  links.forEach(link => {
    link.addEventListener('click', () => {
      menu.classList.add('hidden');
    });
  });
})();

/* ---------- Tab Switcher (Demo Section) ---------- */
const tabUrls = {
  'tab-dashboard': 'sample-tracking-qzpe.onrender.com/dashboard',
  'tab-samples':   'sample-tracking-qzpe.onrender.com/samples',
  'tab-detail':    'sample-tracking-qzpe.onrender.com/samples/AE-2024-001',
  'tab-buyers':    'sample-tracking-qzpe.onrender.com/buyers',
  'tab-brands':    'sample-tracking-qzpe.onrender.com/brands',
};

function switchTab(btn, tabId) {
  // Deactivate all buttons
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  // Deactivate all panels
  document.querySelectorAll('.screen-content').forEach(p => p.classList.remove('active-tab'));

  // Activate clicked
  btn.classList.add('active');
  const panel = document.getElementById(tabId);
  if (panel) {
    panel.classList.add('active-tab');
    // Trigger AOS refresh for newly visible content
    AOS.refresh();
  }

  // Update URL bar
  const urlBar = document.getElementById('screen-url');
  if (urlBar && tabUrls[tabId]) {
    urlBar.textContent = tabUrls[tabId];
  }
}

/* ---------- FAQ Accordion ---------- */
function toggleFaq(btn) {
  const item = btn.closest('.faq-item');
  const isOpen = item.classList.contains('open');

  // Close all
  document.querySelectorAll('.faq-item.open').forEach(el => el.classList.remove('open'));

  // Open clicked if it was closed
  if (!isOpen) {
    item.classList.add('open');
  }
}

/* ---------- Pricing Billing Toggle ---------- */
function toggleBilling(btn) {
  btn.classList.toggle('active');
  const isAnnual = btn.classList.contains('active');

  document.querySelectorAll('.monthly-price').forEach(el => {
    el.classList.toggle('hidden', isAnnual);
  });
  document.querySelectorAll('.annual-price').forEach(el => {
    el.classList.toggle('hidden', !isAnnual);
  });
}

/* ---------- Counter Animation ---------- */
(function initCounters() {
  const counters = document.querySelectorAll('.counter');
  if (!counters.length) return;

  const easeOut = t => 1 - Math.pow(1 - t, 3);

  const animateCounter = (el) => {
    const target = parseInt(el.dataset.target, 10);
    const duration = 2000;
    const startTime = performance.now();

    const tick = (now) => {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      el.textContent = Math.floor(easeOut(progress) * target).toLocaleString();
      if (progress < 1) requestAnimationFrame(tick);
    };

    requestAnimationFrame(tick);
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounter(entry.target);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  counters.forEach(c => observer.observe(c));
})();

/* ---------- Back to Top ---------- */
(function initBackToTop() {
  const btn = document.getElementById('backToTop');
  if (!btn) return;

  window.addEventListener('scroll', () => {
    if (window.scrollY > 500) {
      btn.classList.remove('hidden');
    } else {
      btn.classList.add('hidden');
    }
  }, { passive: true });
})();

/* ---------- Smooth Active Nav Highlight ---------- */
(function initActiveNav() {
  const sections = document.querySelectorAll('section[id]');
  const navLinks = document.querySelectorAll('.nav-link');

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        navLinks.forEach(link => {
          link.classList.remove('text-brand-600');
          if (link.getAttribute('href') === '#' + entry.target.id) {
            link.classList.add('text-brand-600');
          }
        });
      }
    });
  }, { rootMargin: '-30% 0px -60% 0px' });

  sections.forEach(s => observer.observe(s));
})();

/* ---------- Newsletter Form ---------- */
(function initNewsletter() {
  const btn = document.querySelector('.newsletter-btn');
  const input = document.querySelector('.newsletter-input');
  if (!btn || !input) return;

  btn.addEventListener('click', () => {
    const val = input.value.trim();
    const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRe.test(val)) {
      input.style.borderColor = '#f87171';
      input.focus();
      setTimeout(() => { input.style.borderColor = ''; }, 1500);
      return;
    }
    btn.textContent = 'Subscribed!';
    btn.style.background = 'linear-gradient(135deg, #10b981, #059669)';
    input.value = '';
    input.disabled = true;
    btn.disabled = true;
  });
})();

/* ---------- Parallax Hero Orbs ---------- */
(function initParallax() {
  const orbs = document.querySelectorAll('.orb');
  if (!orbs.length) return;

  window.addEventListener('mousemove', (e) => {
    const x = (e.clientX / window.innerWidth - 0.5) * 20;
    const y = (e.clientY / window.innerHeight - 0.5) * 20;

    orbs.forEach((orb, i) => {
      const depth = (i + 1) * 0.4;
      orb.style.transform = `translate(${x * depth}px, ${y * depth}px)`;
    });
  }, { passive: true });
})();

/* ---------- Feature card micro-interaction ---------- */
(function initFeatureCards() {
  document.querySelectorAll('.feature-card').forEach(card => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = ((e.clientX - rect.left) / rect.width - 0.5) * 8;
      const y = ((e.clientY - rect.top) / rect.height - 0.5) * 8;
      card.style.transform = `translateY(-4px) rotateX(${-y}deg) rotateY(${x}deg)`;
    });

    card.addEventListener('mouseleave', () => {
      card.style.transform = '';
    });
  });
})();

/* ---------- Stat card stagger on scroll ---------- */
(function initStatCards() {
  const statCards = document.querySelectorAll('.stat-dark-card');
  if (!statCards.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => {
          entry.target.style.opacity = '1';
          entry.target.style.transform = 'translateY(0)';
        }, i * 80);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.2 });

  statCards.forEach(card => {
    card.style.opacity = '0';
    card.style.transform = 'translateY(24px)';
    card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(card);
  });
})();
