const native = require('./dist/utok.node');
const { resolveModelTokenizer } = require('./dist/resolve.cjs');

function encodingForModel(model, provider = '') {
  const known = resolveModelTokenizer(model, provider);
  if (known) return known;
  // These OpenAI families use the catalog's implicit default. Unknown IDs must not inherit it.
  const bare = model.slice(model.lastIndexOf('/') + 1);
  if (/^(?:gpt-4o|gpt-4\.[15]|o[134])(?:-|$)/i.test(bare)) return 'o200k';
  throw new RangeError(`No encoding for ${model}; specify an encoding explicitly`);
}

function countTokens(input, target) {
  const encoding = typeof target === 'string' ? target : encodingForModel(target.model, target.provider);
  return native.countTokens(input, encoding);
}

// Count projected content only. Framing and media pricing belong to the caller.
function countMessages(messages, target, options = {}) {
  const parts = [];
  let media = 0;
  for (const { content } of messages) {
    if (typeof content === 'string') {
      parts.push(content);
      continue;
    }
    for (const block of content) {
      switch (block.type) {
        case 'text': parts.push(block.text); break;
        case 'thinking': parts.push(block.thinking); break;
        case 'toolCall': parts.push(block.name, JSON.stringify(block.arguments)); break;
        case 'image': {
          const cost = typeof options.imageTokens === 'function' ? options.imageTokens(block) : options.imageTokens;
          if (!Number.isSafeInteger(cost) || cost < 0) throw new TypeError('Image requires a nonnegative imageTokens budget');
          media += cost;
          break;
        }
        default: throw new TypeError(`Unsupported content block: ${block.type}`);
      }
    }
  }
  return countTokens(parts, target) + media;
}

exports.countTokens = countTokens;
exports.countMessages = countMessages;
exports.encodingForModel = encodingForModel;
