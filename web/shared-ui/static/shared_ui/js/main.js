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

  // Responsive sidebar drawer (Staff Panel, Web Admin, Shared UI)
  const sidebarToggle = document.getElementById('panel-sidebar-toggle');
  const sidebarClose = document.getElementById('panel-sidebar-close');
  const sidebar = document.getElementById('panel-sidebar');
  const sidebarBackdrop = document.getElementById('panel-sidebar-backdrop');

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
});
