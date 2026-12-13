'use strict';

const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const root = document.documentElement;
const lightButtons = $$('[data-light-choice]');
const mural = $('.room-mural');
const lightDescriptions = {
  day: { fa: 'تصویرسازی دو صندلی و دو استکان چای در روشنایی روز، رو به کوه‌های البرز', en: 'An illustrated room with two chairs and tea overlooking the Alborz Mountains in daylight' },
  dusk: { fa: 'تصویرسازی همان اتاق با دو صندلی، در نور ماه هلال بر فراز البرز', en: 'The same illustrated room at dusk, with a crescent moon above the Alborz Mountains' }
};
function setLight(light) {
  root.dataset.light = light;
  lightButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.lightChoice === light)));
  mural.setAttribute('aria-label', lightDescriptions[light][root.lang]);
  $('meta[name="theme-color"]').content = light === 'dusk' ? '#142c36' : '#f7eeda';
}
lightButtons.forEach(button => button.addEventListener('click', () => {
  setLight(button.dataset.lightChoice);
  try { localStorage.setItem('delasa-room-light', root.dataset.light); } catch {}
}));

const rooms = [
  { file: 'reception-1', fa: ['پذیرش کلینیک', 'میز پذیرش دل‌آسا کنار درخت و پنجره'], en: ['Reception', 'Del Asa reception desk beside a tree and a sunlit window'] },
  { file: 'therapy-1', fa: ['اتاق گفت‌وگو', 'صندلی‌های اتاق گفت‌وگو در دل‌آسا'], en: ['Conversation room', 'Armchairs arranged for a conversation in the therapy room'] },
  { file: 'lounge-2', fa: ['فضای انتظار', 'صندلی‌های راحتی در فضای انتظار'], en: ['Waiting lounge', 'Soft seating in the waiting lounge' ] },
  { file: 'therapy-3', fa: ['اتاق درمان', 'مبل‌های روشن و پنجرهٔ اتاق درمان'], en: ['Therapy room', 'Curved seating and a window in a therapy room'] },
  { file: 'corridor', fa: ['راهروی کلینیک', 'راهروی نورپردازی‌شدهٔ کلینیک و درخت کنار دیوار'], en: ['The corridor', 'The softly lit corridor with a tree by the wall'] },
  { file: 'reception-2', fa: ['ورودی کلینیک', 'نمای ورودی کلینیک و پیشخوان پذیرش'], en: ['The entrance', 'The clinic entrance beside the reception counter'] }
];
const thumbnails = $$('.room-thumb');
const roomPhoto = $('#room-photo');
const viewer = $('#room-viewer');
function displayLargePhoto() {
  const room = rooms[currentRoom];
  const [caption, alt] = room[root.lang];
  $('#viewer-photo').src = 'assets/' + room.file + '.webp';
  $('#viewer-photo').alt = alt;
  $('#viewer-caption').textContent = caption;
  const number = new Intl.NumberFormat(root.lang);
  $('#viewer-index').textContent = number.format(currentRoom + 1) + ' / ' + number.format(rooms.length);
}
let currentRoom = 0;
function selectRoom(index) {
  currentRoom = index;
  const room = rooms[index];
  const [caption, alt] = room[root.lang];
  roomPhoto.src = 'assets/' + room.file + '.webp';
  roomPhoto.alt = alt;
  $('#room-caption').textContent = caption;
  if (viewer.open) displayLargePhoto();
  thumbnails.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
}
thumbnails.forEach((button, i) => button.addEventListener('click', () => selectRoom(i)));

$('#enlarge-room').addEventListener('click', () => {
  displayLargePhoto();
  viewer.showModal();
});
$('#close-viewer').addEventListener('click', () => viewer.close());
function stepRoom(delta) { selectRoom((currentRoom + delta + rooms.length) % rooms.length); }
$('#next-room').addEventListener('click', () => stepRoom(1));
$('#previous-room').addEventListener('click', () => stepRoom(-1));
viewer.addEventListener('keydown', event => {
  if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
  event.preventDefault();
  const nextKey = root.dir === 'rtl' ? 'ArrowLeft' : 'ArrowRight';
  stepRoom(event.key === nextKey ? 1 : -1);
});

const audio = $('#episode');
const player = $('#player');
const playButton = $('.play-pause');
const seek = $('#seek');
const elapsed = $('#elapsed');
const episodeRows = $$('.ep-row');
let currentEpisode = episodeRows[0];
function playerLabel() {
  const title = currentEpisode ? currentEpisode.dataset[root.lang] : '';
  const words = audio.paused
    ? { fa: 'پخش ' + title, en: 'Play ' + title }
    : { fa: 'مکث ' + title, en: 'Pause ' + title };
  playButton.setAttribute('aria-label', words[root.lang]);
  player.classList.toggle('playing', !audio.paused);
  $('.record-set').classList.toggle('spinning', !audio.paused);
  episodeRows.forEach(row => row.classList.toggle('playing', row === currentEpisode && !audio.paused));
}
function formatTime(seconds) {
  return Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0');
}
function updatePosition() {
  const total = audio.duration;
  const known = Number.isFinite(total) && total > 0;
  elapsed.textContent = formatTime(audio.currentTime);
  seek.value = known ? (audio.currentTime / total) * 100 : 0;
  $('#duration').textContent = known ? formatTime(total) : (currentEpisode?.dataset.length || '–:––');
  $('.wave-track').style.setProperty('--played', seek.value + '%');
  seek.setAttribute('aria-valuetext', [formatTime(audio.currentTime), known ? formatTime(total) : ''].filter(Boolean).join(' / '));
}
async function play() {
  try {
    await audio.play();
    $('#audio-message').hidden = true;
  } catch {
    $('#audio-message').hidden = false;
  }
}
playButton.addEventListener('click', () => { if (audio.paused) play(); else audio.pause(); });
['play', 'pause', 'ended'].forEach(event => audio.addEventListener(event, playerLabel));
['timeupdate', 'loadedmetadata', 'ended', 'emptied'].forEach(event => audio.addEventListener(event, updatePosition));
seek.addEventListener('input', () => {
  if (Number.isFinite(audio.duration)) audio.currentTime = audio.duration * Number(seek.value) / 100;
});
function showEpisodeTitle() {
  if (!currentEpisode) return;
  const [fa, en] = $$('#now-playing > span');
  fa.textContent = currentEpisode.dataset.fa;
  en.textContent = currentEpisode.dataset.en;
}
episodeRows.forEach(row => row.addEventListener('click', () => {
  if (row === currentEpisode) { if (audio.paused) play(); else audio.pause(); return; }
  currentEpisode = row;
  episodeRows.forEach(other => other.setAttribute('aria-pressed', String(other === row)));
  audio.src = row.dataset.src;
  $('#audio-message a').href = row.dataset.src;
  showEpisodeTitle();
  updatePosition();
  play();
}));
audio.hidden = true;
player.hidden = false;

function changeLanguage(language) {
  root.lang = language;
  root.dir = language === 'fa' ? 'rtl' : 'ltr';
  $$('[data-label-fa]').forEach(element => element.setAttribute('aria-label', element.getAttribute('data-label-' + language)));
  setLight(root.dataset.light);
  selectRoom(currentRoom);
  document.title = language === 'fa' ? 'دل‌آسا | کلینیک روانشناسی و روان‌درمانی' : 'Del Asa | Psychology & Psychotherapy Clinic';
  playerLabel();
  updatePosition();
}
const languageParam = new URLSearchParams(location.search).get('lang');
let initial = 'fa';
try { if (localStorage.getItem('delasa-site-language') === 'en') initial = 'en'; } catch {}
changeLanguage(['en', 'fa'].includes(languageParam) ? languageParam : initial);
$('#language').addEventListener('click', () => {
  changeLanguage(root.lang === 'en' ? 'fa' : 'en');
  try { localStorage.setItem('delasa-site-language', root.lang); } catch {}
  if (location.search.includes('lang=')) {
    const url = new URL(location.href);
    url.searchParams.set('lang', root.lang);
    history.replaceState(null, '', url);
  }
});

const menu = $('#mobile-nav');
const menuButton = $('#menu-button');
function openMenu(open) {
  menu.hidden = !open;
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.querySelector('use').setAttribute('href', open ? '#i-close' : '#i-menu');
}
menuButton.addEventListener('click', () => openMenu(menu.hidden));
$$('#mobile-nav a').forEach(link => link.addEventListener('click', () => openMenu(false)));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !menu.hidden) { openMenu(false); menuButton.focus(); }
});
matchMedia('(min-width: 781px)').addEventListener('change', event => { if (event.matches) openMenu(false); });

function selectMode(mode) {
  for (const button of $$('[data-mode]')) {
    const active = mode === button.dataset.mode;
    button.setAttribute('aria-pressed', String(active));
    document.getElementById(button.dataset.mode).hidden = !active;
  }
}
$$('[data-mode]').forEach(button => button.addEventListener('click', () => selectMode(button.dataset.mode)));
$('.fact.abroad').addEventListener('click', () => selectMode('abroad'));
if (location.hash === '#abroad') selectMode('abroad');
$('.fact.in-person').addEventListener('click', () => selectMode('in-person'));
const openHeart = $('#open-heart');
function showReducedFee() { openHeart.open = true; }
$('a[href="#open-heart"]').addEventListener('click', showReducedFee);
if (location.hash === '#open-heart') showReducedFee();

for (const dialog of [viewer]) {
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  });
}
