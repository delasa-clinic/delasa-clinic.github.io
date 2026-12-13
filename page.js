'use strict';
// Script for the psychologist pages: language, page lighting and the mobile menu.
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const root = document.documentElement;

function setLight(light) {
  root.dataset.light = light;
  $$('[data-light-choice]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.lightChoice === light)));
  $('meta[name="theme-color"]').content = light === 'dusk' ? '#142c36' : '#f7eeda';
}
$$('[data-light-choice]').forEach(button => button.addEventListener('click', () => {
  setLight(button.dataset.lightChoice);
  try { localStorage.setItem('delasa-room-light', root.dataset.light); } catch {}
}));

function changeLanguage(language) {
  root.lang = language;
  root.dir = language === 'fa' ? 'rtl' : 'ltr';
  $$('[data-label-fa]').forEach(element => element.setAttribute('aria-label', element.getAttribute('data-label-' + language)));
  $$('[data-alt-fa]').forEach(element => { element.alt = element.getAttribute('data-alt-' + language); });
  document.title = document.body.getAttribute('data-title-' + language);
  // Keep the language when moving between pages.
  $$('a[href$=".html"], a[href*=".html#"]').forEach(link => {
    const url = new URL(link.getAttribute('href'), location.href);
    if (language === 'en') url.searchParams.set('lang', 'en'); else url.searchParams.delete('lang');
    link.href = url.href;
  });
}
const languageParam = new URLSearchParams(location.search).get('lang');
let initial = 'fa';
try { if (localStorage.getItem('delasa-site-language') === 'en') initial = 'en'; } catch {}
changeLanguage(['en', 'fa'].includes(languageParam) ? languageParam : initial);
setLight(root.dataset.light);
$('#language').addEventListener('click', () => {
  changeLanguage(root.lang === 'en' ? 'fa' : 'en');
  try { localStorage.setItem('delasa-site-language', root.lang); } catch {}
  const url = new URL(location.href);
  if (url.searchParams.has('lang')) { url.searchParams.set('lang', root.lang); history.replaceState(null, '', url); }
});

const menu = $('#mobile-nav');
const menuButton = $('#menu-button');
function openMenu(open) {
  menu.hidden = !open;
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.querySelector('use').setAttribute('href', open ? '#i-close' : '#i-menu');
}
menuButton.addEventListener('click', () => openMenu(menu.hidden));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !menu.hidden) { openMenu(false); menuButton.focus(); }
});
matchMedia('(min-width: 781px)').addEventListener('change', event => { if (event.matches) openMenu(false); });
