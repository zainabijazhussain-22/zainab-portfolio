// Interactive demos on the case-study pages. Each block runs only if its page contains it.
"use strict";

/* ---------- Pakistan electricity: move through the years ---------- */
const yearInput = document.getElementById("year");
if (yearInput) {
  const NAMES = ["Coal", "Gas", "Oil", "Hydro", "Nuclear", "Wind", "Solar", "Other"];
  const FOSSIL = 3; // the first three sources are fossil fuels
  const highest = Math.max(...ELECTRICITY.flatMap((row) => row.slice(1)));
  const bars = document.getElementById("bars");
  const play = document.getElementById("play");
  let timer = 0;

  bars.innerHTML = NAMES.map((name, i) => {
    const group = name === "Solar" ? "solar" : i < FOSSIL ? "fossil" : "clean";
    return `<div class="bar ${group}"><span>${name}</span><i></i><b></b></div>`;
  }).join("");
  const rows = [...bars.children];

  const showYear = () => {
    const [year, ...values] = ELECTRICITY[yearInput.value - ELECTRICITY[0][0]];
    const total = values.reduce((sum, value) => sum + value, 0);
    const fossil = values.slice(0, FOSSIL).reduce((sum, value) => sum + value, 0);
    values.forEach((value, i) => {
      rows[i].querySelector("i").style.width = `${value / highest * 100}%`;
      rows[i].querySelector("b").textContent = value.toFixed(1);
    });
    document.getElementById("year-now").textContent = year;
    document.getElementById("year-summary").textContent =
      `${total.toFixed(1)} TWh in total, ${(fossil / total * 100).toFixed(1)}% from coal, gas and oil`;
    yearInput.setAttribute("aria-valuetext", String(year));
  };
  const stop = () => {
    clearInterval(timer);
    timer = 0;
    play.textContent = "Play";
  };

  yearInput.addEventListener("input", () => { stop(); showYear(); });
  play.addEventListener("click", () => {
    if (timer) return stop();
    if (yearInput.value === yearInput.max) yearInput.value = yearInput.min;
    showYear();
    play.textContent = "Pause";
    timer = setInterval(() => {
      yearInput.value = Number(yearInput.value) + 1;
      showYear();
      if (yearInput.value === yearInput.max) stop();
    }, 450);
  });
  showYear();
}

/* ---------- Grade risk: score one student ---------- */
const riskForm = document.getElementById("risk-form");
if (riskForm) {
  const updateRisk = () => {
    const { features, mean, scale, coef, intercept } = RISK_MODEL;
    let sum = intercept;
    features.forEach((name, i) => {
      const input = riskForm.elements[name];
      document.getElementById(`${name}-value`).textContent = input.value;
      sum += coef[i] * (Number(input.value) - mean[i]) / scale[i];
    });
    const score = 1 / (1 + Math.exp(-sum));
    document.getElementById("risk-score").textContent = `${Math.round(score * 100)} / 100`;
    document.getElementById("risk-bar").style.width = `${score * 100}%`;
    document.getElementById("risk-text").textContent = score >= 0.5
      ? "The model flags this student for early support."
      : "The model does not flag this student.";
  };
  riskForm.addEventListener("input", updateRisk);
  riskForm.addEventListener("submit", (event) => event.preventDefault());
  updateRisk();
}

/* ---------- CSV checker: the C++ rules, rewritten in JavaScript ---------- */
function parseCsv(text) {
  const rows = [];
  let row = [], cell = "", quoted = false;
  const endRow = () => {
    row.push(cell.trim());
    cell = "";
    if (row.length > 1 || row[0]) rows.push(row);
    row = [];
  };
  for (let i = 0; i < text.length; i += 1) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') { cell += '"'; i += 1; }
      else if (c === '"') quoted = false;
      else cell += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") { row.push(cell.trim()); cell = ""; }
    else if (c === "\n") endRow();
    else cell += c;
  }
  if (cell || row.length) endRow();
  return rows;
}

function checkCsv(rows) {
  const isMissing = (value) => ["", "NA", "N/A", "null", "-"].includes(value);
  const isNumber = (value) => /^[+-]?(\d+\.?\d*|\.\d+)$/.test(value);
  const issues = [];
  const [header, ...data] = rows;
  const numeric = header.map((_, c) => {
    const filled = data.filter((row) => row.length === header.length && !isMissing(row[c]));
    return filled.length > 0 && filled.filter((row) => isNumber(row[c])).length * 10 >= filled.length * 7;
  });
  const firstSeen = new Map();
  data.forEach((row, i) => {
    const line = i + 2;
    if (row.length !== header.length) {
      issues.push([line, "column count", `expected ${header.length} values, found ${row.length}`]);
      return;
    }
    const key = JSON.stringify(row);
    if (firstSeen.has(key)) issues.push([line, "duplicate", `same as row ${firstSeen.get(key)}`]);
    else firstSeen.set(key, line);
    row.forEach((value, c) => {
      if (isMissing(value)) issues.push([line, "missing", header[c]]);
      else if (numeric[c] && !isNumber(value)) issues.push([line, "not a number", `${header[c]} = "${value}"`]);
    });
  });
  return issues;
}

const csvForm = document.getElementById("csv-form");
if (csvForm) {
  const input = document.getElementById("csv-text");
  const summary = document.getElementById("csv-summary");
  const table = document.getElementById("csv-table");
  const body = table.querySelector("tbody");
  const sample = input.value;

  const runCheck = () => {
    const rows = parseCsv(input.value);
    body.textContent = "";
    if (rows.length < 2) {
      table.hidden = true;
      summary.textContent = "Paste a header row and at least one data row.";
      return;
    }
    const issues = checkCsv(rows);
    const count = issues.length === 1 ? "1 problem" : `${issues.length} problems`;
    summary.textContent = `${rows.length - 1} data rows, ${rows[0].length} columns, ${issues.length ? count + " found" : "no problems found"}`;
    table.hidden = issues.length === 0;
    for (const issue of issues) {
      const tr = body.insertRow();
      for (const value of issue) tr.insertCell().textContent = value; // textContent keeps pasted HTML harmless
    }
  };
  csvForm.addEventListener("submit", (event) => { event.preventDefault(); runCheck(); });
  document.getElementById("csv-reset").addEventListener("click", () => { input.value = sample; runCheck(); });
  runCheck();
}

/* ---------- Tic-tac-toe: play against the search from tictactoe_ai_pro.py ---------- */
const board = document.getElementById("board");
if (board) {
  const LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
  const squares = [...board.children];
  const status = document.getElementById("game-status");
  const report = document.getElementById("game-report");
  let cells = Array(9).fill("");

  const winningLine = () => LINES.find(([a, b, c]) => cells[a] && cells[a] === cells[b] && cells[a] === cells[c]);
  const isOver = () => Boolean(winningLine()) || cells.every(Boolean);

  // Returns the best score for the player to move. With prune = false this is plain Minimax.
  function search(maximizing, alpha, beta, prune, counter) {
    counter.nodes += 1;
    const line = winningLine();
    if (line) return cells[line[0]] === "O" ? 10 : -10;
    if (cells.every(Boolean)) return 0;
    let best = maximizing ? -Infinity : Infinity;
    for (let i = 0; i < 9; i += 1) {
      if (cells[i]) continue;
      cells[i] = maximizing ? "O" : "X";
      const score = search(!maximizing, alpha, beta, prune, counter);
      cells[i] = "";
      if (maximizing) { best = Math.max(best, score); alpha = Math.max(alpha, best); }
      else { best = Math.min(best, score); beta = Math.min(beta, best); }
      if (prune && beta <= alpha) break;
    }
    return best;
  }

  function chooseMove(prune) {
    const counter = { nodes: 0 };
    let best = -Infinity, move = -1;
    for (let i = 0; i < 9; i += 1) {
      if (cells[i]) continue;
      cells[i] = "O";
      const score = search(false, -Infinity, Infinity, prune, counter);
      cells[i] = "";
      if (score > best) { best = score; move = i; }
    }
    return { move, nodes: counter.nodes };
  }

  function render() {
    const line = winningLine() || [];
    const over = isOver();
    squares.forEach((square, i) => {
      square.textContent = cells[i];
      square.className = (cells[i] === "X" ? "x" : "") + (line.includes(i) ? " win" : "");
      square.setAttribute("aria-label", `Square ${i + 1}, ${cells[i] || "empty"}`);
    });
    if (!over) status.textContent = "Your move. You are X.";
    else if (line.length) status.textContent = cells[line[0]] === "O" ? "The AI wins." : "You win.";
    else status.textContent = "It is a draw.";
  }

  board.addEventListener("click", (event) => {
    const index = squares.indexOf(event.target.closest("button"));
    if (index < 0 || cells[index] || isOver()) return;
    cells[index] = "X";
    if (!isOver()) {
      const plain = chooseMove(false), pruned = chooseMove(true);
      cells[pruned.move] = "O";
      report.textContent = `For its last move, Minimax searched ${plain.nodes.toLocaleString("en")} positions and Alpha-Beta searched ${pruned.nodes.toLocaleString("en")}. ` +
        (plain.move === pruned.move ? "Both chose the same square." : "They chose different squares.");
    }
    render();
  });
  document.getElementById("game-reset").addEventListener("click", () => {
    cells = Array(9).fill("");
    report.textContent = "Play a move to see how many positions each algorithm searches.";
    render();
  });
  render();
}

/* ---------- Drowsiness: the frame counter from main.py, without a camera ---------- */
const eyeButton = document.getElementById("eyes");
if (eyeButton) {
  const FPS = 30; // the frame rate main.py asks the webcam for
  const limit = document.getElementById("limit");
  const frames = document.getElementById("frames");
  const state = document.getElementById("eye-state");
  let closed = false, count = 0, blinkUntil = 0;

  const drawFrames = () => {
    frames.innerHTML = "<i></i>".repeat(Number(limit.value));
    document.getElementById("limit-value").textContent = `${limit.value} frames, ${(limit.value / FPS).toFixed(2)} s`;
  };
  const tick = () => {
    const eyesFound = !closed && performance.now() > blinkUntil;
    count = eyesFound ? 0 : count + 1;
    const alarm = count >= Number(limit.value);
    [...frames.children].forEach((frame, i) => frame.classList.toggle("on", i < count));
    frames.classList.toggle("alarm", alarm);
    const text = alarm ? "Drowsy, alarm on" : eyesFound ? "Alert, eyes open" : "Eyes closing";
    if (state.textContent !== text) state.textContent = text;
  };
  eyeButton.addEventListener("click", () => {
    closed = !closed;
    eyeButton.textContent = closed ? "Open eyes" : "Close eyes";
  });
  document.getElementById("blink").addEventListener("click", () => {
    blinkUntil = performance.now() + 300;
    const before = document.getElementById("blink-result");
    before.textContent = 0.3 * FPS >= Number(limit.value)
      ? "A 0.3 second blink is long enough to set off the alarm at this setting."
      : "A 0.3 second blink does not set off the alarm at this setting.";
  });
  limit.addEventListener("input", () => { count = 0; drawFrames(); });
  drawFrames();
  setInterval(tick, 1000 / FPS);
}
