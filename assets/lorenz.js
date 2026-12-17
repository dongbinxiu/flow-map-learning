(() => {
  const group = document.querySelector('.switch');
  const figure = document.getElementById('orbit');
  const label = document.getElementById('plotlabel');
  if (!group || !figure) return;
  group.hidden = false;
  group.querySelectorAll('button').forEach(button => button.addEventListener('click', () => {
    const signal = button.dataset.plot === 'signal';
    group.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    figure.src = signal ? 'assets/trajectory.svg#signal' : 'assets/trajectory.svg';
    figure.alt = signal ? 'First Lorenz coordinate over time. The same nine observations are shown in orange.' :
      'Lorenz 63 trajectory projected onto x and z. Nine equally spaced observations are marked in orange.';
    label.innerHTML = signal ? 'Lorenz 63 · <i>x</i>(<i>t</i>)' : 'Lorenz 63 · <i>x</i> and <i>z</i>';
  }));
})();
