// Evaluates src/model.js on the cases that tests/check_model.py sends on stdin, and prints the results.
const M = require('../src/model.js');
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = cases.map(c => {
  const prm = Object.assign(M.baseParams(), c.params);
  const r = M.evaluate(prm);
  return { r, lev: c.levers ? M.levers(r, c.levers) : null };
});
process.stdout.write(JSON.stringify(out));
