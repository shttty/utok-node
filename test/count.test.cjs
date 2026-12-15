const { test } = require('node:test');
const assert = require('node:assert/strict');
const { countTokens, countMessages, encodingForModel } = require('..');

test('model routing and explicit encodings', () => {
  for (const [model, encoding] of Object.entries({
    'clp/gpt-6.3-astra': 'o200k', 'gpt-4o': 'o200k', 'gpt-4-turbo': 'cl100k',
    'claude-opus-5-5': 'claude-v5', 'claude-sonnet-5-5': 'claude-v5-sonnet',
    'gemini-4-neon-xhigh': 'gemini4', 'gemini-4-carbon': 'gemini4', 'deepseek-v4': 'deepseek-v3',
  })) {
    assert.equal(encodingForModel(model), encoding);
    assert.equal(countTokens('中英 mixed', { model }), countTokens('中英 mixed', encoding));
  }
  assert.throws(() => encodingForModel('gemini-4-neon-fast'));
  assert.throws(() => countTokens('x', { model: 'not-a-model' }));
  assert.throws(() => countTokens('x', 'no-such-encoding'));
});

test('each batch fragment keeps its own boundary', () => {
  assert.equal(countTokens('hello', 'o200k'), 1);
  assert.equal(countTokens([], 'o200k'), 0);
  assert.equal(countTokens(['hel', 'lo'], 'o200k'), 2);
  assert.equal(countTokens(Array(30).fill('hello'), 'o200k'), 30);
});

test('message text, tool arguments, results and explicit image cost', () => {
  const messages = [
    { role: 'user', content: 'hello' },
    { role: 'assistant', content: [{ type: 'thinking', thinking: 'one' },
      { type: 'toolCall', name: 'read', arguments: { path: '项目' } }] },
    { role: 'toolResult', content: [{ type: 'text', text: 'result' }, { type: 'image' }] },
  ];
  assert.throws(() => countMessages(messages, 'o200k'), /imageTokens/);
  const text = countTokens(['hello', 'one', 'read', '{"path":"项目"}', 'result'], 'o200k');
  assert.equal(countMessages(messages, 'o200k', { imageTokens: 1200 }), text + 1200);
  assert.equal(countMessages(messages, 'o200k', { imageTokens: () => 97 }), text + 97);
  assert.throws(() => countMessages([{ content: [{ type: 'video' }] }], 'o200k'), /Unsupported/);
});
