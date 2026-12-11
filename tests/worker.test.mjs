import test from 'node:test';
import assert from 'node:assert/strict';
import worker from '../worker/src/index.js';

const ORIGIN = 'https://kh-sandbox.github.io';

function createCache() {
  const entries = new Map();
  return {
    async match(request) {
      const response = entries.get(request.url);
      return response ? response.clone() : undefined;
    },
    async put(request, response) {
      entries.set(request.url, response.clone());
    },
    size() { return entries.size; }
  };
}

function setup({ keys = true, provider } = {}) {
  const cache = createCache();
  const calls = [];
  globalThis.caches = { default: cache };
  globalThis.fetch = async (url, options) => {
    calls.push({ url: String(url), options });
    if (provider) return provider(String(url), options);
    return Response.json([{
      meta: { id: 'apple' },
      hwi: { hw: 'apple' },
      fl: 'noun',
      shortdef: ['the firm fruit of an apple tree']
    }]);
  };
  const env = {
    MW_ELEMENTARY_API_KEY: keys ? 'elementary-test-key' : undefined,
    MW_LEARNERS_API_KEY: keys ? 'learners-test-key' : undefined
  };
  const request = (path, { origin = ORIGIN, method = 'GET' } = {}) =>
    worker.fetch(new Request('https://worker.test' + path, {
      method,
      headers: origin ? { Origin: origin } : {}
    }), env);
  return { request, calls, cache };
}

test('health reports configured secrets without exposing them', async () => {
  const { request, calls } = setup();
  const response = await request('/health');
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), {
    ok: true,
    elementaryConfigured: true,
    learnersConfigured: true
  });
  assert.equal(calls.length, 0);
});

test('Ib routes to Elementary Dictionary', async () => {
  const { request, calls } = setup();
  const response = await request('/define?word=apple&level=7');
  const result = await response.json();
  assert.equal(response.status, 200);
  assert.equal(result.source, 'elementary');
  assert.match(calls[0].url, /api\/v3\/references\/sd2\/json\/apple\?key=/);
});

test('Da routes to Learner\'s Dictionary', async () => {
  const { request, calls } = setup();
  const response = await request('/define?word=apple&level=10');
  const result = await response.json();
  assert.equal(response.status, 200);
  assert.equal(result.source, 'learners');
  assert.match(calls[0].url, /api\/v3\/references\/learners\/json\/apple\?key=/);
});

test('same word is cached independently for both reading levels', async () => {
  const { request, calls } = setup();
  await request('/define?word=apple&level=7');
  await request('/define?word=apple&level=10');
  await request('/define?word=apple&level=7');
  await request('/define?word=apple&level=10');
  assert.equal(calls.length, 2);
});

test('rejects multi-word input before calling the provider', async () => {
  const { request, calls } = setup();
  const response = await request('/define?word=red%20apple&level=7');
  assert.equal(response.status, 400);
  assert.equal(calls.length, 0);
});

test('rejects a browser origin other than the published reader', async () => {
  const { request, calls } = setup();
  const response = await request('/define?word=apple&level=7', {
    origin: 'https://example.com'
  });
  assert.equal(response.status, 403);
  assert.equal(calls.length, 0);
});

test('preflight requests from the published reader are accepted', async () => {
  const { request } = setup();
  const response = await request('/define', { method: 'OPTIONS' });
  assert.equal(response.status, 204);
  assert.equal(response.headers.get('Access-Control-Allow-Origin'), ORIGIN);
});

test('missing dictionary Secret returns a service configuration error', async () => {
  const { request, calls } = setup({ keys: false });
  const response = await request('/define?word=apple&level=7');
  assert.equal(response.status, 503);
  assert.equal(calls.length, 0);
});

test('provider failures return a generic error without leaking provider details', async () => {
  const { request } = setup({
    provider: async () => new Response('provider internal details', { status: 429 })
  });
  const response = await request('/define?word=apple&level=10');
  assert.equal(response.status, 502);
  assert.deepEqual(await response.json(), {
    error: 'Dictionary lookup failed.'
  });
});
