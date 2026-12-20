# utok-node

[English](https://github.com/shttty/utok-node/blob/main/README.md)

从 [oh-my-pi](https://github.com/can1357/oh-my-pi)（OMP）抽出 `utok` 引擎，在 Node.js 中同步、离线计算 token 数。

要求 Linux x64、glibc ≥ 2.28、Node.js ≥ 22.19。预编译模块已内置词表，不需要 Rust、Bun、OMP、安装脚本或额外下载。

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

## 计数规则

两个计数函数的第二参都接受编码名或 `{ model, provider? }`。`countTokens` 可传字符串或字符串数组。数组各段**独立计数再求和，不拼接**。空数组返回 0。

只把实际要发送的内容交给 `countMessages`。它计入字符串形式的 `content`、`text` 和 `thinking` 块，以及 `toolCall` 的名称和经 JSON 序列化的参数，分别计数。图片须通过 `imageTokens` 指定每张图的预算，可传非负安全整数，或传接收图片块并返回该整数的函数。缺少图片预算、预算无效或块类型不支持都会抛错。

角色、消息框架和工具声明不计入。调用方负责选取内容，另算封装开销和媒体预算。请求完成后以供应商返回的 usage 为准。

## 编码

`encodingForModel(model, provider?)` 使用随包的 OMP 目录规则，并补充部分 OpenAI 模型族的默认编码。并非所有模型 ID 都能识别，例如 `gemini-4-neon-xhigh` 能识别，`gemini-4-neon-fast` 会抛错。已知编码时可直接指定。Claude 和 Gemini 4 使用重建的分词器，计数为近似值。

| 编码 | 模型族或示例 |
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

## 从源码构建

在 Linux x64 上准备 `rust-toolchain.toml` 指定的 Rust、GCC、binutils、Python 3.11+、tar、Node.js 和 npm。首次构建访问 GitHub、crates.io 和 npm。模块链接 Rust、GCC 栈展开支持、zstd 和词表。Node.js 提供 Node-API，系统提供 glibc（含线程和动态加载接口）。

在新版发行版上，把 Debian 10 amd64 的 `libc6`、`libc6-dev`、`linux-libc-dev`、`libgcc-8-dev` 解包到同一目录，不要安装到宿主。将 `UTOK_SYSROOT` 指向该目录。使用 Debian 10 本机工具链时可跳过 export。若 ELF 要求的 glibc 版本超过 2.28，构建会停止。

```sh
export UTOK_SYSROOT=/path/to/debian10-sysroot
npm run build && npm test && npm pack
```

## 跟进 OMP

在同一环境运行 `npm run update:upstream`。脚本构建并测试 OMP 最新稳定版，成功后才写入 `upstream.json`。检查新增编码、数据许可、工具链要求和 `Cargo.lock`，再运行 `npm pack`。

构建脚本按提交在 Cargo 目标目录缓存分词源码和词表，从 catalog 和 utils 源包中只打包模型解析器，不安装 OMP 运行时。没有定时更新任务。

## CI 与发布

GitHub Actions 在 manylinux_2_28 x86_64 中按 `upstream.json` 固定的版本和提交构建。手动运行只构建并验证安装包。仅推送与包版本匹配的 `v*` 标签，且 Node.js 22 和 26 安装验证均通过后，才通过 npm Trusted Publishing（OIDC）发布同一份包。

## 许可

utok-node 包装层采用 MIT + NO CLAUDE（MITNC-1.0）许可。OMP 代码仍采用 MIT 许可。内嵌数据另有条款，见包中的 `LICENSE`、上游许可、`dist/LICENSE.ctok` 和 `dist/vocabularies.md`。`dist/THIRD-PARTY-NOTICES.txt` 是上游完整通知，仅所用组件的条款适用。

使用和再分发 Gemma 3 分词器及其衍生的 Gemini 4 版本须遵守 `dist/gemma3-TERMS.txt`，包括第 3.2 节和 Gemma 禁止使用政策。来源与修改说明见 `dist/gemma3-NOTICE.txt` 和 `dist/gemini4-NOTICE.txt`。
