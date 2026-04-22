[English](README.md)

# Cross Review（多视角交叉评审）

给你的 AI 加三个专家同事。他们出方案、互相评审，你只管拍板。

开箱即用，无需配置。可选配置第二个 AI 模型以获得真正独立的评审。

支持 Claude Code、Codex、Kiro、Cursor、OpenCode、Gemini CLI 以及任何支持 Agent Skills 标准的 AI 助手。

## 工作方式

### 零配置（单模型）

```
你：    我想给 App 做一个通知系统
你：    交叉评审一下这个方案

Claude: 本次评审我打算使用以下视角：
        - 用户视角：用户真的会用吗？
        - 系统视角：跟现有功能有没有冲突？
        确认后开始。

你：    开始

Claude: [输出方案A]
        [启动隔离的评审角色，从各视角独立评审]
        [综合所有视角意见]

        **最终方案**: ...
        **需要你决策的分歧**:
        > 分歧1：推送 vs 拉取通知模型
        > ...
        **现阶段可以忽略的建议**: ...
```

### 配置了第二个模型（增强）

```
你：    深度评审一下这个设计

Claude: [输出方案A]
        [调用 GPT 从各视角独立出方案]
        [Claude 和 GPT 互相评审]
        [反驳和综合]

        **最终方案**: （综合双方优点）
        **已解决的分歧**: （双方达成一致的点）
        **需要你决策的分歧**: ...
```

第二个模型提供真正独立的视角——不同的训练数据、不同的偏见、不同的盲点。

## 支持的模型

| 提供商 | 模型（API 名称） | API 类型 |
|--------|-----------------|---------|
| OpenAI | `gpt-5.4`, `gpt-5.3`, `gpt-4o` | Chat Completions |
| Anthropic | `claude-opus-4-20250514`, `claude-sonnet-4-20250514`, `claude-haiku-4-20250414` | Messages API |
| Google | `gemini-3.1-pro`, `gemini-3.1-flash`, `gemini-2.5-pro`, `gemini-2.5-flash` | generateContent |
| 深度求索 (DeepSeek) | `deepseek-chat` (V3), `deepseek-reasoner` (R1) | OpenAI 兼容 |
| 智谱 AI (Z.ai) | `glm-5.1`, `glm-5`, `glm-4.7`, `glm-4.5` | OpenAI 兼容 |
| 阿里通义 (Qwen) | `qwen-max`, `qwen-plus`, `qwen3.5-flash` | OpenAI 兼容 |
| 月之暗面 (Kimi) | `kimi-k2.6`, `kimi-k2.5` | OpenAI 兼容 |
| MiniMax | `MiniMax-M2.7`, `MiniMax-M2.7-highspeed`, `MiniMax-M2.5` | OpenAI 兼容 |

只需配置**一个**评审模型即可解锁多模型模式。skill 会自动选择与当前 AI 不同的模型作为评审者。**不配置也能用**——单模型模式通过角色隔离实现多视角评审，开箱即用。

## 安装

### Claude Code

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.claude/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Codex

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.codex/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Kiro

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.kiro/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Cursor

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.cursor/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### OpenCode

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.config/opencode/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Gemini CLI

```bash
gemini extensions install https://github.com/danta-jz/cross-review
```

### 其他 Agent

本 skill 遵循 [Agent Skills](https://agentskills.io) 开放标准。将 `cross-review/`
文件夹复制到你的 agent 的 skills 目录即可。

### 更新

重新执行上面的 clone + copy 命令即可覆盖更新。

### 卸载

```bash
# 从你安装过的平台中删除：
rm -rf ~/.claude/skills/cross-review
rm -rf ~/.codex/skills/cross-review
rm -rf ~/.kiro/skills/cross-review
rm -rf ~/.cursor/skills/cross-review
rm -rf ~/.config/opencode/skills/cross-review

# 配置文件（可选，如果打算重装可以保留）
rm ~/.cross-review-config.json
```

## 配置

### 零配置（默认）

安装后即可使用，无需 API key 或配置文件。skill 通过 sub-agent 隔离或角色扮演，用当前模型从多个视角评审。

### 多模型模式（增强）

如果你想用第二个独立模型来评审，需要创建配置文件。AI 会在你首次请求时引导你完成，也可以手动配置。

#### 引导配置（推荐）

如果你想启用多模型模式，告诉 AI 即可。它会询问：

1. 你当前使用的 AI 产品（claude / gpt 等）
2. 你有哪些其他模型的 API key（如果有的话）

AI 会调用 setup 脚本自动创建配置文件。

#### 手动配置

复制示例配置并编辑：

```bash
cp examples/config.example.json ~/.cross-review-config.json
chmod 600 ~/.cross-review-config.json
```

编辑 `~/.cross-review-config.json`：
- 设置 `current_model` 为你当前使用的 AI（如 `"claude"`）
- 添加你有 API key 的其他模型
- 删除你没有 key 的模型

**最小配置**（只需一个评审模型）：

```json
{
  "current_model": "claude",
  "models": {
    "gpt": {
      "api_key": "sk-你的key",
      "model": "gpt-5.4"
    }
  }
}
```

### 环境变量

API key 也可以通过环境变量设置，优先级高于配置文件：

```bash
export CROSS_REVIEW_GPT_KEY="sk-..."
export CROSS_REVIEW_DEEPSEEK_KEY="sk-..."
```

格式：`CROSS_REVIEW_{模型名大写}_KEY`

### 项目级覆盖

全局配置 `~/.cross-review-config.json` 适用于大多数场景。如果你需要按项目使用不同的
评审模型或 API key，可以在项目根目录放一个 `.cross-review-config.json`。skill 会优先
读取当前目录的配置，找不到再回退到 home 目录。

### 安全提示

- 配置文件包含 API key，请设置权限为仅所有者可读写：`chmod 600 ~/.cross-review-config.json`
- 将 `.cross-review-config.json` 加入全局 gitignore
- 建议使用环境变量代替文件存储 key

## 快速开始

安装后直接用自然语言触发，无需任何配置：

```
"交叉评审一下这个方案"
"从不同视角评审一下"
"评审一下这个设计"
```

或指定模式：

```
"快速评审"     → 单向快速评审
"深度评审"     → 双向辩论式评审
```

## 评审模式

| 模式 | 需要多模型？ | 适用场景 |
|------|------------|---------|
| **Solo Review（单模型）** | 否（默认） | 零配置即可使用 |
| **Quick Review（快速评审）** | 是 | 方案已有雏形，快速验证 |
| **Full Debate（深度评审）** | 是 | 方案还在早期，需要充分碰撞 |

Quick Review 和 Full Debate 需要配置多模型。未配置时，skill 自动使用 Solo Review——
同样提供多视角评审，通过角色隔离实现。

## 评审视角

每次评审根据复杂度使用 1-3 个视角：

| 视角 | 角色 | 关注点 |
|------|------|--------|
| **User（用户）** | 用户体验专家 | 用户真的会用吗？流程顺不顺？ |
| **System（系统）** | 系统架构师 | 跟现有功能冲突吗？边界情况考虑了吗？ |
| **Cost（成本）** | 极简主义工程师 | 有没有更简单的做法？哪里过度设计了？ |

## 目录结构

```
cross-review/
├── SKILL.md                 # 入口文件和配置参考
├── scripts/
│   ├── reviewer.py          # 多模型 API 调用（零依赖）
│   └── setup.py             # 配置文件生成器
├── modes/
│   ├── quick-review.md      # 单向评审流程
│   ├── full-debate.md       # 双向辩论流程
│   └── solo-review.md       # 默认单模型模式
└── references/
    └── perspectives.md      # 各视角的 system prompt
```

## 环境要求

- Python 3.8+（仅使用标准库，无需 pip install）
- 模型 API key（可选——零配置模式无需任何 key）

## 兼容性

| 平台 | 状态 | 安装路径 |
|------|------|---------|
| Claude Code | ✅ 已测试 | `~/.claude/skills/cross-review/` |
| Codex | ✅ 已测试 | `~/.codex/skills/cross-review/` |
| Kiro | ✅ 已测试 | `~/.kiro/skills/cross-review/` |
| Cursor | 🔲 理论支持 | `~/.cursor/skills/cross-review/` |
| OpenCode | 🔲 理论支持 | `~/.config/opencode/skills/cross-review/` |
| Gemini CLI | 🔲 理论支持 | 通过 `gemini extensions install` |

✅ 已测试 = 验证可用。🔲 理论支持 = 遵循 Agent Skills 标准但未亲测。

## 常见问题

**"Config file not found"**
→ 这只影响多模型模式。单模型模式无需任何配置即可使用。如需多模型模式，运行 setup 或手动创建 `~/.cross-review-config.json`。

**"No reviewer model available"**
→ skill 会自动使用单模型模式。如需多模型模式，至少配置一个与 `current_model` 不同的模型。

**脚本卡住或超时**
→ 检查 API key 和网络连接。部分服务商有速率限制，可以尝试换一个模型。

**"python3: command not found"**
→ 安装 Python 3.8+。macOS: `brew install python3`，Ubuntu: `sudo apt install python3`。

## 贡献

欢迎提 Issue 和 PR。提交前请至少用两个不同的模型测试过。

## 许可证

MIT — 详见 [LICENSE](LICENSE)。
