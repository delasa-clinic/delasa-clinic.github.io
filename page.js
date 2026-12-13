'use strict';
// Script for the generated pages: language, page lighting, the mobile menu and podcast players.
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

// Podcast page: one player per episode; starting one pauses the others.
const players = $$('.ep-player');
function formatTime(seconds) {
  return Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0');
}
players.forEach(player => {
  const audio = player.querySelector('audio');
  const button = player.querySelector('.play-pause');
  const seek = player.querySelector('.seek');
  const track = player.querySelector('.wave-track');
  const elapsed = player.querySelector('.elapsed');
  const duration = player.querySelector('.duration');
  const fallbackLength = duration.textContent;
  const playLabels = { fa: button.dataset.labelFa, en: button.dataset.labelEn };
  function label() {
    const playing = !audio.paused;
    player.classList.toggle('playing', playing);
    const words = playing ? { fa: playLabels.fa.replace('پخش', 'مکث'), en: playLabels.en.replace('Play', 'Pause') } : playLabels;
    button.dataset.labelFa = words.fa;
    button.dataset.labelEn = words.en;
    button.setAttribute('aria-label', words[root.lang]);
  }
  function position() {
    const total = audio.duration;
    const known = Number.isFinite(total) && total > 0;
    elapsed.textContent = formatTime(audio.currentTime);
    seek.value = known ? (audio.currentTime / total) * 100 : 0;
    duration.textContent = known ? formatTime(total) : fallbackLength;
    track.style.setProperty('--played', seek.value + '%');
    seek.setAttribute('aria-valuetext', [formatTime(audio.currentTime), known ? formatTime(total) : ''].filter(Boolean).join(' / '));
  }
  button.addEventListener('click', () => {
    if (!audio.paused) { audio.pause(); return; }
    players.forEach(other => { if (other !== player) other.querySelector('audio').pause(); });
    audio.play().catch(() => { player.nextElementSibling.hidden = false; });
  });
  ['play', 'pause', 'ended'].forEach(event => audio.addEventListener(event, label));
  ['timeupdate', 'loadedmetadata', 'ended'].forEach(event => audio.addEventListener(event, position));
  seek.addEventListener('input', () => {
    if (Number.isFinite(audio.duration)) audio.currentTime = audio.duration * Number(seek.value) / 100;
  });
  player.hidden = false;
  player.nextElementSibling.hidden = true;
});
