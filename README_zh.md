# agents-skills

[English](README.md)

Wei Sun 的 Agent Skills 货架：给 coding agent 用的按需加载 skill。每个 skill 是一个文件夹加一份 `SKILL.md`；常驻上下文的只有 name 和 description，正文在 description 命中任务时才加载。挑需要的装，不用整库搬。

## 安装

```bash
npx skills add stoneskin/agents-skills
```

按提示挑 skill、挑目标 agent、挑安装范围（项目级或全局）。之后用 `npx skills update` 更新。

## Skill 清单

| Skill | 做什么 | 来源 |
|---|---|---|
| [skill-discovery-first](skills/skill-discovery-first/SKILL.md) | 没有现成 skill 适配新任务时，先查已装目录和生态、改编现成的，再考虑从零写；skill 发布到公仓前先审计源文件。 | 原创 |
| [doc-probe](skills/doc-probe/SKILL.md) | 追问到底：沿理解前沿一轮轮发问、每题附推荐理解，用于学习验收和动手前的需求澄清。 | 改编自 mattpocock/skills（MIT） |
| [handoff](skills/handoff/SKILL.md) | 交接：把当前会话压缩成交接文档——带证据的现状、决定、未决问题、下一步、下一个会话该加载的 skill。 | 改编自 mattpocock/skills（MIT） |
| [verification-before-completion](skills/verification-before-completion/SKILL.md) | 没有新鲜验证证据不许宣称完成：先定证明命令、真跑、读完整输出，再下结论。 | 改编自 obra/superpowers（MIT） |

`index.json` 是机器可读的注册表（name、description、path、version），给不想刮 README 的工具做发现用。

## License

MIT。改编的 skill 在各自 `SKILL.md` 里保留上游归属。
