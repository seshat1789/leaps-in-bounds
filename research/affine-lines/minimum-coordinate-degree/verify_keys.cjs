const fs = require('fs');
const path = require('path');
const [pencil, table] = process.argv.slice(2);
const algebra = require(path.resolve(pencil)).algebra(10);
for (const line of fs.readFileSync(table, 'utf8').trim().split(/\r?\n/)) {
    const row = JSON.parse(line);
    if (algebra.classify(algebra.decode(row.word), false).key !== row.key) {
        throw Error('Signed projective class mismatch for ' + row.key);
    }
}
