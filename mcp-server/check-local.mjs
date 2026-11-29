import { spawnSync } from 'node:child_process';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const dir=mkdtempSync(join(tmpdir(),'clubevents-mcp-'));
try {
  const result=spawnSync(process.env.PYTHON || (process.platform==='win32'?'python':'python3'),['mcp-server/server.py'],{input:readFileSync('mcp-server/messages.jsonl','utf8'),encoding:'utf8',env:{...process.env,DATABASE_URL:join(dir,'check.db'),APP_ENV:'development',MCP_SESSION_TOKEN:''},timeout:10000});
  assert.equal(result.status,0,result.stderr);const replies=result.stdout.trim().split('\n').map(JSON.parse);assert.equal(replies.length,8);const r=id=>replies.find(x=>x.id===id);assert.equal(r(1).result.protocolVersion,'2025-03-26');assert.equal(r(2).result.tools.length,7);assert.ok(r(3).result.content[0].text.includes('Lecture 5'));assert.equal(r(4).result.isError,true);assert.equal(r(5).error.code,-32602);assert.equal(r(6).error.code,-32601);assert.equal(r(7).result.isError,true);assert.equal(r(8).result.isError,false);console.log('PASS: 8 JSON-RPC replies, no reply to notification; handshake, tools, errors and unauthenticated access verified.');
} finally { rmSync(dir,{recursive:true,force:true}); }
