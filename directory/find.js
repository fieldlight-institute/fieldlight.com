'use strict';
const lookup = document.querySelector('#lookup');
if (lookup) {
  const cards = Array.from(document.querySelectorAll('[data-profile]'));
  const input = lookup.querySelector('input');
  lookup.hidden = false;
  input.addEventListener('input', () => {
    const words = input.value.toLowerCase().trim().split(/\s+/);
    for (const card of cards) {
      const text = (card.textContent + ' ' + card.dataset.profile).toLowerCase();
      card.hidden = !words.every(word => text.includes(word));
    }
    document.querySelector('#empty').hidden = cards.some(card => !card.hidden);
  });
}
