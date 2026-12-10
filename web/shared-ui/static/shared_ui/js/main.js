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

  // Vehicle Listing Page: Filters, Hourly/Daily Tariff Chips & Book Now Modal
  const vehicleCards = document.querySelectorAll('[data-vehicle-card]');
  if (vehicleCards.length > 0) {
    const state = {
      transmission: 'All',
      fuel: 'All',
      seats: 'All',
      tariff: 'daily',
    };

    const countEl = document.getElementById('vehicle-count');
    const emptyEl = document.getElementById('vehicle-empty-state');

    const applyFilters = () => {
      let visible = 0;
      vehicleCards.forEach((card) => {
        const matchTrans = state.transmission === 'All' || card.dataset.transmission === state.transmission;
        const matchFuel = state.fuel === 'All' || card.dataset.fuel === state.fuel;
        const matchSeats = state.seats === 'All' || card.dataset.seats === state.seats;
        const show = matchTrans && matchFuel && matchSeats;
        card.classList.toggle('hidden', !show);
        if (show) visible += 1;
      });
      if (countEl) countEl.textContent = String(visible);
      emptyEl?.classList.toggle('hidden', visible > 0);
    };

    const updateTariffUI = () => {
      vehicleCards.forEach((card) => {
        const priceEl = card.querySelector('[data-tariff-price]');
        const unitEl = card.querySelector('[data-tariff-unit]');
        const badgeEl = card.querySelector('[data-tariff-badge]');
        const rate = state.tariff === 'hourly' ? Number(card.dataset.hourly || 0) : Number(card.dataset.daily || 0);
        if (priceEl) priceEl.textContent = `₹${rate.toLocaleString('en-IN')}`;
        if (unitEl) unitEl.textContent = state.tariff === 'hourly' ? '/hr' : '/day';
        if (badgeEl) badgeEl.textContent = state.tariff === 'hourly' ? 'Hourly' : 'Daily';
      });
    };

    document.querySelectorAll('[data-filter-group]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const group = btn.getAttribute('data-filter-group');
        const val = btn.getAttribute('data-filter-value') || 'All';
        if (!group) return;
        state[group] = val;

        document.querySelectorAll(`[data-filter-group="${group}"]`).forEach((sibling) => {
          const active = sibling === btn;
          const activeBg = group === 'seats' ? 'bg-ldg-gold' : 'bg-ldg-navy';
          const activeBorder = group === 'seats' ? 'border-ldg-gold' : 'border-ldg-navy';
          sibling.classList.toggle(activeBg, active);
          sibling.classList.toggle(activeBorder, active);
          sibling.classList.toggle('text-white', active);
          sibling.classList.toggle('bg-slate-50', !active);
          sibling.classList.toggle('text-slate-700', !active);
          sibling.classList.toggle('border-slate-200', !active);
        });
        applyFilters();
      });
    });

    document.querySelectorAll('[data-tariff-chip]').forEach((chip) => {
      chip.addEventListener('click', () => {
        state.tariff = chip.getAttribute('data-tariff-chip') || 'daily';
        document.querySelectorAll('[data-tariff-chip]').forEach((c) => {
          const active = c === chip;
          c.classList.toggle('bg-ldg-gold', active);
          c.classList.toggle('text-white', active);
          c.classList.toggle('shadow-sm', active);
          c.classList.toggle('text-emerald-100', !active);
        });
        updateTariffUI();
      });
    });

    document.getElementById('vehicle-filter-reset')?.addEventListener('click', () => {
      ['transmission', 'fuel', 'seats'].forEach((group) => {
        const allBtn = document.querySelector(`[data-filter-group="${group}"][data-filter-value="All"]`);
        allBtn?.click();
      });
    });

    // Book Now Modal
    const modal = document.getElementById('book-modal');
    const modalTitle = document.getElementById('book-modal-title');
    const modalMeta = document.getElementById('book-modal-meta');
    const modalCategory = document.getElementById('book-modal-category');
    const modalClose = document.getElementById('book-modal-close');

    document.querySelectorAll('[data-book-vehicle]').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (!modal) return;
        const model = btn.getAttribute('data-model') || 'Self-Drive Car';
        const category = btn.getAttribute('data-category') || 'Executive Sedan';
        const trans = btn.getAttribute('data-transmission') || 'Manual';
        const seats = btn.getAttribute('data-seats') || '5';
        if (modalTitle) modalTitle.textContent = `Book ${model}`;
        if (modalMeta) modalMeta.textContent = `${category} · ${trans} · ${seats} Seats · Unlimited km`;
        if (modalCategory) modalCategory.value = category;
        modal.classList.remove('hidden');
      });
    });

    modalClose?.addEventListener('click', () => modal?.classList.add('hidden'));
    modal?.addEventListener('click', (e) => {
      if (e.target === modal) modal.classList.add('hidden');
    });
  }
});
