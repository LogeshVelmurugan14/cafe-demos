(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hasGsap = window.gsap && window.ScrollTrigger && window.SplitType;
  // If a CDN library failed, show everything without animation rather than hidden content.
  if (!hasGsap || reduce) root.classList.remove('js-reveal');

  /* ---------- Smooth scroll ---------- */
  let lenis = null;
  if (window.Lenis && !reduce) {
    lenis = new Lenis({ duration: 1.15, easing: t => Math.min(1, 1.001 - Math.pow(2, -10 * t)), smoothWheel: true });
    if (hasGsap) {
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(t => lenis.raf(t * 1000));
      gsap.ticker.lagSmoothing(0);
    } else {
      const raf = t => { lenis.raf(t); requestAnimationFrame(raf); };
      requestAnimationFrame(raf);
    }
  }
  const scrollTo = target => lenis ? lenis.scrollTo(target, { offset: -70 }) : $(target)?.scrollIntoView({ behavior: 'smooth' });
  $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
    const id = a.getAttribute('href');
    if (id.length < 2 || !$(id)) return;
    e.preventDefault();
    document.body.classList.remove('nav-open');
    lenis?.start();
    scrollTo(id);
  }));

  /* ---------- Header: solid after hero, hides on scroll down ---------- */
  const header = $('.header');
  let lastY = 0;
  const onScroll = () => {
    const y = scrollY;
    header.classList.toggle('solid', y > 40);
    header.classList.toggle('hidden', y > 600 && y > lastY && !document.body.classList.contains('nav-open'));
    lastY = y;
    const max = document.documentElement.scrollHeight - innerHeight;
    toTop.classList.toggle('show', y > 700);
    ring.style.strokeDashoffset = 138 - 138 * Math.min(1, y / max);
  };
  const toTop = $('.to-top'), ring = $('.to-top .ring circle');
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  toTop.addEventListener('click', () => lenis ? lenis.scrollTo(0) : scrollTo('#top'));

  /* ---------- Mobile drawer ---------- */
  $('.burger').addEventListener('click', () => {
    const open = document.body.classList.toggle('nav-open');
    $('.burger').setAttribute('aria-expanded', open);
    open ? lenis?.stop() : lenis?.start();
  });

  /* ---------- Sliders ---------- */
  if (window.Swiper) {
    const dots = $$('.hero-dots button');
    const hero = new Swiper('.hero .swiper', {
      effect: 'fade', fadeEffect: { crossFade: true }, speed: 1400, loop: true,
      autoplay: reduce ? false : { delay: 5500, disableOnInteraction: false },
      on: { slideChange(s) { dots.forEach((d, i) => d.classList.toggle('on', i === s.realIndex)); } }
    });
    dots.forEach((d, i) => d.addEventListener('click', () => hero.slideToLoop(i)));
    new Swiper('.favs .swiper', {
      slidesPerView: 'auto', spaceBetween: 24, speed: 900, grabCursor: true,
      navigation: { prevEl: '.favs .prev', nextEl: '.favs .next' }
    });
  }

  /* ---------- Menu tabs ---------- */
  const tabs = $$('.tab');
  tabs.forEach(tab => tab.addEventListener('click', () => {
    tabs.forEach(t => t.setAttribute('aria-selected', t === tab));
    $$('.panel').forEach(p => { p.hidden = p.id !== tab.getAttribute('aria-controls'); });
    const cards = $$('#' + tab.getAttribute('aria-controls') + ' .dish');
    if (hasGsap && !reduce) gsap.fromTo(cards, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: .8, stagger: .08, ease: 'power3.out' });
    window.ScrollTrigger?.refresh();
  }));

  /* ---------- Reservation modal -> WhatsApp ---------- */
  const modal = $('.modal');
  const openModal = () => { modal.classList.add('open'); modal.setAttribute('aria-hidden', 'false'); lenis?.stop(); setTimeout(() => $('input', modal).focus(), 300); };
  const closeModal = () => { modal.classList.remove('open'); modal.setAttribute('aria-hidden', 'true'); lenis?.start(); };
  $$('[data-reserve]').forEach(b => b.addEventListener('click', e => { e.preventDefault(); document.body.classList.remove('nav-open'); openModal(); }));
  $('.close', modal).addEventListener('click', closeModal);
  modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });
  addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });
  if (!sessionStorage.getItem('reserve-shown')) setTimeout(() => { if (!modal.classList.contains('open')) { openModal(); sessionStorage.setItem('reserve-shown', 1); } }, 15000);
  $('form', modal).addEventListener('submit', e => {
    e.preventDefault();
    const f = new FormData(e.target);
    const msg = `Hi ${document.body.dataset.name}, I'd like to reserve a table.\nName: ${f.get('name')}\nPhone: ${f.get('phone')}\nDate: ${f.get('date')}\nTime: ${f.get('time')}\nGuests: ${f.get('guests')}`;
    open(`https://wa.me/${document.body.dataset.wa}?text=${encodeURIComponent(msg)}`, '_blank', 'noopener');
    closeModal();
  });

  /* ---------- Map loads only when near the viewport ---------- */
  const map = $('.map[data-src]');
  if (map) new IntersectionObserver((es, o) => {
    if (!es[0].isIntersecting) return;
    map.innerHTML = `<iframe src="${map.dataset.src}" title="Map" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>`;
    o.disconnect();
  }, { rootMargin: '400px' }).observe(map);

  if (!hasGsap || reduce) return;

  /* ---------- GSAP animations ---------- */
  gsap.registerPlugin(ScrollTrigger);

  // Headings: split into lines, each masked, sliding up staggered.
  $$('[data-split]').forEach(el => {
    const split = new SplitType(el, { types: 'lines' });
    split.lines.forEach(line => { const m = document.createElement('div'); m.style.overflow = 'hidden'; line.parentNode.insertBefore(m, line); m.appendChild(line); });
    el.style.visibility = 'visible';
    const inHero = el.closest('.hero');
    gsap.from(split.lines, {
      yPercent: 110, duration: 1.2, stagger: .12, ease: 'power4.out', delay: inHero ? .3 : 0,
      scrollTrigger: inHero ? null : { trigger: el, start: 'top 88%' },
      onComplete: () => split.revert()
    });
  });

  // Hero bits after the heading
  gsap.from('.hero .eyebrow, .hero p, .hero .actions, .hero-stats', { y: 30, opacity: 0, duration: 1, stagger: .12, ease: 'power3.out', delay: .7 });

  // Generic fade-up, batched so siblings stagger
  ScrollTrigger.batch('.fade-up', {
    start: 'top 90%',
    onEnter: els => gsap.to(els, { opacity: 1, y: 0, duration: 1, stagger: .1, ease: 'power3.out', overwrite: true })
  });

  // Images wipe up from the bottom
  $$('.clip-img').forEach(el => gsap.to(el, {
    clipPath: 'inset(0% 0 0 0)', duration: 1.4, ease: 'power4.inOut',
    scrollTrigger: { trigger: el, start: 'top 85%' }
  }));

  // Counters
  $$('[data-count]').forEach(el => {
    const end = parseFloat(el.dataset.count), dec = (el.dataset.count.split('.')[1] || '').length;
    const o = { v: 0 };
    gsap.to(o, { v: end, duration: 2, ease: 'power2.out', delay: el.closest('.hero') ? 1 : 0,
      scrollTrigger: el.closest('.hero') ? null : { trigger: el, start: 'top 90%' },
      onUpdate: () => { el.textContent = o.v.toLocaleString('en-IN', { minimumFractionDigits: dec, maximumFractionDigits: dec }); } });
  });

  // Parallax
  $$('[data-parallax]').forEach(el => gsap.to(el, {
    yPercent: parseFloat(el.dataset.parallax), ease: 'none',
    scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: true }
  }));
})();
