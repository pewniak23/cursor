import test from "node:test";
import assert from "node:assert/strict";

import {
  BlackjackGame,
  ROUND_STATUS,
  calculateHandValue,
  createDeck,
  isBlackjack,
  isBust
} from "../src/game.js";

const card = (rank, suit = "spades") => ({ rank, suit });

function riggedGame(cardsToDraw) {
  const game = new BlackjackGame({ random: () => 0.5 });
  const fillerCards = Array.from({ length: 20 }, () => card("2", "clubs"));
  game.deck = [...fillerCards, ...[...cardsToDraw].reverse()];
  return game;
}

test("creates a standard 52-card deck", () => {
  const deck = createDeck();
  const uniqueCards = new Set(deck.map((entry) => `${entry.rank}-${entry.suit}`));

  assert.equal(deck.length, 52);
  assert.equal(uniqueCards.size, 52);
});

test("scores aces as 11 or 1 to avoid busting", () => {
  assert.equal(calculateHandValue([card("A"), card("9")]), 20);
  assert.equal(calculateHandValue([card("A"), card("9"), card("7")]), 17);
  assert.equal(calculateHandValue([card("A"), card("A"), card("9")]), 21);
});

test("detects blackjack and bust states", () => {
  assert.equal(isBlackjack([card("A"), card("K")]), true);
  assert.equal(isBlackjack([card("A"), card("9"), card("A")]), false);
  assert.equal(isBust([card("K"), card("Q"), card("2")]), true);
});

test("settles a natural blackjack with a 3:2 payout", () => {
  const game = riggedGame([
    card("A"),
    card("K"),
    card("9", "hearts"),
    card("7", "clubs")
  ]);

  const state = game.startRound(20);

  assert.equal(state.status, ROUND_STATUS.ROUND_OVER);
  assert.equal(state.lastResult, "blackjack");
  assert.equal(state.bankroll, 530);
});

test("dealer draws to at least 17 and loses after busting", () => {
  const game = riggedGame([
    card("10"),
    card("7"),
    card("6", "hearts"),
    card("9", "clubs"),
    card("K", "diamonds")
  ]);

  game.startRound(10);
  const state = game.stand();

  assert.equal(state.dealerValue, 25);
  assert.equal(state.lastResult, "win");
  assert.equal(state.bankroll, 510);
});

test("hit adds one card and keeps the player turn when the hand is safe", () => {
  const game = riggedGame([
    card("2"),
    card("2", "hearts"),
    card("10", "hearts"),
    card("9", "clubs"),
    card("5", "diamonds")
  ]);

  game.startRound(10);
  const state = game.hit();

  assert.equal(state.playerHand.length, 3);
  assert.equal(state.playerValue, 9);
  assert.equal(state.status, ROUND_STATUS.PLAYER_TURN);
  assert.equal(state.bankroll, 490);
});

test("player bust immediately ends the round", () => {
  const game = riggedGame([
    card("10"),
    card("8"),
    card("9", "hearts"),
    card("7", "clubs"),
    card("5", "diamonds")
  ]);

  game.startRound(10);
  const state = game.hit();

  assert.equal(state.playerValue, 23);
  assert.equal(state.status, ROUND_STATUS.ROUND_OVER);
  assert.equal(state.lastResult, "lose");
  assert.equal(state.bankroll, 490);
});
