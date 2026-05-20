const SUITS = ["spades", "hearts", "diamonds", "clubs"];
const RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];

const RANK_VALUES = {
  A: 11,
  "2": 2,
  "3": 3,
  "4": 4,
  "5": 5,
  "6": 6,
  "7": 7,
  "8": 8,
  "9": 9,
  "10": 10,
  J: 10,
  Q: 10,
  K: 10
};

export const ROUND_STATUS = {
  BETTING: "betting",
  PLAYER_TURN: "playerTurn",
  DEALER_TURN: "dealerTurn",
  ROUND_OVER: "roundOver"
};

export function createDeck() {
  return SUITS.flatMap((suit) => RANKS.map((rank) => ({ suit, rank })));
}

export function shuffleDeck(deck, random = Math.random) {
  const shuffled = [...deck];

  for (let index = shuffled.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(random() * (index + 1));
    [shuffled[index], shuffled[swapIndex]] = [shuffled[swapIndex], shuffled[index]];
  }

  return shuffled;
}

export function calculateHandValue(hand) {
  let total = hand.reduce((sum, card) => sum + RANK_VALUES[card.rank], 0);
  let aces = hand.filter((card) => card.rank === "A").length;

  while (total > 21 && aces > 0) {
    total -= 10;
    aces -= 1;
  }

  return total;
}

export function isBlackjack(hand) {
  return hand.length === 2 && calculateHandValue(hand) === 21;
}

export function isBust(hand) {
  return calculateHandValue(hand) > 21;
}

export function formatCard(card) {
  const suitLabels = {
    spades: "♠",
    hearts: "♥",
    diamonds: "♦",
    clubs: "♣"
  };

  return `${card.rank}${suitLabels[card.suit]}`;
}

export class BlackjackGame {
  constructor(options = {}) {
    this.random = options.random ?? Math.random;
    this.startingBankroll = options.bankroll ?? 500;
    this.minimumBet = options.minimumBet ?? 10;
    this.deck = shuffleDeck(createDeck(), this.random);
    this.bankroll = this.startingBankroll;
    this.currentBet = this.minimumBet;
    this.playerHand = [];
    this.dealerHand = [];
    this.status = ROUND_STATUS.BETTING;
    this.message = "Ustaw stawkę i rozpocznij rozdanie.";
    this.lastResult = null;
  }

  getState() {
    return {
      bankroll: this.bankroll,
      currentBet: this.currentBet,
      playerHand: [...this.playerHand],
      dealerHand: [...this.dealerHand],
      status: this.status,
      message: this.message,
      lastResult: this.lastResult,
      playerValue: calculateHandValue(this.playerHand),
      dealerValue: calculateHandValue(this.dealerHand),
      cardsRemaining: this.deck.length,
      minimumBet: this.minimumBet
    };
  }

  startRound(bet = this.currentBet) {
    const parsedBet = Number(bet);

    if (!Number.isInteger(parsedBet) || parsedBet < this.minimumBet) {
      throw new Error(`Minimalna stawka to ${this.minimumBet}.`);
    }

    if (parsedBet > this.bankroll) {
      throw new Error("Nie masz tylu żetonów.");
    }

    if (this.deck.length < 16) {
      this.deck = shuffleDeck(createDeck(), this.random);
    }

    this.currentBet = parsedBet;
    this.bankroll -= parsedBet;
    this.playerHand = [this.drawCard(), this.drawCard()];
    this.dealerHand = [this.drawCard(), this.drawCard()];
    this.status = ROUND_STATUS.PLAYER_TURN;
    this.lastResult = null;
    this.message = "Twoja kolej: dobierz kartę albo spasuj.";

    this.resolveNaturalBlackjacks();
    return this.getState();
  }

  hit() {
    this.ensurePlayerTurn();
    this.playerHand.push(this.drawCard());

    if (isBust(this.playerHand)) {
      this.finishRound("lose", "Przekroczyłeś 21. Krupier wygrywa.");
    } else {
      this.message = "Dobierasz kartę. Możesz dobrać kolejną albo spasować.";
    }

    return this.getState();
  }

  stand() {
    this.ensurePlayerTurn();
    this.status = ROUND_STATUS.DEALER_TURN;

    while (calculateHandValue(this.dealerHand) < 17) {
      this.dealerHand.push(this.drawCard());
    }

    const playerValue = calculateHandValue(this.playerHand);
    const dealerValue = calculateHandValue(this.dealerHand);

    if (isBust(this.dealerHand)) {
      this.finishRound("win", "Krupier przekroczył 21. Wygrywasz rozdanie.");
    } else if (playerValue > dealerValue) {
      this.finishRound("win", "Masz wyższy wynik. Wygrywasz rozdanie.");
    } else if (playerValue < dealerValue) {
      this.finishRound("lose", "Krupier ma wyższy wynik. Przegrywasz rozdanie.");
    } else {
      this.finishRound("push", "Remis. Stawka wraca do Ciebie.");
    }

    return this.getState();
  }

  resetBankroll() {
    this.bankroll = this.startingBankroll;
    this.currentBet = this.minimumBet;
    this.playerHand = [];
    this.dealerHand = [];
    this.status = ROUND_STATUS.BETTING;
    this.message = "Bank odnowiony. Rozpocznij nowe rozdanie.";
    this.lastResult = null;
    return this.getState();
  }

  drawCard() {
    if (this.deck.length === 0) {
      this.deck = shuffleDeck(createDeck(), this.random);
    }

    return this.deck.pop();
  }

  resolveNaturalBlackjacks() {
    const playerHasBlackjack = isBlackjack(this.playerHand);
    const dealerHasBlackjack = isBlackjack(this.dealerHand);

    if (playerHasBlackjack && dealerHasBlackjack) {
      this.finishRound("push", "Obie strony mają blackjacka. Remis.");
    } else if (playerHasBlackjack) {
      this.finishRound("blackjack", "Blackjack! Wygrywasz wypłatę 3:2.");
    } else if (dealerHasBlackjack) {
      this.finishRound("lose", "Krupier ma blackjacka. Przegrywasz rozdanie.");
    }
  }

  finishRound(result, message) {
    const payouts = {
      blackjack: Math.floor(this.currentBet * 2.5),
      win: this.currentBet * 2,
      push: this.currentBet,
      lose: 0
    };

    this.bankroll += payouts[result];
    this.status = ROUND_STATUS.ROUND_OVER;
    this.lastResult = result;
    this.message = message;
  }

  ensurePlayerTurn() {
    if (this.status !== ROUND_STATUS.PLAYER_TURN) {
      throw new Error("To nie jest aktywna tura gracza.");
    }
  }
}
