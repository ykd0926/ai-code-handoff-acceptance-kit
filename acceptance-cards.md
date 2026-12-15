# AI 代码验收单怎么写？从一份失败日志到完整验收记录

**杨凯迪（Cody）**

深圳市千帆共创科技有限公司 CTO、TEAM AGENT 项目负责人

打开 [fail.json](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/fail.json)，末尾写着 `"reproduced": true`。这次能签收吗？先看同一次运行的日志。

```text
DEMO-FOLLOWUP FAIL input=P04 expected=P04/12 actual=P03/24 checks=1
```

**未通过。** 选中的是 `P04`，返回的却是 `P03`。验收单上如果只写“期限多了 12 个月”，接手人可能会先去查日期计算，漏掉产品编号也变了。

我写验收单时，先写清**用什么输入，应该得到什么**，再从日志核对实际值、执行的检查数，从 JSON 回执核对用例退出码，最后给出结论和证据位置。下面三张单用同一个虚构用例，展示三种可能的结果。

## 一条命令复跑

解压[示例源码](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/archive/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03.zip)，在包含 `run_demo.py` 的目录里用 Python 3.8 或更高版本执行以下命令。只需标准库。

```bash
python run_demo.py
```

终端最后会打印本次运行的目录 `receipts/run-…/`。打开其中的 `summary.json`，再按文件名找到各自的回执和日志。

**为什么未通过也能复现成功？** 演示脚本故意让一次查询返回错误记录。它预期检查能抓到这个错误，所以在 `fail.json` 里，`expected_exit_code` 和 `actual_exit_code` 都是 `1`。连输出也符合演示预期，且标准错误为空，脚本就记下 `reproduced=true`。三种情形都按预期重现时，外层 `run_demo.py` 返回 `0`。业务验收仍要逐项核对下面的结果。

## 三张验收单

以下各单共用同一份[运行记录](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/summary.json)。示例在 Windows、Python 3.11.9 上运行，开始时间为 2026-12-11 14:57 UTC。回执用 `case_script_sha256` 标明用例脚本的版本。原记录没有 Git 提交号、交接卡版本或复核人，三项均留空。链接固定到保存示例的仓库版本，`author` 标明示例作者。

每张单都附了单独运行该用例的命令。单跑会把结果写到终端。要生成整套 JSON 和日志，请使用上面的 `python run_demo.py`。

### 1. 未通过 · 查到了另一条记录

| 验收项 | 填写内容 |
| --- | --- |
| 用例与输入 | `DEMO-FOLLOWUP`，选中 `P04` |
| 单独复跑 | `python verify_followup.py fail` |
| 通过条件 | 产品编号为 `P04`，期限为 12 个月，用例退出码为 `0` |
| 实测 | `P03`，24 个月。执行 1 项检查，用例退出码 `1` |
| 结论与处理 | **未通过**。编号和期限均不符。先核对选中项与返回记录的对应关系，修正后用同一输入复跑 |
| 证据 | [fail.json](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/fail.json) · [fail.log](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/fail.log) |

### 2. 通过 · 两个字段都相符

| 验收项 | 填写内容 |
| --- | --- |
| 用例与输入 | `DEMO-FOLLOWUP`，选中 `P04` |
| 单独复跑 | `python verify_followup.py pass` |
| 通过条件 | 产品编号为 `P04`，期限为 12 个月，用例退出码为 `0` |
| 实测 | `P04`，12 个月。执行 1 项检查，用例退出码 `0` |
| 结论与范围 | **通过**。仅确认 `P04` 的编号与期限，其他产品未测 |
| 证据 | [pass.json](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/pass.json) · [pass.log](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/pass.log) |

### 3. 受阻 · 加载数据时就停了

| 验收项 | 填写内容 |
| --- | --- |
| 用例与输入 | `DEMO-FOLLOWUP`，计划选中 `P04`，尚未执行到选择步骤 |
| 单独复跑 | `python verify_followup.py blocked` |
| 通过条件 | 产品编号为 `P04`，期限为 12 个月，用例退出码为 `0` |
| 实测 | 在 `load_fixture` 步骤缺少 `fixture-v1.json`，抛出 `FileNotFoundError`。没有查询结果，执行 0 项检查，用例退出码 `2` |
| 结论与处理 | **受阻**。查询逻辑仍待验证。实际交接时须核对数据版本和路径，补齐文件再复跑。演示脚本在这一轮特意不创建该文件 |
| 证据 | [blocked.json](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/blocked.json) · [blocked.log](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/1415bb82ca9ef1707cf0d49c475a4bfec1b24c03/examples/blocked.log) |

## 换成自己的项目

把适用的一张单填回[空白交接模板](https://gist.github.com/ykd0926/dcdff81fa98761dab147e31a6e10d470)。模板里的 `DEMO-01` 是另一份虚构的 PowerShell 填写示例，本页复跑使用 `DEMO-FOLLOWUP`。

提交人先写下交接卡版本、完整 Git 提交号、测试数据版本、目标环境、执行目录、命令和通过条件。复核人再记录实际检出的提交、工作区状态、运行环境、自己的姓名与复核时间，附上**本次运行**生成的日志和回执。代码或通过条件变更后，保留旧单，用新版交接卡复跑。

[TEAM AGENT 从 Mac 到 Windows 的实际交接](https://www.cnblogs.com/team-agent/p/23899301)单独记录了一项约定离线测试通过的过程。本文三张单均来自虚构数据演示。
