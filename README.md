# utok-node

[简体中文](https://github.com/shttty/utok-node/blob/main/README.zh-CN.md)

Count tokens synchronously and offline in Node.js with the `utok` engine extracted from [oh-my-pi](https://github.com/can1357/oh-my-pi) (OMP).

Requires Linux x64, glibc ≥ 2.28 and Node.js ≥ 22.19. The prebuilt addon includes the vocabularies. No Rust, Bun, OMP, install scripts or separate downloads are required.

```sh
npm install utok-node
```

```js
const { countTokens, countMessages, encodingForModel } = require('utok-node');

const encoding = encodingForModel('gpt-4o'); // 'o200k'
countTokens('hello', encoding); // 1
countTokens(['hel', 'lo'], { model: 'gpt-4o' }); // 2
countMessages([
  { role: 'user', content: [{ type: 'text', text: 'hello' }, { type: 'image' }] },
], encoding, { imageTokens: 1200 }); // 1201
```

## Counting rules

Both counters accept an encoding name or `{ model, provider? }` as the second argument. `countTokens` counts a string or sums an array of strings **without joining them**. An empty array returns 0.

Pass `countMessages` only the content you plan to send. It counts string content, `text` and `thinking` blocks, and each `toolCall` name and JSON-stringified arguments as separate fragments. For images, supply `imageTokens` as a nonnegative safe integer per image or a function returning one for each block. Missing or invalid image budgets and unsupported block types throw.

Roles, message framing and tool definitions are not counted. The caller selects the content and budgets for overhead and media. For completed requests, use the provider’s reported usage.

## Encodings

`encodingForModel(model, provider?)` uses bundled OMP catalog rules plus OpenAI family defaults. Not every model ID resolves: `gemini-4-neon-xhigh` works, but `gemini-4-neon-fast` throws. Pass an encoding explicitly if you know it. Claude and Gemini 4 counts are estimates based on reconstructed tokenizers.

| Encoding | Model families or examples |
| --- | --- |
| `o200k` | GPT-4o (`o200k_base`) |
| `cl100k` | GPT-4 Turbo (`cl100k_base`) |
| `claude-v3` | Claude 3 |
| `claude-v47` | Claude 4.7 |
| `claude-v5` | Claude Opus 5.x |
| `claude-v5-sonnet` | Claude Sonnet 5.x |
| `qwen2` | Qwen 2–3.0, Xiaomi MiMo |
| `qwen3` | Qwen 3.5 |
| `deepseek-v3` | DeepSeek V3, V4 |
| `kimi-k2` | Kimi K2 |
| `glm5` | GLM-5 |
| `minimax` | MiniMax M1, M2, M3 |
| `llama4` | Llama 4 |
| `gemma3` | Gemma 3 |
| `gemma4` | Gemma 4 |
| `gemini4` | Gemini 4 Neon, Carbon |
| `jev` | TypeSafe Jev |

## Build from source

On Linux x64, use the Rust toolchain in `rust-toolchain.toml`, GCC, binutils, Python 3.11+, tar, Node.js and npm. The first build accesses GitHub, crates.io and npm. The addon links Rust, GCC unwind support, zstd and the vocabularies. Node.js supplies Node-API and the system supplies glibc, including threading and dynamic loading.

On newer distributions, unpack Debian 10 amd64 `libc6`, `libc6-dev`, `linux-libc-dev` and `libgcc-8-dev` into one directory, not onto the host. Set `UTOK_SYSROOT` to that directory. Skip the export with a native Debian 10 toolchain. The build rejects ELF requirements newer than glibc 2.28.

```sh
export UTOK_SYSROOT=/path/to/debian10-sysroot
npm run build && npm test && npm pack
```

## Update OMP

Run `npm run update:upstream` in the same environment. It builds and tests the latest stable OMP release before writing `upstream.json`. Review new encodings, data licenses, toolchain requirements and `Cargo.lock`, then run `npm pack`.

The build caches tokenizer sources and vocabularies by commit in the Cargo target directory. It bundles only the resolver from the catalog and utils source packages without installing the OMP runtime. Updates are not scheduled.

## CI and publishing

GitHub Actions builds the version and commit pinned in `upstream.json` on manylinux_2_28 x86_64. Manual runs only build and verify the package. Only a pushed `v*` tag matching the package version publishes the same artifact via npm Trusted Publishing (OIDC), after installation checks pass on Node.js 22 and 26.

## License

The utok-node wrapper is licensed under MIT + NO CLAUDE (MITNC-1.0). OMP code remains under the MIT License. Embedded data has separate terms. See `LICENSE`, the upstream licenses, `dist/LICENSE.ctok` and `dist/vocabularies.md` in the distribution. `dist/THIRD-PARTY-NOTICES.txt` contains the full upstream notices; only those for included components apply.

Use and redistribution of the Gemma 3 tokenizer and its modified Gemini 4 variant are subject to `dist/gemma3-TERMS.txt`, including section 3.2 and the Gemma Prohibited Use Policy. See `dist/gemma3-NOTICE.txt` and `dist/gemini4-NOTICE.txt` for sources and modifications.
