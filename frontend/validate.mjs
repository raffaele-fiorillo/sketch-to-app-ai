import fs from 'fs';
import { parse } from '@babel/parser';

const filepath = process.argv[2];
if (!filepath) {
  console.error('Usage: node validate.mjs <filepath>');
  process.exit(1);
}

try {
  const code = fs.readFileSync(filepath, 'utf8');
  parse(code, {
    sourceType: 'module',
    plugins: [
      'jsx',
      'classProperties',
      'objectRestSpread',
      'optionalChaining',
      'nullishCoalescingOperator'
    ]
  });
  console.log('Validation successful');
  process.exit(0);
} catch (err) {
  console.error(`Validation failed: ${err.message}`);
  if (err.loc) {
    console.error(`LOC: ${err.loc.line}:${err.loc.column}`);
  }
  process.exit(1);
}
