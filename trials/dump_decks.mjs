import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(import.meta.url); const C = require('../lib/deck-core.js');
const decks = ['promo','review','kickoff'].map(k=>{const ex=C.EXAMPLES[k]; return C.buildDeck(k, ex.inputs, {name:ex.name, minutes:ex.minutes});});
fs.mkdirSync(new URL('./out/', import.meta.url), {recursive:true}); fs.writeFileSync(new URL('./out/decks.json', import.meta.url), JSON.stringify(decks));