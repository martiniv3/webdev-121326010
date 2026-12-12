import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const messages = readFileSync(new URL('./messages.jsonl', import.meta.url), 'utf8')
  .split('\n')
  .filter(line => line.trim() && !line.startsWith('//'))
  .map(line => JSON.parse(line).message);
const initialization = messages.find(message => message.method === 'initialize');
initialization.params.protocolVersion = '2025-03-26';
messages.push(
  { jsonrpc: '2.0', id: 7, method: 'tools/call', params: { name: 'upcoming_events', arguments: {} } },
  { jsonrpc: '2.0', id: 8, method: 'tools/call', params: { name: 'list_lectures', arguments: {} } },
  { jsonrpc: '2.0', id: 9, method: 'tools/call', params: { name: 'find_lecture', arguments: { number: 12 } } },
);

const dir = mkdtempSync(join(tmpdir(), 'clubevents-mcp-'));
try {
  const result = spawnSync(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'), ['mcp-server/server.py'], {
    input: messages.map(message => JSON.stringify(message)).join('\n') + '\n',
    encoding: 'utf8',
    env: { ...process.env, DATABASE_URL: join(dir, 'check.db'), APP_ENV: 'development', MCP_SESSION_TOKEN: '' },
    timeout: 10000,
  });
  assert.ifError(result.error);
  assert.equal(result.status, 0, result.stderr);
  const replies = result.stdout.trim().split('\n').map(JSON.parse);
  assert.equal(replies.length, messages.length - 1);
  const reply = id => replies.find(message => message.id === id);
  assert.equal(reply(1).result.protocolVersion, '2025-03-26');
  assert.equal(reply(2).result.tools.length, 7);
  assert.match(reply(3).result.content[0].text, /Lecture 5/);
  assert.equal(reply(4).result.isError, true);
  assert.equal(reply(5).error.code, -32602);
  assert.equal(reply(6).error.code, -32601);
  assert.equal(reply(7).result.isError, true);
  assert.equal(reply(8).result.isError, false);
  assert.equal(JSON.parse(reply(8).result.content[0].text).length, 12);
  assert.equal(reply(9).result.isError, false);
  assert.match(reply(9).result.content[0].text, /Lecture 12: Inference economics and project defenses/);
  console.log(`PASS: ${replies.length} JSON-RPC replies, no reply to notification; handshake, tools, errors and unauthenticated access verified.`);
} finally {
  rmSync(dir, { recursive: true, force: true });
}
