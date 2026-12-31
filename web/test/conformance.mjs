// The browser engine must agree with the Python one. Regenerate the fixtures
// with `python scripts/build_web.py` after changing the engine.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { compile } from '../wajeez.js';

const here = dirname(fileURLToPath(import.meta.url));
const fixtures = JSON.parse(
  readFileSync(join(here, '..', '..', 'tests', 'fixtures', 'conformance.json'), 'utf8')
);

let failures = 0;
for (const [name, expected] of Object.entries(fixtures)) {
  const actual = compile(expected.input, { shape: expected.shape });
  const checks = [
    ['before', actual.before, expected.before],
    ['after', actual.after, expected.after],
    ['taskType', actual.analysis.taskType, expected.taskType],
    ['language', actual.analysis.language, expected.language],
    ['dialect', actual.analysis.dialect, expected.dialect],
    ['category', actual.recommendation.category, expected.category],
    ['model', actual.recommendation.model, expected.model],
    ['prompt', actual.prompt, expected.prompt],
  ];
  for (const [field, got, want] of checks) {
    if (got !== want) {
      failures += 1;
      console.log(`FAIL ${name}.${field}`);
      if (field === 'prompt') {
        console.log('  python:', JSON.stringify(want));
        console.log('  js    :', JSON.stringify(got));
      } else {
        console.log(`  python: ${want}`);
        console.log(`  js    : ${got}`);
      }
    }
  }
}

const total = Object.keys(fixtures).length;
if (failures === 0) {
  console.log(`conformance: ${total} cases, all fields match the Python engine`);
} else {
  console.log(`conformance: ${failures} mismatch(es) across ${total} cases`);
  process.exitCode = 1;
}
