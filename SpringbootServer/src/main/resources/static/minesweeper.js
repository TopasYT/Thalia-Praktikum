// ---------- Einstellungen ----------
const ROWS = 9; // Zeilen
const COLS = 9; // Spalten
const MINES = 10; // Anzahl Minen

// ---------- Elemente der Seite ----------
const boardEl = document.getElementById("board");
const messageEl = document.getElementById("message");
const minesLeftEl = document.getElementById("mines-left");
const restartBtn = document.getElementById("restart");

// ---------- Spielzustand ----------
let cells; // Array von Zeilen, jede Zeile ein Array von Zellen
let gameOver; // true, sobald gewonnen oder verloren
let firstClick; // true, bis der erste Klick passiert ist
let revealedCount; // Anzahl aufgedeckter Zellen
let flagCount; // Anzahl gesetzter Flaggen

// ---------- Neues Spiel ----------
function newGame() {
  boardEl.textContent = ""; // altes Feld leeren
  boardEl.style.gridTemplateColumns = `repeat(${COLS}, 36px)`; // COLS Spalten à 36px
  messageEl.textContent = "";

  cells = [];
  gameOver = false;
  firstClick = true;
  revealedCount = 0;
  flagCount = 0;

  for (let r = 0; r < ROWS; r++) {
    const row = [];
    for (let c = 0; c < COLS; c++) {
      const el = document.createElement("div");
      el.className = "cell";

      // Jede Zelle ist ein Objekt, das alles über sich selbst weiß
      const cell = {
        row: r,
        col: c,
        mine: false,
        revealed: false,
        flagged: false,
        count: 0,
        el: el,
      };

      el.addEventListener("click", () => reveal(cell)); // Linksklick
      el.addEventListener("contextmenu", (event) => {
        // Rechtsklick
        event.preventDefault(); // Browser-Menü unterdrücken
        toggleFlag(cell);
      });

      boardEl.appendChild(el);
      row.push(cell);
    }
    cells.push(row);
  }
  updateMinesLeft();
}

// ---------- Minen verteilen (erst nach dem ersten Klick) ----------
function placeMines(safeCell) {
  let placed = 0;
  while (placed < MINES) {
    const r = Math.floor(Math.random() * ROWS); // Zufallszahl 0 bis ROWS-1
    const c = Math.floor(Math.random() * COLS);
    const cell = cells[r][c];
    if (cell.mine || cell === safeCell) continue; // schon belegt oder erste Zelle: nochmal würfeln
    cell.mine = true;
    placed++;
  }
  // Für jede Zelle zählen, wie viele Nachbarn Minen sind
  for (const row of cells) {
    for (const cell of row) {
      cell.count = neighbors(cell).filter((n) => n.mine).length;
    }
  }
}

// ---------- Die bis zu 8 Nachbarn einer Zelle ----------
function neighbors(cell) {
  const result = [];
  for (let dr = -1; dr <= 1; dr++) {
    for (let dc = -1; dc <= 1; dc++) {
      if (dr === 0 && dc === 0) continue; // die Zelle selbst überspringen
      const r = cell.row + dr;
      const c = cell.col + dc;
      if (r < 0 || r >= ROWS || c < 0 || c >= COLS) continue; // außerhalb des Felds
      result.push(cells[r][c]);
    }
  }
  return result;
}

// ---------- Zelle aufdecken ----------
function reveal(cell) {
  if (gameOver || cell.revealed || cell.flagged) return;

  if (firstClick) {
    placeMines(cell); // Minen erst jetzt, damit der erste Klick nie eine Mine trifft
    firstClick = false;
  }

  if (cell.mine) {
    lose(cell);
    return;
  }

  // Flächen-Aufdecken: Zellen ohne Minen-Nachbarn decken ihre Nachbarn mit auf
  const stack = [cell];
  while (stack.length > 0) {
    const current = stack.pop();
    if (current.revealed || current.flagged) continue;

    current.revealed = true;
    revealedCount++;
    current.el.classList.add("revealed");

    if (current.count > 0) {
      current.el.textContent = current.count;
      current.el.dataset.count = current.count; // setzt das Attribut data-count für das CSS
    } else {
      for (const n of neighbors(current)) {
        if (!n.revealed) stack.push(n);
      }
    }
  }

  if (revealedCount === ROWS * COLS - MINES) {
    win();
  }
}

// ---------- Flagge setzen oder entfernen ----------
function toggleFlag(cell) {
  if (gameOver || cell.revealed) return;
  cell.flagged = !cell.flagged;
  cell.el.textContent = cell.flagged ? "🚩" : "";
  flagCount += cell.flagged ? 1 : -1;
  updateMinesLeft();
}

function updateMinesLeft() {
  minesLeftEl.textContent = MINES - flagCount;
}

// ---------- Spielende ----------
function lose(clickedCell) {
  gameOver = true;
  for (const row of cells) {
    for (const cell of row) {
      if (cell.mine) {
        cell.el.classList.add("mine", "revealed");
        cell.el.textContent = "💣";
      }
    }
  }
  messageEl.textContent = "💥 Verloren!";
}

function win() {
  gameOver = true;
  messageEl.textContent = "🎉 Gewonnen!";
}

// ---------- Start ----------
restartBtn.addEventListener("click", newGame);
newGame();
