'use strict';
// Behaviour for the sections added to the Astra design: booking form,
// select labels that follow the site language, and "let me know" presets.
(() => {
  const root = document.documentElement;
  const form = document.getElementById('book-form');
  if (!form) return;

  // <option> can't hold the [lang] spans the rest of the site uses, so
  // relabel them whenever the language changes.
  const relabel = () => form.querySelectorAll('option[data-fa]').forEach(o => {
    o.textContent = o.dataset[root.lang === 'en' ? 'en' : 'fa'];
  });
  new MutationObserver(relabel).observe(root, { attributes: true, attributeFilter: ['lang'] });
  relabel();

  document.querySelectorAll('[data-preset]').forEach(a => a.addEventListener('click', () => {
    form.elements.who.value = a.dataset.preset;
  }));
  // the Open Heart accordion in the visit card can lead straight to a request
  const openHeart = document.getElementById('open-heart');
  if (openHeart) {
    const link = document.createElement('a');
    link.className = 'text-button';
    link.href = '#book';
    link.innerHTML = '<span lang="fa">درخواست جلسهٔ دل‌باز</span><span lang="en">Request an Open Heart session</span>';
    link.addEventListener('click', () => { form.elements.who.value = 'openheart'; });
    openHeart.append(link);
  }

  // Front-end only: connect SEND to a booking service, a form backend or WhatsApp.
  form.addEventListener('submit', e => {
    e.preventDefault();
    let ok = true;
    form.querySelectorAll('[required]').forEach(input => {
      const bad = !input.value.trim();
      input.closest('.field').classList.toggle('is-invalid', bad);
      if (bad) ok = false;
    });
    if (!ok) { form.querySelector('.is-invalid input').focus(); return; }
    const data = Object.fromEntries(new FormData(form));
    data.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    data.lang = root.lang;
    // SEND: fetch('https://your-endpoint', { method: 'POST', body: JSON.stringify(data) })
    console.log('[Del Asa] booking request', data);
    document.getElementById('form-done').hidden = false;
  });
})();
