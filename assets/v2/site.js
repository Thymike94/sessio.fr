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
    // Les liens internes ne doivent pas hériter de la campagne non plus.
    if (publicQuery) document.querySelectorAll('a[href^="#"]').forEach((link) => {
      link.href = location.origin + location.pathname + link.hash;
      link.addEventListener('click', (event) => {
        const target = document.getElementById(link.hash.slice(1));
        if (!target) return;
        event.preventDefault();
        target.tabIndex = -1;
        target.focus({preventScroll: true});
        target.scrollIntoView();
      });
    });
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


// Menu et renvois vers une question précise.
(() => {
  const menu = document.querySelector('.menu');
  const nav = document.getElementById('navigation');
  if (menu && nav) {
    const mobile = matchMedia('(max-width: 860px)');
    const open = () => menu.getAttribute('aria-expanded') === 'true';
    const setMenu = (expanded) => menu.setAttribute('aria-expanded', String(expanded));
    const sync = () => {
      menu.hidden = false;
      setMenu(false);
    };
    sync();
    mobile.addEventListener('change', sync);
    menu.addEventListener('click', () => {
      setMenu(!open());
      if (open()) nav.querySelector('a').focus({ preventScroll: true });
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && open()) {
        setMenu(false);
        menu.focus();
      }
    });
    document.addEventListener('click', (event) => {
      if (!menu.contains(event.target)) setMenu(false);
    });
    document.addEventListener('focusin', (event) => {
      if (!event.target.closest('.bar')) setMenu(false);
    });
  }
  const reveal = () => {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.tagName === 'DETAILS') target.open = true;
  };
  reveal();
  addEventListener('hashchange', reveal);
})();

// Démonstration locale. Le chrono est recalculé quand l’onglet revient au premier plan.
(() => {
  const phone = document.querySelector('.exercise');
  if (!phone || !CSS.supports('width', '1cqw')) return;
  const check = phone.querySelector('.check');
  const label = check.getAttribute('aria-label');
  const hint = check.querySelector('.try');
  const initialHint = hint.cloneNode(true);
  const watch = phone.querySelector('.watch');
  const display = phone.querySelector('.time');
  const status = phone.querySelector('[role=status]');
  let deadline = 0;
  let timer;
  function reset(message) {
    clearInterval(timer);
    deadline = 0;
    for (const element of phone.querySelectorAll('.done-set, .done-count, .watch')) element.hidden = true;
    check.setAttribute('aria-label', label);
    hint.replaceChildren(...initialHint.cloneNode(true).childNodes);
    status.textContent = message;
  }
  function tick() {
    const seconds = Math.ceil((deadline - Date.now()) / 1000);
    if (seconds <= 0) {
      if (watch.contains(document.activeElement)) check.focus({ preventScroll: true });
      reset('Repos terminé. Tu peux refaire la démonstration.');
      return;
    }
    const pad = (n) => String(n).padStart(2, '0');
    display.textContent = pad(Math.floor(seconds / 60)) + ':' + pad(seconds % 60);
  }
  check.hidden = false;
  check.addEventListener('click', () => {
    if (deadline) {
      reset('Démonstration réinitialisée.');
      return;
    }
    for (const element of phone.querySelectorAll('.done-set, .done-count, .watch')) element.hidden = false;
    check.setAttribute('aria-label', 'Réinitialiser la démonstration');
    hint.textContent = '↺ Rejouer';
    status.textContent = 'Série validée. Le repos de 90 secondes démarre.';
    deadline = Date.now() + 90000;
    tick();
    timer = setInterval(tick, 250);
  });
  for (const button of watch.querySelectorAll('[data-add]')) {
    button.addEventListener('click', () => {
      deadline = Math.min(deadline + Number(button.dataset.add) * 1000, Date.now() + 15 * 60000);
      tick();
      if (deadline) status.textContent = 'Temps restant ' + display.textContent;
    });
  }
  watch.querySelector('[data-stop]').addEventListener('click', () => {
    reset('Repos passé. Tu peux refaire la démonstration.');
    check.focus({ preventScroll: true });
  });
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && deadline) tick();
  });
})();

// Les captures et les thèmes restent sur cet appareil, sans stockage de préférence.
(() => {
  const features = document.querySelector('.features');
  if (!features) return;
  const links = [...features.querySelectorAll('.feature')];
  const screen = document.querySelector('#screen');
  const swatches = document.querySelector('.swatches');
  const state = document.querySelector('.showcase [role=status]');
  const note = document.createElement('p');
  note.className = 'tour-note';
  features.after(note);
  let color = 'black';
  function select(link, announce = true) {
    const home = link.dataset.screen === 'accueil';
    const title = link.querySelector('.full').textContent;
    const badge = link.querySelector('.maxlabel');
    const desc = link.querySelector('.description').textContent;
    for (const item of links) {
      if (item === link) item.setAttribute('aria-current', 'true');
      else item.removeAttribute('aria-current');
    }
    const name = document.createElement('strong');
    name.textContent = title + (badge ? ' MAX. ' : '. ');
    note.replaceChildren(name, desc);
    swatches.hidden = !home;
    screen.src = home ? '/assets/v2/accueil-' + color + '.webp' : link.href;
    screen.alt = link.dataset.alt + (home ? ' Thème ' + color + '.' : '');
    if (announce) state.textContent = name.textContent + desc;
  }
  for (const link of links) {
    link.addEventListener('click', (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      select(link);
    });
  }
  for (const button of swatches.querySelectorAll('button')) {
    button.addEventListener('click', () => {
      color = button.dataset.color;
      for (const item of swatches.querySelectorAll('button')) item.setAttribute('aria-pressed', String(item === button));
      select(features.querySelector('[data-screen="accueil"]'), false);
      state.textContent = 'Thème ' + button.textContent;
    });
  }
  select(links[0], false);
})();
