'use strict';
function encounterURL(value) {
  if (typeof value !== 'string') return null;
  const u = new URL(value, location.origin);
  const local = ['127.0.0.1', 'localhost'].includes(location.hostname);
  if (local && u.origin === location.origin && u.pathname === '/mella/encounter') return u;
  // A reviewed public gateway is configured explicitly; arbitrary redirect hosts are refused.
  if (u.origin === 'https://meet.fieldlight.com' && u.pathname === '/' && !u.username && !u.password && !u.search && !u.hash) return u;
  return null;
}
(async () => {
  try {
    const response = await fetch('/mella/encounter.json', {cache:'no-store'});
    if (!response.ok) return;
    const info = await response.json();
    if (info.version !== 1) return;
    const target = info.available === true ? encounterURL(info.url) : null;
    if (info.available === true && !target) return;
    if (typeof info.label === 'string') document.getElementById('availability').textContent = info.label;
    if (typeof info.message === 'string') document.getElementById('availability-note').textContent = info.message;
    if (target) for (const link of document.querySelectorAll('[data-encounter]')) {
      const u = new URL(target); u.searchParams.set('intent',link.dataset.encounter); link.href = u.href;
    }
    if (target) document.getElementById("encounters").hidden = false;
  } catch (_) { /* The page's truthful offline state remains available without a gateway. */ }
})();
