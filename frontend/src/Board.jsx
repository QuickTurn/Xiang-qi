import { pieceChar } from "./pieces.js";

// --------------------------------------------------------------------------
// Geometrie
//
// Xiangqi wird auf den *Schnittpunkten* eines 9×10-Gitters gespielt (nicht in
// den Feldern wie beim westlichen Schach). Wir zeichnen das Brett als SVG:
// Linien, Palast-Diagonalen und Fluss, dann die Figuren als Kreis + Zeichen
// auf den Schnittpunkten. Ein transparenter Klick-Layer ganz oben fängt alle
// Klicks und meldet (row, col) zurück.
// --------------------------------------------------------------------------
const COLS = 9;
const ROWS = 10;
const CELL = 60; // Abstand zwischen zwei Schnittpunkten
const MARGIN = 40; // Rand um das Gitter

const x = (col) => MARGIN + col * CELL;
const y = (row) => MARGIN + row * CELL;
const WIDTH = 2 * MARGIN + (COLS - 1) * CELL;
const HEIGHT = 2 * MARGIN + (ROWS - 1) * CELL;

// Diagonalen der beiden Paläste (3×3-Bereiche der Generäle).
const PALACES = [
  // Schwarz oben (Reihen 0–2)
  [[0, 3], [2, 5]],
  [[0, 5], [2, 3]],
  // Rot unten (Reihen 7–9)
  [[7, 3], [9, 5]],
  [[7, 5], [9, 3]],
];

function BoardLines() {
  const lines = [];

  // Waagerechte Linien: über alle 10 Reihen durchgehend.
  for (let r = 0; r < ROWS; r++) {
    lines.push(
      <line key={`h${r}`} x1={x(0)} y1={y(r)} x2={x(COLS - 1)} y2={y(r)} />
    );
  }

  // Senkrechte Linien: Randspalten durchgehend, innere Spalten am Fluss
  // (zwischen Reihe 4 und 5) unterbrochen — so sieht das Brett klassisch aus.
  for (let c = 0; c < COLS; c++) {
    if (c === 0 || c === COLS - 1) {
      lines.push(
        <line key={`v${c}`} x1={x(c)} y1={y(0)} x2={x(c)} y2={y(ROWS - 1)} />
      );
    } else {
      lines.push(
        <line key={`v${c}a`} x1={x(c)} y1={y(0)} x2={x(c)} y2={y(4)} />
      );
      lines.push(
        <line key={`v${c}b`} x1={x(c)} y1={y(5)} x2={x(c)} y2={y(ROWS - 1)} />
      );
    }
  }

  // Palast-Diagonalen.
  PALACES.forEach(([[r1, c1], [r2, c2]], i) => {
    lines.push(
      <line key={`p${i}`} x1={x(c1)} y1={y(r1)} x2={x(c2)} y2={y(r2)} />
    );
  });

  return <g className="board-lines">{lines}</g>;
}

function sameCell(a, b) {
  return a && b && a[0] === b[0] && a[1] === b[1];
}

export default function Board({ board, selected, targets, lastMove, onCellClick }) {
  const targetSet = new Set(targets.map(([r, c]) => `${r},${c}`));
  const selectedCell = selected ? [selected.row, selected.col] : null;

  return (
    <svg
      className="board"
      viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
      xmlns="http://www.w3.org/2000/svg"
    >
      {/* Holzfarbener Hintergrund */}
      <rect x="0" y="0" width={WIDTH} height={HEIGHT} className="board-bg" />

      <BoardLines />

      {/* Fluss-Beschriftung */}
      <text x={x(1.5)} y={y(4.5)} className="river-text">
        楚 河
      </text>
      <text x={x(6)} y={y(4.5)} className="river-text">
        漢 界
      </text>

      {/* Hervorhebung des letzten Zuges (Start + Ziel) */}
      {lastMove && (
        <g className="last-move">
          <circle cx={x(lastMove.from[1])} cy={y(lastMove.from[0])} r={CELL * 0.42} />
          <circle cx={x(lastMove.to[1])} cy={y(lastMove.to[0])} r={CELL * 0.42} />
        </g>
      )}

      {/* Legale Zielfelder: kleine Punkte (leer) bzw. Ringe (Schlagzug) */}
      {board.map((rowArr, r) =>
        rowArr.map((piece, c) => {
          if (!targetSet.has(`${r},${c}`)) return null;
          return piece ? (
            <circle
              key={`t${r}-${c}`}
              cx={x(c)}
              cy={y(r)}
              r={CELL * 0.44}
              className="target-capture"
            />
          ) : (
            <circle
              key={`t${r}-${c}`}
              cx={x(c)}
              cy={y(r)}
              r={CELL * 0.14}
              className="target-dot"
            />
          );
        })
      )}

      {/* Figuren */}
      {board.map((rowArr, r) =>
        rowArr.map((piece, c) => {
          if (!piece) return null;
          const isSelected = sameCell(selectedCell, [r, c]);
          return (
            <g key={`p${r}-${c}`} className={`piece piece-${piece.color}`}>
              <circle
                cx={x(c)}
                cy={y(r)}
                r={CELL * 0.4}
                className={isSelected ? "piece-disc selected" : "piece-disc"}
              />
              <text x={x(c)} y={y(r)} className="piece-char">
                {pieceChar(piece)}
              </text>
            </g>
          );
        })
      )}

      {/* Transparenter Klick-Layer ganz oben: ein Kreis pro Schnittpunkt. */}
      {board.map((rowArr, r) =>
        rowArr.map((_, c) => (
          <circle
            key={`click${r}-${c}`}
            cx={x(c)}
            cy={y(r)}
            r={CELL * 0.45}
            className="click-target"
            onClick={() => onCellClick(r, c)}
          />
        ))
      )}
    </svg>
  );
}
