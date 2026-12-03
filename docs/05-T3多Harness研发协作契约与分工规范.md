# 《栖居华章》本地多 Harness（Antigravity × Codex × T3 MiMo/Qoder）协作规范

> 对齐飞书知识库《FDE 研发协作与工程化｜系列入口》（`ImJhwaDawiAhQFkPfy4cT2UmnGd`）与《本地多 Harness 协作架构与工作流》（`CGCGwYDKiibkNXkqNCWc4EManZg`），结合本项目「重文化考据、重三维建模、重交互可视化、重工程质量」特点定制。

---

## 一、角色分工矩阵（扬长避短）

| 协同角色 | 运行入口与模型底座 | 核心职责边界 | 严禁越界事项 |
| :--- | :--- | :--- | :--- |
| **主控总师 & 文化/三维/前端精修**<br>**Antigravity** | 当前主会话 | 1. **历史建筑与江右文化深度调研、全套设计文档与答辩材料执笔**<br>2. **古籍原文校勘、器物传记与第一人称文学旁白撰写**<br>3. **Blender 5.3 参数化 `.glb` 建模与 Cycles 光追定妆渲染**<br>4. **Review Codex 代码 + 亲自操刀前端 Three.js / Canvas / ECharts 旗舰可视化改造与东方审美打磨** | 不把文学/考据文档外包给 GPT/Codex |
| **核心代码实现引擎**<br>**Codex** | `codex exec` / T3 `codex` | 1. 接收冻结的 SQL 语料与接口契约，编写 Spring Boot 3 后端 API、DTO、几何算法与单元测试<br>2. 执行数据库迁移并输出结构化交接单 `.fde/jobs/<job-id>/handoff.md` | **严禁编写项目文档、严禁篡改已冻结的文学文案、严禁未经授权改动 `.glb` 二进制资产** |
| **独立 QA 验收测试员**<br>**T3 Code → MiMo / Qoder** | `~/.t3/bin/t3 thread start`<br>- `mimo-local` (`sensenova-6.8-flash`)<br>- `acpRegistry_qoder_cli` (`deepseek-v4.1-flash`) | 1. 消费团队 TokenPlan 异步独立运行<br>2. 读取 `REVIEW.md` 与 `handoff.md`，复跑 `mvn test`、`npm run build`、PostgreSQL 幂等性校验与 `.glb` 节点交叉核对<br>3. 输出带证据路径的 `.fde/jobs/<job-id>/qa_verdict.md`（`PASS` / `NEEDS_REVIEW` / `FAIL`） | 发现风险或未覆盖项时严禁误标 `PASS`；不直接修改主工作区业务代码 |

---

## 二、本机 T3 Code 接入信息与标准派活命令

- **T3 项目 ID**：`bd2c3a5b-25fb-4873-9438-9cc396d33d99`（`栖居华章 · 古器今居`，路径 `/Users/zhouwei5/Documents/ChatGpt-MacPro/3D`）
- **交接与回执目录**：`/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/.fde/jobs/<job-id>/`
  - `handoff.md`：编码方填写改动意图、涉及文件、正反向自测输出与待重点复查入口；
  - `qa_verdict.md`：T3 下的 MiMo / Qoder 独立填写逐项测试观察、实际输出、覆盖缺口与最终裁定。

### 常用 T3 CLI 调度模板

```bash
# 1. 派发 MiMo Code (TokenPlan SenseNova 6.8 Flash) 执行独立后端与数据幂等验收
~/.t3/bin/t3 thread start \
  --provider mimo-local \
  --model "sensetime-tokenplan/sensenova-6.8-flash" \
  --title "QA｜<任务名> MiMo 独立验收" \
  /Users/zhouwei5/Documents/ChatGpt-MacPro/3D \
  "请先阅读 REVIEW.md 与 .fde/jobs/<job-id>/handoff.md，只读核查代码改动并独立运行验证命令，将完整取证与 PASS/NEEDS_REVIEW/FAIL 结论写入 .fde/jobs/<job-id>/qa_verdict.md。"

# 2. 派发 Qoder CLI (TokenPlan DeepSeek V4.1 Flash) 执行跨层契约与 GLB 节点一致性深度复核
~/.t3/bin/t3 thread start \
  --provider acpRegistry_qoder_cli \
  --model "qoder-custom-42e85d4f-1b76-4b05-97ff-cd51b98bab34/deepseek-v4.1-flash" \
  --title "QA｜<任务名> Qoder 契约与资产复核" \
  /Users/zhouwei5/Documents/ChatGpt-MacPro/3D \
  "请按照 REVIEW.md 独立核对前后端类型契约、构建产物与 GLB 节点映射，输出结论至 .fde/jobs/<job-id>/qa_verdict_qoder.md。"

# 3. 查询 T3 线程状态与回执
~/.t3/bin/t3 thread show <thread-id>
```
