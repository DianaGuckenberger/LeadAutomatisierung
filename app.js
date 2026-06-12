'use strict';

/* ═══════════════════════════════════════════
   Kiez-Tandem — App Logic
   Storage: localStorage (no server needed)
   ════════════════════════════════════════════ */

const STORAGE_KEY = 'kiez_tandem_eintraege';

/* ─── Helpers ─────────────────────────────────────────────────────── */

function loadEntries() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
  } catch {
    return [];
  }
}

function saveEntries(entries) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
}

function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit', year: 'numeric' });
}

/* ─── Screen navigation ─────────────────────────────────────────────── */

function showScreen(id) {
  document.querySelectorAll('.screen').forEach(s => {
    s.hidden = true;
    s.classList.remove('active');
  });
  const target = document.getElementById(id);
  target.hidden = false;
  target.classList.add('active');

  // Focus first heading or interactive element for screen-reader users
  const heading = target.querySelector('h1, h2, [role="status"]');
  if (heading) {
    heading.setAttribute('tabindex', '-1');
    heading.focus({ preventScroll: false });
  }

  if (id === 'screen-list') renderList('all');
}

/* ─── Form ─────────────────────────────────────────────────────────── */

let currentType = 'help';  // 'help' | 'offer'

function showForm(type) {
  currentType = type;

  const isHelp   = type === 'help';
  const title    = isHelp ? '🙋 Ich brauche Hilfe' : '🤝 Ich möchte helfen';
  const aufgabeLabel = isHelp
    ? 'Wobei brauchen Sie Hilfe?'
    : 'Was können Sie anbieten?';

  document.getElementById('form-title').textContent = title;
  document.getElementById('aufgabe-label-text').textContent = aufgabeLabel;

  // Reset
  document.getElementById('entry-form').reset();
  clearValidation();

  showScreen('screen-form');
}

function clearValidation() {
  document.querySelectorAll('.field-error').forEach(el => { el.textContent = ''; });
  document.querySelectorAll('[aria-invalid]').forEach(el => {
    el.removeAttribute('aria-invalid');
  });
}

function validateField(input) {
  const error = input.closest('.field').querySelector('.field-error');
  if (!input.value.trim()) {
    input.setAttribute('aria-invalid', 'true');
    error.textContent = 'Bitte füllen Sie dieses Feld aus.';
    return false;
  }
  input.removeAttribute('aria-invalid');
  error.textContent = '';
  return true;
}

function submitForm(event) {
  event.preventDefault();
  clearValidation();

  const form   = event.target;
  const name   = form.elements['name'];
  const ort    = form.elements['ortsteil'];
  const aufg   = form.elements['aufgabe'];
  const kontak = form.elements['kontakt'];

  const valid = [name, ort, aufg, kontak].map(validateField).every(Boolean);

  if (!valid) {
    // Focus first invalid field
    const first = form.querySelector('[aria-invalid="true"]');
    if (first) first.focus();
    return;
  }

  const entry = {
    id:       crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36),
    type:     currentType,
    name:     name.value.trim(),
    ortsteil: ort.value,
    aufgabe:  aufg.value.trim(),
    kontakt:  kontak.value.trim(),
    date:     new Date().toISOString(),
  };

  const entries = loadEntries();
  entries.unshift(entry);
  saveEntries(entries);

  // Confirmation
  const isHelp = currentType === 'help';
  document.getElementById('confirm-text').innerHTML =
    `Ihr Eintrag wurde gespeichert, <strong>${escapeHtml(entry.name)}</strong>.<br>` +
    (isHelp
      ? 'Wir hoffen, dass sich bald jemand bei Ihnen meldet!'
      : 'Danke, dass Sie helfen! Andere Nachbarn können Ihren Eintrag sehen.');

  showScreen('screen-confirm');
}

/* ─── List & filter ─────────────────────────────────────────────────── */

let activeFilter = 'all';

function filterList(filter, btn) {
  activeFilter = filter;
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderList(filter);
}

function renderList(filter) {
  activeFilter = filter || activeFilter;
  const container = document.getElementById('list-container');
  const empty     = document.getElementById('list-empty');
  const all       = loadEntries();
  const shown     = activeFilter === 'all' ? all : all.filter(e => e.type === activeFilter);

  container.innerHTML = '';

  if (shown.length === 0) {
    empty.hidden = false;
    return;
  }
  empty.hidden = true;

  shown.forEach(entry => {
    const card = document.createElement('article');
    card.className = `entry-card type-${entry.type}`;
    card.setAttribute('aria-label',
      `${entry.type === 'help' ? 'Hilfe gesucht' : 'Hilfe angeboten'} von ${entry.name}`);

    const badge = entry.type === 'help' ? '🙋 Hilfe gesucht' : '🤝 Hilfe angeboten';

    card.innerHTML = `
      <span class="entry-badge">${badge}</span>
      <p class="entry-name">${escapeHtml(entry.name)}</p>
      <p class="entry-ortsteil">📍 ${escapeHtml(entry.ortsteil)}</p>
      <p class="entry-aufgabe">${escapeHtml(entry.aufgabe)}</p>
      <p class="entry-kontakt">📞 ${escapeHtml(entry.kontakt)}</p>
      <p class="entry-date">${formatDate(entry.date)}</p>
    `;
    container.appendChild(card);
  });
}

/* ─── Security helper ────────────────────────────────────────────────── */

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/* ─── Init ─────────────────────────────────────────────────────────── */

document.addEventListener('DOMContentLoaded', () => {
  // Show start screen (already marked active in HTML)
  const start = document.getElementById('screen-start');
  start.hidden = false;
});
