// Diagram pins <-> tip cards
function linkPins(attr, listId) {
    const pins = document.querySelectorAll('.pin[' + attr + ']');
    const items = document.querySelectorAll('#' + listId + ' li');
    const set = (n) => {
        pins.forEach(p => p.classList.toggle('on', p.getAttribute(attr) === n));
        items.forEach(li => li.classList.toggle('on', li.dataset.n === n));
    };
    pins.forEach(p => {
        const n = p.getAttribute(attr);
        p.addEventListener('mouseenter', () => set(n));
        p.addEventListener('focus', () => set(n));
        p.addEventListener('click', () => {
            set(n);
            const li = document.querySelector('#' + listId + ' li[data-n="' + n + '"]');
            if (li && window.matchMedia('(max-width: 768px)').matches) {
                li.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        });
        p.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); p.dispatchEvent(new Event('click')); } });
    });
    items.forEach(li => li.addEventListener('mouseenter', () => set(li.dataset.n)));
}
linkPins('data-tip', 'tips');
linkPins('data-issue', 'issues');
