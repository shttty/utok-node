# utok-node

Linux x64 离线同步计量。Node.js ≥ 22.19，glibc ≥ 2.28。安装编好的包，不需要 Rust、Bun、OMP、词表下载或安装脚本。

```sh
npm install --offline ./utok-node-0.1.1.tgz
```

```js
import { countTokens, countMessages, encodingForModel } from 'utok-node';
const encoding = encodingForModel('gpt-6.3-astra'); // o200k
countTokens('你好', encoding);
countTokens(['foo', 'bar'], { model: 'claude-opus-5-5' }); // 每段独立计量，返回总和
countMessages([{ role: 'user', content: '你好' }], { model: 'gemini-4-neon' });
```

`encodingForModel(model, provider?)` 使用构建时打包的 OMP 目录规则。未知模型抛错；可直接指定编码。`o200k`、`cl100k` 分别对应 o200k_base、cl100k_base。完整类型与可选编码见 `count.d.cts`。Claude 为离线计数重建，Gemini 4 是按计费用量重建的近似值。

`countMessages` 接收已投影的消息数组。只计 `content` 中的字符串、`text`、`thinking`、`toolCall` 的名字与 JSON 参数。图片须传第三参 `{ imageTokens: 1200 }` 或 `{ imageTokens: block => ... }`；其他块类型报错。宿主负责选取实际送出的片段、工具声明、消息框架和媒体预算。批量结果为各片段计数之和，不拼接。已完成请求按供应商 usage 计。

## 构建

在 Linux x64 上准备项目 `rust-toolchain.toml` 指定的 Rust、GCC、binutils、Python 3.11+、tar、Node 和 npm。首次构建访问 GitHub、crates.io 和 npm。Rust、GCC 展开支持、zstd 和词表链接进 `.node`；Node 提供 N-API，系统提供 glibc（含线程与动态加载接口）。

新版发行版构建时，将 Debian 10 amd64 的 `libc6`、`libc6-dev`、`linux-libc-dev`、`libgcc-8-dev` 解包到同一目录（不要安装到宿主），将 `UTOK_SYSROOT` 指向它。用 Debian 10 本机工具链构建可省略这个变量。构建脚本会检查 ELF 所需的 glibc 版本，超出 2.28 即停止。升级上游时也使用同一环境。

```sh
export UTOK_SYSROOT=/path/to/debian10-sysroot
npm run build && npm test && npm pack
```

`npm run update:upstream` 跟进 OMP 最新稳定发布，成功后记录 `upstream.json`；再运行测试与打包。检查新增编码、数据许可、工具链与 Cargo.lock。上游分词源文件和词表按 commit 放在 Cargo 目标目录，构建阶段只取 catalog / utils 源包并裁剪解析器，不安装 OMP 运行时。没有定时任务。

GitHub Actions 在 manylinux_2_28 x86_64 容器中使用 `upstream.json` 固定的版本与提交，不执行上游更新。手动运行只生成并验证安装包；仅推送与包版本匹配的 `v*` 标签才会在 Node 22、26 安装验证通过后发布同一份包。

## 许可

包装层 MIT。计量来源：[oh-my-pi](https://github.com/can1357/oh-my-pi)，版本见 `upstream.json`。`dist/` 随附上游许可、词表说明和相关第三方声明。Gemma 3 与其衍生 Gemini 4 词表受随包 Gemma 条款约束。`THIRD-PARTY-NOTICES.txt` 是上游完整通知，仅所用部分适用。
