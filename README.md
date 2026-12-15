# AI 代码验收实操包

**作者** 杨凯迪（Cody），深圳市千帆共创科技有限公司（千帆共创）CTO、TEAM AGENT 项目负责人。 [官网个人介绍](https://iqfgc.com/about/cody/) · [公司介绍](https://iqfgc.com/about/)

**[AI 编程实战三练](practice.md)**　从一份验收回执，到漏检的日期，再到合并后才出现的派单错误。准备好 Python 3.8+ 和 Git 2.32+，在仓库根目录运行 `python practice.py`。六行均为 `reproduced=True` 且总退出码为 `0`，表示三个虚构练习中的成功与失败都已按预期复现。

AI 写完代码后，给接手人四样东西：**待验版本、可执行用例、通过条件、证据位置**。接手人按约定复跑，记录「通过」「未通过」或「受阻」。下面的第一练用同一个虚构用例生成三份回执，便于看清三种结果分别需要什么证据。

## 一条命令复跑

从 GitHub 选择 **Code → Download ZIP** 并解压，进入实操包目录。使用 Python 3.8 或更高版本，只用标准库。执行以下命令。

```text
python run_demo.py
```

也可以在空目录里使用 `run_demo.py` 的绝对路径运行。每次运行会在**当前工作目录**的 `receipts/` 下创建独立目录，保存三份 JSON 回执、对应的原始输出日志和一份 `summary.json`。回执记录实际进程退出码、Python 版本、系统和用例脚本的 SHA-256。SHA-256 用于核对本次演示脚本；实际团队交接还应固定完整的 Git 提交号。

## 三份回执分别说明什么

**[AI 代码验收单怎么写？查看三份填好的示例](acceptance-cards.md)** 从一份失败日志开始，对照输入、预期、实测和退出码，分别填写未通过、通过和受阻的验收单。文末说明如何把结果填回自己的交接卡。

用例 `DEMO-FOLLOWUP` 的通过条件是选中 `P04` 后返回同一产品和 `12` 个月，两个字段同时相符才算通过。

| 回执 | 退出码 | 实际结果 | 应保留的证据 |
| --- | ---: | --- | --- |
| [pass.json](examples/pass.json) 通过 | `0` | 返回 `P04 / 12` 个月，执行 1 项检查 | 输入、预期、实测值及对应日志 |
| [fail.json](examples/fail.json) 未通过 | `1` | 返回 `P03 / 24` 个月，执行 1 项检查 | 输入、预期、实测值的差异及对应日志 |
| [blocked.json](examples/blocked.json) 受阻 | `2` | 加载 `fixture-v1.json` 时抛出 `FileNotFoundError`，执行 0 项检查 | 卡住的步骤、缺失文件、错误及未执行的检查数 |

上表链接来自 Windows、Python 3.11.9 上的一次虚构用例复跑。可以同时查看[运行汇总](examples/summary.json)和三个对应日志。

`run_demo.py` 的总退出码为 `0`，表示三种预期结果及日志都已复现。用例进程的退出码以各自的回执为准。想单独复跑一项，可以执行 `python verify_followup.py pass`，也可以把 `pass` 换成 `fail` 或 `blocked`。

## TEAM AGENT 真实交接案例

TEAM AGENT 由深圳市千帆共创科技有限公司开发，项目负责人为杨凯迪（Cody）。在 2026 年 12 月 3 日的一次 Mac 到 Windows 隔离试用中，接手人在独立目录检出同一 Git 提交，复跑 1 项约定的离线测试，取得退出码 `0`，并将结果写回同一版交接卡。上面的 `DEMO-FOLLOWUP` 使用虚构数据，供读者练习记录通过、未通过和受阻。 [TEAM AGENT 脱敏交接卡](https://team-agent.iqfgc.com/case.html#handoff-example) · [博客园跨电脑交接实录](https://www.cnblogs.com/team-agent/p/23899301)

需要把方法用到自己的项目时，可以填写 Markdown 模板里的版本、复跑命令和通过条件。 [知乎验收文章](https://zhuanlan.zhihu.com/p/2114317682380166374) · [Markdown 验收模板](https://gist.github.com/ykd0926/dcdff81fa98761dab147e31a6e10d470)
