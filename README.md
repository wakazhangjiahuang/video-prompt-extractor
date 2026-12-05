# video-prompt-extractor (v3.0 定稿架构)

多体裁视频逆向模块化提示词引擎：上传任意参考视频 -> 客观取证 -> 5 域正交原子拆解 -> 编译单文件双态同源 `prompt.md`（自然语言 + 精确 Design Tokens）-> 经 3 道门禁验稿入库，直接喂给任意传统剪辑 Skill 使用（零阶段 B 剪辑耦合）。

## 仓库目录结构

```text
video-prompt-extractor/
├── skills/video-prompt-extractor/SKILL.md   # 标准顶层 Skill（原生兼容 npx skills add）
├── core/5_domain_protocol.md                # 5 域正交拆解 + 5 层 Z-Index + 3 道门禁规范
├── templates/                               # 知识库（预置 42s 科技口播 + 磨砂胶囊列表两套已验稿 prompt.md）
├── scripts/
│   ├── extract_telemetry.py                 # Gate 1：ffprobe 客观取证 + 关键帧拼图
│   ├── audit_prompt_md.py                   # Gate 2：静态去硬编码与结构验稿
│   └── build_dist.py                        # 一键生成 Gemini/WorkBuddy skill.zip、GPT 包与本机绝对路径 MCP 配置
├── mcp_server/prompt_kb_mcp.py              # 零依赖知识库 & 验稿 MCP（list/get/save/audit）
├── workbench/                               # 本地全功能交互工作台（http://127.0.0.1:8788）
└── docs/index.html                          # GitHub Pages 在线独立网页工作台入口
```

## 快速上手

```bash
# 1. 启动本地独立网页交互工作台（http://127.0.0.1:8788）
bash workbench/start_workbench.sh

# 2. 一键构建全平台 Skill 包与本机绝对路径 MCP 配置
python3 scripts/build_dist.py

# 3. 验证 Gate 2 静态验稿
python3 scripts/audit_prompt_md.py templates/ai_packaging_demo_42s/prompt.md

# 4. 推上 GitHub 后，在 Settings -> Pages 选择 main 分支 /docs 目录即可开启在线独立网页工作台
```
