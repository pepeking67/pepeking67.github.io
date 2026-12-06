(() => {
  'use strict';
  const body = document.getElementById('review-body');
  if (!body) return;
  let active = null;
  const box = document.createElement('div');
  box.id = 'equation-preview';
  box.className = 'equation-preview';
  box.setAttribute('role', 'dialog');
  box.tabIndex = -1;
  box.hidden = true;
  document.body.append(box);

  function close(restoreFocus = false) {
    const previous = active;
    if (previous) previous.setAttribute('aria-expanded', 'false');
    active = null;
    box.hidden = true;
    box.replaceChildren();
    if (restoreFocus && previous) previous.focus({preventScroll: true});
  }

  body.addEventListener('click', event => {
    const button = event.target.closest('.equation-ref');
    if (!button || !body.contains(button)) return;
    event.preventDefault();
    event.stopPropagation();
    if (active === button) { close(true); return; }
    const target = document.getElementById(button.dataset.equationRef);
    const equation = target && target.querySelector('.katex-display');
    if (!equation) return;
    close();
    active = button;
    const copy = equation.cloneNode(true);
    copy.querySelectorAll('[id]').forEach(node => node.removeAttribute('id'));
    box.replaceChildren(copy);
    box.setAttribute('aria-label', button.getAttribute('aria-label'));
    button.setAttribute('aria-expanded', 'true');
    box.hidden = false;
    box.style.left = '12px';
    box.style.top = '12px';
    const rect = button.getBoundingClientRect();
    const width = box.offsetWidth;
    const height = box.offsetHeight;
    const left = Math.max(12, Math.min(rect.left, window.innerWidth - width - 12));
    let top = rect.bottom + 8;
    if (top + height > window.innerHeight - 12) top = rect.top - height - 8;
    top = Math.max(12, Math.min(top, window.innerHeight - height - 12));
    box.style.left = `${left}px`;
    box.style.top = `${top}px`;
    box.focus({preventScroll: true});
  });

  document.addEventListener('pointerdown', event => {
    if (active && !box.contains(event.target) && !active.contains(event.target)) close();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && active) { event.preventDefault(); close(true); }
  });
  document.addEventListener('focusin', event => {
    if (active && !box.contains(event.target) && !active.contains(event.target)) close();
  });
  window.addEventListener('resize', () => close());
  window.addEventListener('scroll', event => {
    if (active && !(event.target instanceof Node && box.contains(event.target))) close();
  }, true);
})();
