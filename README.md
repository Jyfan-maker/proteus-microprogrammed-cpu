# 基于微程序的 CPU 设计与实现

2026 年 12 月计算机组成原理课设。保持 8 位串行模型计算机硬件不变，在 Proteus 中设计并验证新指令。

## 队友演示入口

仓库使用匿名报告，原始课程文档仅在本地保留。个人信息请在仓库外的提交副本中填写。上传前检查截图、文档属性和压缩包中的个人信息。

**先读 [Proteus 演示流程与实测记录表](CPU_Lab/演示流程.md)**，下载 [独立交接包](CPU_Lab.zip) 并完整解压，或直接使用仓库里的 [CPU_Lab](CPU_Lab/) 目录。打开其中的 `CPU.pdsprj`。工程已附编译好的 HEX 文件。

本版实现 TEST 和 CMP，保留 SUB 写回，暂不支持原移位与中断。2026 年 12 月 14 日用 Proteus 8.15 实测，五个短程序和综合程序的端口均与预期一致。综合程序在 7FH 停机，P0=A5H、PC=80H。[加载与运行日志](CPU_Lab/evidence/JS_log.png) 中有总线竞争警告，原因尚未确定。

**首次启动**　点运行后，在右下角 [CLOCK](CPU_Lab/evidence/clock.png) 保持 AUTO，按下再释放 RESET。若点的是红色锁定圆点，需要点两次。只点运行时 ON 可能仍为 0。详见[电路实测记录](CPU_Lab/evidence/README.md)。

- [工程说明及答辩提纲](CPU_Lab/README.md) · [模型测试结果](CPU_Lab/results.txt) · [控制字表](CPU_Lab/control.tsv)
- [报告 Word 版](CPU_Lab/课设报告.docx) · [报告 PDF 版](CPU_Lab/课设报告.pdf) · 离线回放请解压后双击 `trace.html`

## 教师原版示例（仅供对照）

1. 先读 [课设任务指南](agent.md)，了解选题、测试方法和评分标准。
2. 克隆整个仓库，保留原目录结构。用 Proteus 打开 [experiment CPU.pdsprj](基于Proteus的模型计算机微指令设计/experiment%20CPU.pdsprj)。
3. 工程默认加载 `INSTRUCTIONS/EPROM1.HEX`、`EPROM2.HEX`、`EPROM3.HEX` 和 `PROGRAMS/JS.HEX`。初始版本包含老师的 CMP 示例，尚未完成自选指令或仿真验收。
4. 首次运行遇到第一条 HLT 时，先记录 R0、R1，再按电路上的 RESET 继续。对照指南检查比较前后的寄存器、标志和跳转路径。

建议每项指令单独建分支。修改微程序时同步提交 ASM、对应 HEX 和测试记录，说明改动的微地址及对共用指令的影响。
