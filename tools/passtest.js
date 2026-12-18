// Checks every level's layout is fair: node tools/passtest.js [maxLevel]
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../App/index.html'), 'utf8');
const gen = src.slice(src.indexOf('// GEN-START'), src.indexOf('// GEN-END'));
const { genLevel, SEGS } = new Function(gen + '; return { genLevel, SEGS };')();
const max = +process.argv[2] || 300; let bad = 0;
for (let L = 1; L <= max; L++) {
  const fl = genLevel(L), err = [];
  if (!fl[fl.length - 1].every(v => v === 3)) err.push('no goal');
  if (fl[0][0] !== 1 || fl[0].includes(2)) err.push('floor0');
  for (let f = 0; f < fl.length - 1; f++) {
    if (!fl[f].includes(0)) err.push('no gap f' + f);
    if (f > 0) for (let i = 0; i < SEGS; i++) if (fl[f - 1][i] === 0 && fl[f][i] === 2) err.push('red under gap f' + f);
  }
  if (err.length) { bad++; console.log('level', L, err.join(',')); }
}
const s = l => { const f = genLevel(l); const r = f.flat().filter(v => v === 2).length; return `L${l}: ${f.length - 1} floors, ${(100 * r / ((f.length - 1) * SEGS)).toFixed(0)}% red`; };
console.log([1, 3, 5, 10, 20, 40].map(s).join(' | '));
console.log('TOTAL BAD', bad);
