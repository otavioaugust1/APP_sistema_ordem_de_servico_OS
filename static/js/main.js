// OS/Dev — Main JS

// Auto-dismiss flash messages
document.querySelectorAll('.flash').forEach(el => {
  setTimeout(() => el.style.opacity = '0', 4000);
  setTimeout(() => el.remove(), 4300);
  el.style.transition = 'opacity .3s';
});

// Animate KPI values on load
document.querySelectorAll('.kpi-value').forEach(el => {
  const target = parseInt(el.textContent);
  if (isNaN(target) || target === 0) return;
  let current = 0;
  const step = Math.max(1, Math.ceil(target / 20));
  const interval = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current;
    if (current >= target) clearInterval(interval);
  }, 30);
});

// Animate status bars
setTimeout(() => {
  document.querySelectorAll('.status-bar-fill, .kpi-bar-fill, .team-bar').forEach(el => {
    const w = el.style.width;
    el.style.width = '0';
    setTimeout(() => { el.style.width = w; }, 50);
  });
}, 100);

// Confirm dangerous actions
document.querySelectorAll('[data-confirm]').forEach(el => {
  el.addEventListener('click', e => {
    if (!confirm(el.dataset.confirm)) e.preventDefault();
  });
});
