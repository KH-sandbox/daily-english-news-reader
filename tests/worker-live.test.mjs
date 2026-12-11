import test from 'node:test';
import assert from 'node:assert/strict';

const BASE = 'https://daily-english-dictionary.k-hara-aprl18.workers.dev';
const ORIGIN = 'https://kh-sandbox.github.io';

async function get(path) {
  return fetch(BASE + path, {
    headers: {
      Origin: ORIGIN,
      Accept: 'application/json'
    },
    signal: AbortSignal.timeout(20000)
  });
}

test('production Worker health and both dictionary credentials are ready', async () => {
  const response = await get('/health');
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('access-control-allow-origin'), ORIGIN);
  const health = await response.json();
  assert.equal(health.ok, true);
  assert.equal(health.elementaryConfigured, true);
  assert.equal(health.learnersConfigured, true);
});

test('production Ib lookup returns an Elementary Dictionary definition', async () => {
  const response = await get('/define?word=apple&level=7');
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('access-control-allow-origin'), ORIGIN);
  const result = await response.json();
  assert.equal(result.found, true);
  assert.equal(result.source, 'elementary');
  assert.ok(Array.isArray(result.definitions) && result.definitions.length > 0);
});

test('production Da lookup returns a Learner\'s Dictionary definition', async () => {
  const response = await get('/define?word=apple&level=10');
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('access-control-allow-origin'), ORIGIN);
  const result = await response.json();
  assert.equal(result.found, true);
  assert.equal(result.source, 'learners');
  assert.ok(Array.isArray(result.definitions) && result.definitions.length > 0);
});
