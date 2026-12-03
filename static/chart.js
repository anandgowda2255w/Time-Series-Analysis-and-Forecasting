// Show the month under the pointer
const figure = document.getElementById('chart');
const svg = figure.querySelector('svg');
const marker = figure.querySelector('.marker');
const label = figure.querySelector('output');
const points = JSON.parse(document.getElementById('points').textContent);
const price = value => figure.dataset.unit + Math.round(value).toLocaleString('en');

svg.addEventListener('pointermove', event => {
  const box = svg.getBoundingClientRect();
  const scale = svg.viewBox.baseVal.width / box.width;
  const x = (event.clientX - box.left) * scale;
  const point = points.reduce((best, p) => (Math.abs(p.x - x) < Math.abs(best.x - x) ? p : best));
  marker.removeAttribute('hidden');
  marker.setAttribute('transform', `translate(${point.x})`);
  marker.querySelector('circle').setAttribute('cy', point.y);
  label.hidden = false;
  label.textContent = `${point.date}: ${price(point.price)}` + (point.low ? ` (${price(point.low)} to ${price(point.high)})` : '');
  label.style.left = `${Math.min(point.x / scale, box.width - label.offsetWidth)}px`;
});
svg.addEventListener('pointerleave', () => {
  marker.setAttribute('hidden', '');
  label.hidden = true;
});
