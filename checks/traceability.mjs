import fs from 'node:fs';
const ids=[...new Set([...fs.readFileSync('SPEC.md','utf8').matchAll(/\bAC-\d+\b/g)].map(m=>m[0]))];
const source=fs.readdirSync('tests').filter(x=>x.endsWith('.py')).map(x=>fs.readFileSync('tests/'+x,'utf8')).join('\n');
let failures=0;for(const id of ids){const pattern=new RegExp('\\b'+id+'\\b');const ok=source.split('\n').some(line=>line.includes('def test_')&&pattern.test(line));console.log(ok?'ok':'FAIL',id);if(!ok)failures++;}if(!ids.length||failures)process.exit(1);
