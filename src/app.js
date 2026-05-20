import { BlackjackGame, ROUND_STATUS, calculateHandValue, formatCard } from "./game.js";

const game = new BlackjackGame();

const elements = {
  bankroll: document.querySelector("[data-bankroll]"),
  betInput: document.querySelector("[data-bet-input]"),
  cardsRemaining: document.querySelector("[data-cards-remaining]"),
  playerCards: document.querySelector("[data-player-cards]"),
  dealerCards: document.querySelector("[data-dealer-cards]"),
  playerValue: document.querySelector("[data-player-value]"),
  dealerValue: document.querySelector("[data-dealer-value]"),
  message: document.querySelector("[data-message]"),
  startButton: document.querySelector("[data-start]"),
  hitButton: document.querySelector("[data-hit]"),
  standButton: document.querySelector("[data-stand]"),
  resetButton: document.querySelector("[data-reset]"),
  resultBadge: document.querySelector("[data-result-badge]")
};

function render() {
  const state = game.getState();
  const dealerCards = state.status === ROUND_STATUS.PLAYER_TURN
    ? [state.dealerHand[0], null]
    : state.dealerHand;

  elements.bankroll.textContent = state.bankroll;
  elements.cardsRemaining.textContent = state.cardsRemaining;
  elements.betInput.value = state.currentBet;
  elements.betInput.max = Math.max(state.bankroll, state.minimumBet);
  elements.betInput.disabled = state.status === ROUND_STATUS.PLAYER_TURN;
  elements.playerCards.innerHTML = state.playerHand.map(renderCard).join("");
  elements.dealerCards.innerHTML = dealerCards.map(renderCard).join("");
  elements.playerValue.textContent = state.playerHand.length > 0 ? calculateHandValue(state.playerHand) : "-";
  elements.dealerValue.textContent = state.status === ROUND_STATUS.PLAYER_TURN
    ? "?"
    : (state.dealerHand.length > 0 ? calculateHandValue(state.dealerHand) : "-");
  elements.message.textContent = state.message;
  elements.startButton.disabled = state.status === ROUND_STATUS.PLAYER_TURN || state.bankroll < state.minimumBet;
  elements.hitButton.disabled = state.status !== ROUND_STATUS.PLAYER_TURN;
  elements.standButton.disabled = state.status !== ROUND_STATUS.PLAYER_TURN;
  elements.resetButton.hidden = state.bankroll >= state.minimumBet || state.status === ROUND_STATUS.PLAYER_TURN;
  renderResultBadge(state.lastResult);
}

function renderCard(card) {
  if (!card) {
    return '<li class="card card--hidden" aria-label="Zakryta karta">?</li>';
  }

  const isRed = card.suit === "hearts" || card.suit === "diamonds";
  return `<li class="card ${isRed ? "card--red" : ""}" aria-label="${formatCard(card)}">${formatCard(card)}</li>`;
}

function renderResultBadge(result) {
  const labels = {
    blackjack: "BLACKJACK",
    win: "WYGRANA",
    push: "REMIS",
    lose: "PRZEGRANA"
  };

  elements.resultBadge.textContent = result ? labels[result] : "NOWE ROZDANIE";
  elements.resultBadge.dataset.result = result ?? "waiting";
}

function readBet() {
  return Number(elements.betInput.value);
}

function showError(error) {
  elements.message.textContent = error.message;
}

elements.startButton.addEventListener("click", () => {
  try {
    game.startRound(readBet());
    render();
  } catch (error) {
    showError(error);
  }
});

elements.hitButton.addEventListener("click", () => {
  try {
    game.hit();
    render();
  } catch (error) {
    showError(error);
  }
});

elements.standButton.addEventListener("click", () => {
  try {
    game.stand();
    render();
  } catch (error) {
    showError(error);
  }
});

elements.resetButton.addEventListener("click", () => {
  game.resetBankroll();
  render();
});

elements.betInput.addEventListener("input", () => {
  game.currentBet = readBet();
});

render();
