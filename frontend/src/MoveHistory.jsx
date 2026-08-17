// Zeigt die Zughistorie als nummerierte Liste, jeweils Rot- und Schwarz-Zug in
// einer Zeile (wie in Partienotationen üblich). Rot beginnt, also ist der erste
// Halbzug jeder Zugnummer immer Rot.
//
// Ein Zug kommt als kompakte Koordinaten-Notation "r1c1r2c2" (z.B. "6050") und
// wird hier lesbar als "(6,0)→(5,0)" formatiert.
function formatMove(uci) {
  const [r1, c1, r2, c2] = uci.split("").map(Number);
  return `(${r1},${c1})→(${r2},${c2})`;
}

export default function MoveHistory({ history }) {
  // In Paare (Rot, Schwarz) gruppieren.
  const rows = [];
  for (let i = 0; i < history.length; i += 2) {
    rows.push({
      number: i / 2 + 1,
      red: history[i],
      black: history[i + 1],
    });
  }

  return (
    <div className="history">
      <div className="history-title">Zughistorie</div>
      {rows.length === 0 ? (
        <div className="history-empty">Noch keine Züge.</div>
      ) : (
        <ol className="history-list">
          {rows.map((row) => (
            <li key={row.number}>
              <span className="move-no">{row.number}.</span>
              <span className="move red">{formatMove(row.red)}</span>
              <span className="move black">
                {row.black ? formatMove(row.black) : ""}
              </span>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
