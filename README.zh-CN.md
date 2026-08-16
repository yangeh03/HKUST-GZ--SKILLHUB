# HKUST(GZ)-SKILLHUB

**语言：** [English](README.md) | [简体中文](README.zh-CN.md)

由 HKUST(GZ) 社区（学生、教师、校友、职员）共同维护的 **Codex skills** 资源汇总中心。

每个 skill 是一组聚焦的指令（可附带脚本 / 资源），教 Codex 处理某个具体任务：填写 BPM 报销单、查询校园图书馆目录、写一封套磁信……把 skill 文件夹放进你本地的 Codex skills 目录，就能和内置 skill 一样直接使用。

## 为什么存在这个仓库

HKUST(GZ) 有一堆重复又琐碎的数字化流程——BPM 表单系统、SSO 登录、IT helpdesk 工单、图书馆代理、Canvas / Panopto 的各种怪癖、PhD/MPhil 申请材料模板……绝大多数都可以用 Codex 加几段写好的指令自动化掉。这个仓库把这类指令集中到一处，目的有三个：

- 不用每个学期都重新造轮子。
- 一位同学修好的 bug，所有人受益。
- 社区可以审计哪些流程"敢放心让 AI 跑"。

## 仓库结构

```
.
├── README.md                          # 本文件（English）
├── README.zh-CN.md                    # 简体中文版
├── LICENSE                            # MIT
├── skills/
│   ├── README.md                      # skill 目录与添加指南
│   ├── hkust-rbm-reimbursement/       # 第一个 skill — BPM 报销表填写
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── setup.md
│   │   │   ├── field-map.md
│   │   │   └── troubleshooting.md
│   │   └── assets/
│   │       └── profile.example.json
│   └── <your-skill>/                  # 未来的 skill 都放这里
└── .gitignore
```

## 快速开始 — 安装一个 skill

```bash
# 1. 克隆仓库
git clone https://github.com/yangeh03/HKUST\(GZ\)-SKILLHUB.git ~/code/hkustgz-skillhub
cd ~/code/hkustgz-skillhub

# 2. 选出你想要的 skill，软链接到 Codex 的 skills 目录
ln -s "$(pwd)/skills/hkust-rbm-reimbursement" ~/.codex/skills/

# 3. 重启 Codex（或通过 @skills 触发）
```

完成后 Codex 会自动识别这个 skill——说一句"帮我填 RBM 报销"或"fill my RBM reimbursement form"就能触发。

## 快速开始 — 新增一个 skill

详见 [`skills/README.md`](./skills/README.md)。简版步骤：

1. 在 `skills/<your-skill-name>/` 下创建带合法 `SKILL.md` 的目录。
2. 可选添加 `references/` 和 `assets/`。
3. 用内置 validator 检查：
   ```bash
   python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/<your-skill-name>/
   ```
4. 在 `skills/README.md` 的目录表里加一行。
5. 提交 + 开 PR（有写权限可直接 push）。

## 约定

- **不要编造用户专属数据。** Skill 必须向用户索取学号、报销单号等，绝不能写死。
- **破坏性操作前先确认。** 任何 Submit / Send / Delete 类动作都必须经用户明确确认后再执行。
- **记录失败模式。** 你踩过的坑别人也会踩，请写进 `references/troubleshooting.md`。
- **尊重隐私。** 不要把真实学号、导师姓名、财务明细提交进仓库，示例请用占位符。
- **Skill 范围要窄。** 一个 skill = 一个流程，宁可拆、不要堆。

## 社区与贡献

欢迎提 Issue 和 PR。如果你在 HKUST(GZ) 写了一个针对校园流程的 Codex skill 但还没收录，请直接开 PR——这就是这个仓库成长的方式。

## 许可

MIT — 见 [`LICENSE`](./LICENSE)。可自由使用；欢迎注明出处。

## 免责声明

本仓库中的 skill 由社区成员贡献，**不代表 HKUST(GZ) 官方立场**。任何涉及审批或金钱的提交，提交前请务必自行复核。
