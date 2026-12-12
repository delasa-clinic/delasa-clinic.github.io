(() => {
  const html = document.documentElement;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];

  /* ---------- language (fa / en) ---------- */
  const setLang = (lang) => {
    html.dataset.lang = lang;
    html.lang = lang;
    html.dir = lang === 'fa' ? 'rtl' : 'ltr';
    $$('option[data-fa]').forEach(o => (o.textContent = o.dataset[lang]));
    try { localStorage.setItem('delasa-lang', lang); } catch (e) {}
  };
  let saved = null;
  try { saved = localStorage.getItem('delasa-lang'); } catch (e) {}
  const fromUrl = new URLSearchParams(location.search).get('lang');
  setLang(fromUrl || saved || 'fa');
  $('#langToggle').addEventListener('click', () => setLang(html.dataset.lang === 'fa' ? 'en' : 'fa'));

  /* ---------- nav ---------- */
  const nav = $('#nav');
  const onScroll = () => nav.classList.toggle('is-scrolled', scrollY > 30);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---------- day / evening ---------- */
  const setTime = (t) => { html.dataset.time = t; try { localStorage.setItem('delasa-time', t); } catch (e) {} };
  let savedTime = null; try { savedTime = localStorage.getItem('delasa-time'); } catch (e) {}
  setTime(new URLSearchParams(location.search).get('time') || savedTime || 'day');
  $('#timeToggle').addEventListener('click', () => setTime(html.dataset.time === 'day' ? 'evening' : 'day'));

  /* ---------- the walk: door, rooms, corridor light ---------- */
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const door = $('#door'), stage = $('.door__stage');
  const rooms = $$('.room');
  const rail = $('#rail'), railFill = $('#railFill'), railLinks = $$('#rail a');
  const stops = $$('[data-room-id]');
  const ease = (t) => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  let ticking = false;
  const walk = () => {
    ticking = false;
    const vh = innerHeight;
    // door: 0 = standing outside, 1 = through the arch
    const r = door.getBoundingClientRect();
    const p = Math.min(Math.max(-r.top / (r.height - vh), 0), 1);
    stage.style.setProperty('--e', reduce ? 0 : ease(p).toFixed(4));
    // rooms: you drift forward into each photo as you pass through
    rooms.forEach(room => {
      const b = room.getBoundingClientRect();
      if (b.bottom < 0 || b.top > vh) return;
      const q = Math.min(Math.max((vh - b.top) / (b.height + vh), 0), 1);
      const scene = $('.scene', room);
      if (scene && !reduce) scene.style.setProperty('--zoom', (1 + q * 0.16).toFixed(4));
    });
    // corridor light
    const docH = document.documentElement.scrollHeight - vh;
    railFill.style.setProperty('--rail', (scrollY / docH * 100).toFixed(2) + '%');
    rail.classList.toggle('is-on', p > 0.95);
    let here = 0;
    stops.forEach((s, i) => { if (s.getBoundingClientRect().top < vh * 0.5) here = i; });
    railLinks.forEach((a, i) => { a.classList.toggle('is-here', i === here); a.classList.toggle('is-past', i < here); });
  };
  const onWalk = () => { if (!ticking) { ticking = true; requestAnimationFrame(walk); } };
  addEventListener('scroll', onWalk, { passive: true });
  addEventListener('resize', onWalk);
  walk();

  /* ---------- reveal on scroll ---------- */
  const io = new IntersectionObserver((entries) => {
    entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  $$('.reveal').forEach(el => io.observe(el));

  /* ---------- breathing guide ---------- */
  const breath = $('#breath'), label = $('#breathLabel');
  const words = {
    in:   { fa: 'دم…', en: 'Breathe in…' },
    hold: { fa: 'نگه دار…', en: 'Hold…' },
    out:  { fa: 'بازدم…', en: 'Let it go…' },
    done: { fa: 'خوش آمدی 🌱', en: 'Welcome 🌱' },
  };
  const say = (k) => (label.innerHTML = `<span class="fa">${words[k].fa}</span><span class="en">${words[k].en}</span>`);
  let timer = null;
  const wait = (ms) => new Promise(r => (timer = setTimeout(r, ms)));
  breath.addEventListener('click', async () => {
    if (breath.classList.contains('is-running')) return;
    breath.classList.add('is-running');
    for (let i = 0; i < 3; i++) {
      breath.classList.remove('is-out'); breath.classList.add('is-in'); say('in'); await wait(4000);
      say('hold'); await wait(4000);
      breath.classList.remove('is-in'); breath.classList.add('is-out'); say('out'); await wait(6000);
    }
    breath.classList.remove('is-out', 'is-running'); say('done');
  });

  /* ---------- "which sounds like you" ---------- */
  const chips = $$('.chip'), panels = $$('.panel');
  chips.forEach(c => c.addEventListener('click', () => {
    chips.forEach(x => x.classList.toggle('is-active', x === c));
    panels.forEach(p => p.classList.toggle('is-active', p.dataset.panel === c.dataset.feel));
  }));

  /* ---------- letter expand ---------- */
  const letter = $('.letter');
  $('#letterToggle').addEventListener('click', (e) => {
    const open = letter.classList.toggle('is-open');
    e.currentTarget.innerHTML = open
      ? '<span class="fa">بستن</span><span class="en">Close the letter</span>'
      : '<span class="fa">ادامه دل‌نوشته</span><span class="en">Read the full letter</span>';
  });

  /* ---------- podcast player ---------- */
  const player = $('#player');
  const audio = $('audio', player), wave = $('.player__wave', player);
  const bars = $$('i', wave), timeEl = $('.player__time', player);
  const fmt = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
  const paint = () => {
    const d = audio.duration || 0, p = d ? audio.currentTime / d : 0;
    const k = Math.floor(p * bars.length);
    bars.forEach((b, i) => { b.classList.toggle('is-played', i < k); b.classList.toggle('is-now', i === k && !audio.paused); });
    wave.setAttribute('aria-valuenow', Math.round(p * 100));
    timeEl.textContent = audio.paused && !audio.currentTime && d ? fmt(d) : fmt(audio.currentTime);
  };
  $('.player__btn', player).addEventListener('click', () => (audio.paused ? audio.play() : audio.pause()));
  audio.addEventListener('play', () => player.classList.add('is-playing'));
  audio.addEventListener('pause', () => { player.classList.remove('is-playing'); paint(); });
  audio.addEventListener('ended', () => { audio.currentTime = 0; paint(); });
  ['timeupdate', 'loadedmetadata'].forEach(ev => audio.addEventListener(ev, paint));
  paint();
  const seek = (p) => { if (audio.duration) { audio.currentTime = Math.min(Math.max(p, 0), 1) * audio.duration; paint(); } };
  wave.addEventListener('click', (e) => { const r = wave.getBoundingClientRect(); seek((e.clientX - r.left) / r.width); });
  wave.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') { audio.currentTime += 10; paint(); }
    if (e.key === 'ArrowLeft') { audio.currentTime -= 10; paint(); }
    if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); audio.paused ? audio.play() : audio.pause(); }
  });

  /* ---------- presets from "request" links ---------- */
  $$('[data-preset]').forEach(a => a.addEventListener('click', () => {
    $('select[name="who"]').value = a.dataset.preset;
  }));

  /* ---------- booking form ----------
     Front-end only. Connect to your booking backend, a form service
     (e.g. Formspree) or WhatsApp by replacing the block marked SEND. */
  const form = $('#bookForm');
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    let ok = true;
    $$('[required]', form).forEach(inp => {
      const bad = !inp.value.trim();
      inp.closest('.field').classList.toggle('is-invalid', bad);
      if (bad) ok = false;
    });
    if (!ok) return;
    const data = Object.fromEntries(new FormData(form));
    data.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    data.lang = html.dataset.lang;
    // SEND: fetch('https://your-endpoint', { method: 'POST', body: JSON.stringify(data) })
    console.log('[Del Asa] booking request', data);
    $('#formDone').hidden = false;
  });

  ($('#year') || {}).textContent = new Date().getFullYear();
})();
