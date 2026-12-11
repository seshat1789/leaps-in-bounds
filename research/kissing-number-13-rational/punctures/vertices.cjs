'use strict';
const assert = require('node:assert/strict');

function combinations(size, take) {
  const result = [];
  function extend(start, selected) {
    if (selected.length === take) {
      result.push(selected);
      return;
    }
    const last = size - (take - selected.length);
    for (let next = start; next <= last; next++) extend(next + 1, [...selected, next]);
  }
  extend(0, []);
  return result;
}

// Each inequality is in the twelve ordered magnitudes and the height.
// Converting magnitudes to nonnegative successive differences takes prefix sums.
function row(coefficients, height, bound) {
  assert.equal(coefficients.length, 12);
  let total = 0;
  return [...coefficients.map(value => BigInt(total += value)), BigInt(height), BigInt(bound)];
}

function gcd(a, b) {
  while (b !== 0n) [a, b] = [b, a % b];
  return a < 0n ? -a : a;
}

// Solve active equations restricted to the positive support. Fraction-free
// elimination leaves an integral common denominator for back substitution.
function basis(inequalities, active, support) {
  const n = support.length;
  const matrix = active.map(i => [...support.map(j => inequalities[i][j]), inequalities[i][13]]);
  let previous = 1n;
  for (let i = 0; i < n; i++) {
    let pivotRow = i;
    while (pivotRow < n && matrix[pivotRow][i] === 0n) pivotRow++;
    if (pivotRow === n) return;
    [matrix[i], matrix[pivotRow]] = [matrix[pivotRow], matrix[i]];
    const pivot = matrix[i][i];
    for (let j = i + 1; j < n; j++) {
      for (let k = i + 1; k <= n; k++) {
        const numerator = matrix[j][k] * pivot - matrix[j][i] * matrix[i][k];
        assert.equal(numerator % previous, 0n);
        matrix[j][k] = numerator / previous;
      }
    }
    previous = pivot;
  }
  const denominator = previous < 0n ? -previous : previous;
  const values = Array(n);
  for (let j = n - 1; j >= 0; j--) {
    let numerator = denominator * matrix[j][n];
    for (let k = j + 1; k < n; k++) numerator -= matrix[j][k] * values[k];
    assert.equal(numerator % matrix[j][j], 0n);
    values[j] = numerator / matrix[j][j];
    if (values[j] <= 0n) return;
  }
  for (const inequality of inequalities) {
    const left = values.reduce((sum, v, j) => sum + v * inequality[support[j]], 0n);
    if (left > inequality[13] * denominator) return;
  }
  const point = Array(13).fill(0n);
  support.forEach((column, j) => { point[column] = values[j]; });
  for (let j = 10; j >= 0; j--) point[j] += point[j + 1];
  return {point, denominator};
}

// Each bounded polytope here contains the origin. A vertex with k positive
// gaps needs k independent active rows there. Repeated bases are harmless.
function checkMaximum(label, inequalities, expectedOther, unitPattern) {
  let tested = 1, feasible = 1, unitBases = 0;
  let bestNumerator = 0n, bestDenominator = 1n;
  for (let k = 1; k <= Math.min(13, inequalities.length); k++) {
    const supports = combinations(13, k);
    for (const active of combinations(inequalities.length, k)) {
      for (const support of supports) {
        tested++;
        const result = basis(inequalities, active, support);
        if (!result) continue;
        feasible++;
        const {point, denominator} = result;
        const numerator = point.reduce((sum, v) => sum + v * v, 0n);
        const square = denominator * denominator;
        assert(numerator <= square);
        if (numerator === square) {
          assert(unitPattern && unitPattern(point, denominator));
          unitBases++;
        } else if (numerator * bestDenominator > bestNumerator * square) {
          const divisor = gcd(numerator, square);
          bestNumerator = numerator / divisor;
          bestDenominator = square / divisor;
        }
      }
    }
  }
  assert.equal(unitBases > 0, Boolean(unitPattern));
  const otherMaximum = bestNumerator + '/' + bestDenominator;
  if (expectedOther) assert.equal(otherMaximum, expectedOther);
  console.log({label, tested, feasible, unitBases, otherMaximum});
}

module.exports = {combinations, row, checkMaximum};
