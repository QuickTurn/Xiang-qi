// Chinesische Schriftzeichen pro Figur und Farbe.
//
// Im Xiangqi tragen einige Figuren je nach Farbe unterschiedliche (aber
// gleichbedeutende) Zeichen — z.B. Wagen 俥 (Rot) vs. 車 (Schwarz). Deshalb
// eine Tabelle nach [type][color], nicht nur nach type.
const CHARACTERS = {
  general: { red: "帥", black: "將" },
  advisor: { red: "仕", black: "士" },
  elephant: { red: "相", black: "象" },
  horse: { red: "傌", black: "馬" },
  chariot: { red: "俥", black: "車" },
  cannon: { red: "炮", black: "砲" },
  soldier: { red: "兵", black: "卒" },
};

export function pieceChar(piece) {
  return CHARACTERS[piece.type][piece.color];
}
