const ELEMENTS = {
  fuego: { icon: '🔥', strong: 'hielo' },
  agua: { icon: '💧', strong: 'fuego' },
  hielo: { icon: '❄️', strong: 'agua' },
};

const CARD_POOL = [
  { name: 'Chispa', element: 'fuego', power: 3, type: 'normal' },
  { name: 'Llama Viva', element: 'fuego', power: 5, type: 'normal' },
  { name: 'Volcán', element: 'fuego', power: 7, type: 'normal' },
  { name: 'Marea', element: 'agua', power: 3, type: 'normal' },
  { name: 'Tifón', element: 'agua', power: 5, type: 'normal' },
  { name: 'Tsunami', element: 'agua', power: 7, type: 'normal' },
  { name: 'Escarcha', element: 'hielo', power: 3, type: 'normal' },
  { name: 'Ventisca', element: 'hielo', power: 5, type: 'normal' },
  { name: 'Glaciar', element: 'hielo', power: 7, type: 'normal' },
  { name: 'Furia Ígnea', element: 'fuego', power: 4, type: 'berserker' },
  { name: 'Ritual Marino', element: 'agua', power: 4, type: 'vampirica' },
  { name: 'Muralla Gélida', element: 'hielo', power: 4, type: 'escudo' },
  { name: 'Anomalía', element: 'fuego', power: 6, type: 'caos' },
  { name: 'Torbellino', element: 'agua', power: 6, type: 'caos' },
  { name: 'Núcleo Frío', element: 'hielo', power: 6, type: 'caos' },
];

const state = {
  mode: 'cpu',
  round: 1,
  turn: 1,
  selectedCardIndex: null,
  p1: { name: 'Jugador 1', hp: 20, hand: [], played: null },
  p2: { name: 'CPU', hp: 20, hand: [], played: null },
};

const refs = {
  modeSelect: document.getElementById('modeSelect'),
  newGameBtn: document.getElementById('newGameBtn'),
  p1Hp: document.getElementById('p1Hp'),
  p2Hp: document.getElementById('p2Hp'),
  p2Name: document.getElementById('p2Name'),
  roundLabel: document.getElementById('roundLabel'),
  turnLabel: document.getElementById('turnLabel'),
  handTitle: document.getElementById('handTitle'),
  hand: document.getElementById('hand'),
  p1Played: document.getElementById('p1Played'),
  p2Played: document.getElementById('p2Played'),
  p2PlayedTitle: document.getElementById('p2PlayedTitle'),
  confirmBtn: document.getElementById('confirmBtn'),
  nextRoundBtn: document.getElementById('nextRoundBtn'),
  log: document.getElementById('log'),
};

function randomCard() {
  return structuredClone(CARD_POOL[Math.floor(Math.random() * CARD_POOL.length)]);
}

function makeHand() {
  return Array.from({ length: 5 }, randomCard);
}

function elementalBonus(a, b) {
  if (a === b) return [0, 0, 'Sin ventaja elemental'];
  if (ELEMENTS[a].strong === b) return [2, 0, `${a} tiene ventaja sobre ${b}`];
  if (ELEMENTS[b].strong === a) return [0, 2, `${b} tiene ventaja sobre ${a}`];
  return [0, 0, 'Sin ventaja elemental'];
}

function applyTypeEffects(c1, c2, p1, p2) {
  const notes = [];

  if (c1.type === 'berserker' && ELEMENTS[c1.element].strong !== c2.element) {
    p1 += 2;
    notes.push(`${c1.name}: furia +2`);
  }
  if (c2.type === 'berserker' && ELEMENTS[c2.element].strong !== c1.element) {
    p2 += 2;
    notes.push(`${c2.name}: furia +2`);
  }

  if (c1.type === 'escudo') {
    p2 -= 1;
    notes.push(`${c1.name}: escudo -1 rival`);
  }
  if (c2.type === 'escudo') {
    p1 -= 1;
    notes.push(`${c2.name}: escudo -1 rival`);
  }

  if (c1.type === 'caos') {
    const delta = Math.floor(Math.random() * 5) - 2;
    p1 += delta;
    notes.push(`${c1.name}: caos ${delta >= 0 ? '+' : ''}${delta}`);
  }
  if (c2.type === 'caos') {
    const delta = Math.floor(Math.random() * 5) - 2;
    p2 += delta;
    notes.push(`${c2.name}: caos ${delta >= 0 ? '+' : ''}${delta}`);
  }

  return [Math.max(0, p1), Math.max(0, p2), notes];
}

function cpuChoose(hand) {
  let best = 0;
  let bestScore = -Infinity;
  hand.forEach((card, i) => {
    let score = card.power;
    if (card.type === 'vampirica') score += 0.8;
    if (card.type === 'escudo') score += 0.5;
    if (card.type === 'berserker') score += 0.6;
    if (card.type === 'caos') score += 0.2;
    score += Math.random() * 0.4;
    if (score > bestScore) {
      bestScore = score;
      best = i;
    }
  });
  return best;
}

function cardHtml(card) {
  return `
    <h4>${ELEMENTS[card.element].icon} ${card.name}</h4>
    <div class="badges">
      <span class="badge ${card.element}">${card.element}</span>
      <span class="badge">poder ${card.power}</span>
      <span class="badge">${card.type}</span>
    </div>
  `;
}

function updateUi() {
  refs.p1Hp.textContent = state.p1.hp;
  refs.p2Hp.textContent = state.p2.hp;
  refs.p2Name.textContent = state.p2.name;
  refs.roundLabel.textContent = `Ronda ${state.round}`;
  refs.p2PlayedTitle.textContent = `${state.p2.name} jugó`;

  if (state.mode === 'local' && state.turn === 2) {
    refs.turnLabel.textContent = 'Turno de Jugador 2';
    refs.handTitle.textContent = 'Mano de Jugador 2';
    renderHand(state.p2.hand);
  } else {
    refs.turnLabel.textContent = 'Turno de Jugador 1';
    refs.handTitle.textContent = 'Mano de Jugador 1';
    renderHand(state.p1.hand);
  }

  refs.p1Played.innerHTML = state.p1.played ? cardHtml(state.p1.played) : 'Sin carta';
  refs.p1Played.classList.toggle('empty', !state.p1.played);
  refs.p2Played.innerHTML = state.p2.played ? cardHtml(state.p2.played) : 'Sin carta';
  refs.p2Played.classList.toggle('empty', !state.p2.played);
}

function renderHand(hand) {
  refs.hand.innerHTML = '';
  state.selectedCardIndex = null;
  refs.confirmBtn.disabled = false;

  hand.forEach((card, idx) => {
    const btn = document.createElement('button');
    btn.className = 'card';
    btn.innerHTML = cardHtml(card);
    btn.onclick = () => {
      state.selectedCardIndex = idx;
      [...refs.hand.children].forEach((c) => c.classList.remove('selected'));
      btn.classList.add('selected');
    };
    refs.hand.appendChild(btn);
  });
}

function pushLog(msg) {
  const div = document.createElement('div');
  div.className = 'log-entry';
  div.textContent = `R${state.round}: ${msg}`;
  refs.log.prepend(div);
}

function resolveRound(c1, c2) {
  let p1 = c1.power;
  let p2 = c2.power;
  const [b1, b2, bonusMsg] = elementalBonus(c1.element, c2.element);
  p1 += b1;
  p2 += b2;
  [p1, p2, notes] = applyTypeEffects(c1, c2, p1, p2);

  let winner = 0;
  if (p1 > p2) {
    winner = 1;
    state.p2.hp -= Math.max(1, p1 - p2);
  } else if (p2 > p1) {
    winner = 2;
    state.p1.hp -= Math.max(1, p2 - p1);
  } else {
    state.p1.hp -= 1;
    state.p2.hp -= 1;
  }

  if (winner === 1 && c1.type === 'vampirica' && state.p1.hp > 0) state.p1.hp += 1;
  if (winner === 2 && c2.type === 'vampirica' && state.p2.hp > 0) state.p2.hp += 1;

  const summary = `${c1.name} (${p1}) vs ${c2.name} (${p2}) | ${bonusMsg}. ${notes.join(' | ') || 'Sin efectos extra.'}`;
  pushLog(summary);
}

function checkWinner() {
  if (state.p1.hp <= 0 || state.p2.hp <= 0) {
    const msg = state.p1.hp === state.p2.hp
      ? 'Empate total.'
      : state.p1.hp > state.p2.hp
        ? '¡Ganó Jugador 1!'
        : `¡Ganó ${state.p2.name}!`;
    pushLog(msg);
    refs.confirmBtn.disabled = true;
    refs.nextRoundBtn.disabled = true;
    refs.turnLabel.textContent = msg;
    return true;
  }
  return false;
}

function onConfirm() {
  if (state.selectedCardIndex == null) return;

  if (state.turn === 1) {
    state.p1.played = state.p1.hand.splice(state.selectedCardIndex, 1)[0];
    if (state.mode === 'local') {
      state.turn = 2;
      updateUi();
      return;
    }

    const cpuIdx = cpuChoose(state.p2.hand);
    state.p2.played = state.p2.hand.splice(cpuIdx, 1)[0];
    resolveRound(state.p1.played, state.p2.played);
    state.p1.hand.push(randomCard());
    state.p2.hand.push(randomCard());
    refs.confirmBtn.disabled = true;
    refs.nextRoundBtn.disabled = false;
  } else {
    state.p2.played = state.p2.hand.splice(state.selectedCardIndex, 1)[0];
    resolveRound(state.p1.played, state.p2.played);
    state.p1.hand.push(randomCard());
    state.p2.hand.push(randomCard());
    refs.confirmBtn.disabled = true;
    refs.nextRoundBtn.disabled = false;
  }

  checkWinner();
  updateUi();
}

function onNextRound() {
  if (checkWinner()) return;
  state.round += 1;
  state.turn = 1;
  state.p1.played = null;
  state.p2.played = null;
  refs.nextRoundBtn.disabled = true;
  updateUi();
}

function initGame() {
  state.mode = refs.modeSelect.value;
  state.round = 1;
  state.turn = 1;
  state.p1 = { name: 'Jugador 1', hp: 20, hand: makeHand(), played: null };
  state.p2 = {
    name: state.mode === 'cpu' ? 'CPU' : 'Jugador 2',
    hp: 20,
    hand: makeHand(),
    played: null,
  };

  refs.log.innerHTML = '';
  refs.confirmBtn.disabled = false;
  refs.nextRoundBtn.disabled = true;
  pushLog('Partida iniciada.');
  updateUi();
}

refs.confirmBtn.addEventListener('click', onConfirm);
refs.nextRoundBtn.addEventListener('click', onNextRound);
refs.newGameBtn.addEventListener('click', initGame);
refs.modeSelect.addEventListener('change', initGame);

initGame();
