document.addEventListener('DOMContentLoaded', () => {
  // Header mobile menu toggle (Public Website & User Panel)
  const menuBtn = document.getElementById('mobile-menu-toggle');
  const mobileMenu = document.getElementById('mobile-menu');
  const iconOpen = document.getElementById('menu-icon-open');
  const iconClose = document.getElementById('menu-icon-close');

  const setHeaderMenu = (open) => {
    if (!menuBtn || !mobileMenu) return;
    menuBtn.setAttribute('aria-expanded', String(open));
    mobileMenu.classList.toggle('hidden', !open);
    if (iconOpen && iconClose) {
      iconOpen.classList.toggle('hidden', open);
      iconClose.classList.toggle('hidden', !open);
    }
  };

  if (menuBtn && mobileMenu) {
    menuBtn.addEventListener('click', () => {
      const isExpanded = menuBtn.getAttribute('aria-expanded') === 'true';
      setHeaderMenu(!isExpanded);
    });
  }

  // Responsive sidebar drawer (mobile) + LDG click collapse/expand (desktop)
  const sidebarToggle = document.getElementById('panel-sidebar-toggle');
  const sidebarClose = document.getElementById('panel-sidebar-close');
  const sidebar = document.getElementById('panel-sidebar');
  const sidebarBackdrop = document.getElementById('panel-sidebar-backdrop');
  const sidebarBrandToggle = document.getElementById('sidebar-collapse-btn');

  const setSidebar = (open) => {
    if (!sidebar) return;
    if (open) {
      sidebar.classList.remove('-translate-x-full');
      sidebarBackdrop?.classList.remove('hidden');
    } else {
      sidebar.classList.add('-translate-x-full');
      sidebarBackdrop?.classList.add('hidden');
    }
    sidebarToggle?.setAttribute('aria-expanded', String(open));
  };

  if (sidebar && localStorage.getItem('ldg_sidebar_collapsed') === '1') {
    sidebar.classList.add('ldg-sidebar-collapsed');
    sidebarBrandToggle?.setAttribute('aria-expanded', 'false');
  }

  sidebarBrandToggle?.addEventListener('click', () => {
    if (!sidebar) return;
    if (window.innerWidth >= 1024) {
      const collapsed = sidebar.classList.toggle('ldg-sidebar-collapsed');
      localStorage.setItem('ldg_sidebar_collapsed', collapsed ? '1' : '0');
      sidebarBrandToggle.setAttribute('aria-expanded', String(!collapsed));
    } else {
      const isClosed = sidebar.classList.contains('-translate-x-full');
      setSidebar(isClosed);
    }
  });

  sidebarToggle?.addEventListener('click', () => {
    const isClosed = sidebar?.classList.contains('-translate-x-full');
    setSidebar(Boolean(isClosed));
  });
  sidebarClose?.addEventListener('click', () => setSidebar(false));
  sidebarBackdrop?.addEventListener('click', () => setSidebar(false));

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      setHeaderMenu(false);
      setSidebar(false);
    }
  });

  // Quick Quote Widget (Homepage)
  const quoteForm = document.getElementById('quick-quote-form');
  const quoteHub = document.getElementById('quote-hub');
  const quoteHubOtherWrap = document.getElementById('quote-hub-other-wrap');
  const quoteHubOther = document.getElementById('quote-hub-other');
  const quoteCategory = document.getElementById('quote-category');
  const quoteDays = document.getElementById('quote-days');
  const quoteDate = document.getElementById('quote-date');
  const quoteTotal = document.getElementById('quote-total');
  const quoteSummary = document.getElementById('quote-summary');
  const quoteFeedback = document.getElementById('quote-feedback');

  if (quoteDate && !quoteDate.value) {
    const tomorrow = new Date(Date.now() + 86400000).toISOString().split('T')[0];
    quoteDate.value = tomorrow;
  }

  const toggleOtherHub = () => {
    if (!quoteHub || !quoteHubOtherWrap || !quoteHubOther) return;
    const isOther = quoteHub.value === '__other__';
    quoteHubOtherWrap.classList.toggle('hidden', !isOther);
    quoteHubOther.required = isOther;
    if (isOther) {
      quoteHubOther.focus();
    }
  };

  quoteHub?.addEventListener('change', toggleOtherHub);
  toggleOtherHub();

  const updateQuote = () => {
    if (!quoteCategory || !quoteDays || !quoteTotal || !quoteSummary) return;
    const rate = Number(quoteCategory.value || 0);
    const days = Math.max(1, Math.min(30, Number(quoteDays.value || 1)));
    const selectedOption = quoteCategory.options[quoteCategory.selectedIndex];
    const label = selectedOption?.dataset.label || 'Vehicle';
    const total = rate * days;

    quoteTotal.textContent = `₹${total.toLocaleString('en-IN')}`;
    quoteSummary.textContent = `${label} · ${days} day${days > 1 ? 's' : ''} · Unlimited km`;
  };

  quoteCategory?.addEventListener('change', updateQuote);
  quoteDays?.addEventListener('input', updateQuote);
  updateQuote();

  document.querySelectorAll('[data-select-category]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (!quoteCategory) return;
      quoteCategory.value = btn.getAttribute('data-select-category') || '2499';
      updateQuote();
      document.getElementById('quick-quote')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  });

  // Customer Reviews Carousel (Homepage)
  const track = document.getElementById('reviews-track');
  const prevBtn = document.getElementById('review-prev');
  const nextBtn = document.getElementById('review-next');
  const dots = document.querySelectorAll('[data-review-dot]');

  if (track && dots.length > 0) {
    let activeSlide = 0;
    const totalSlides = dots.length;

    const goToSlide = (index) => {
      activeSlide = (index + totalSlides) % totalSlides;
      track.style.transform = `translateX(-${activeSlide * 100}%)`;
      dots.forEach((dot, idx) => {
        const isActive = idx === activeSlide;
        dot.classList.toggle('bg-ldg-navy', isActive);
        dot.classList.toggle('w-6', isActive);
        dot.classList.toggle('bg-slate-300', !isActive);
        dot.classList.toggle('w-2.5', !isActive);
      });
    };

    prevBtn?.addEventListener('click', () => goToSlide(activeSlide - 1));
    nextBtn?.addEventListener('click', () => goToSlide(activeSlide + 1));
    dots.forEach((dot) => {
      dot.addEventListener('click', () => {
        goToSlide(Number(dot.getAttribute('data-review-dot') || 0));
      });
    });

    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!prefersReducedMotion) {
      let timer = setInterval(() => goToSlide(activeSlide + 1), 6000);
      const reviewsSection = document.getElementById('reviews');
      reviewsSection?.addEventListener('mouseenter', () => clearInterval(timer));
      reviewsSection?.addEventListener('mouseleave', () => {
        clearInterval(timer);
        timer = setInterval(() => goToSlide(activeSlide + 1), 6000);
      });
    }
  }
});
