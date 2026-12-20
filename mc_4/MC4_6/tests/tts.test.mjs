import {test} from 'node:test'; import assert from 'node:assert/strict'; import {chooseVoice} from '../source_code/text_to_speech.mjs';
test('matching locale and missing voice',()=>{const v={lang:'te-IN'};assert.equal(chooseVoice([v],'te'),v);assert.equal(chooseVoice([v],'hi'),null);});
