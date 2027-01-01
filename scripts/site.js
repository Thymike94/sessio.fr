(() => {
  const year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  // Le lien universel accepte les trois codes de campagne attendus par l’app.
  // Les boutiques et les adresses de contact restent sans paramètres de campagne.
  const source = new URLSearchParams(location.search);
  const campaign = new URLSearchParams();
  for (const key of ['utm_source', 'utm_medium', 'utm_campaign']) {
    const values = source.getAll(key);
    if (values.length !== 1 || !/^[a-z0-9_.-]{1,100}$/i.test(values[0])) continue;
    campaign.set(key, values[0].toLowerCase());
  }
  const publicQuery = campaign.size === 3 ? campaign.toString() : '';
  if (document.body.hasAttribute('data-app-fallback') && (location.search || location.hash)) {
    // Garder uniquement la campagne dans la barre d’adresse. Ne pas relancer
    // la navigation ni recopier un identifiant d’objectif dans les liens.
    const clean = new URL(location.href);
    clean.search = publicQuery;
    clean.hash = '';
    history.replaceState(null, '', clean);
  }
  if (publicQuery) {
    document.querySelectorAll('a[href="/app/"]').forEach((link) => {
      link.search = publicQuery;
    });
  }

  // Sur les pages secondaires, ne créer aucun événement de suivi.
  const groups = document.querySelectorAll('.store-actions');
  if (groups.length) {
    const ua = navigator.userAgent || '';
    const preferred = /Android/i.test(ua) ? 'google_play'
      : /iPhone|iPad|iPod/i.test(ua) ? 'app_store' : null;
    if (preferred) groups.forEach((group) => {
      const first = group.querySelector('[data-store="' + preferred + '"]');
      if (first) group.prepend(first);
    });
  }
  const header = document.querySelector('[data-header]');
  if (!header) return;

  const STORE_EVENTS = {
    app_store: 'app_store_click',
    google_play: 'google_play_click'
  };

  function emit(name, detail = {}) {
    const payload = { event: name, ...detail };
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(payload);
    window.dispatchEvent(new CustomEvent('sessio:analytics', { detail: payload }));
  }

  const syncHeader = () => header?.classList.toggle('is-scrolled', window.scrollY > 16);
  syncHeader();
  addEventListener('scroll', syncHeader, { passive: true });

  const storeLinks = [...document.querySelectorAll('[data-store]')];
  storeLinks.forEach((link) => {
    link.addEventListener('click', () => {
      const store = link.dataset.store;
      const placement = link.dataset.placement || 'unknown';
      emit('store_cta_click', { store, placement });
      if (placement === 'hero') emit('hero_store_click', { store });
      if (placement === 'midpage') emit('midpage_store_click', { store });
      if (placement === 'footer') emit('footer_store_click', { store });
      if (STORE_EVENTS[store]) emit(STORE_EVENTS[store], { placement });
    });
  });

  const heroActions = document.querySelector('#telecharger');
  if (heroActions && 'IntersectionObserver' in window) {
    let viewed = false;
    new IntersectionObserver((entries, observer) => {
      if (!viewed && entries.some((entry) => entry.isIntersecting)) {
        viewed = true;
        emit('store_cta_view', { placement: 'hero' });
        observer.disconnect();
      }
    }, { threshold: .35 }).observe(heroActions);
  }
})();
