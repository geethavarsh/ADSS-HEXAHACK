import {test} from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
const d=JSON.parse(fs.readFileSync(new URL('../source_code/locales.json',import.meta.url)));
test('all language keys match',()=>{for(const lang of ['te','hi']) assert.deepEqual(Object.keys(d[lang]).sort(),Object.keys(d.en).sort());});
