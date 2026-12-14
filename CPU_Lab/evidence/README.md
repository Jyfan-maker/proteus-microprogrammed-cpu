# Proteus 电路实测记录

2026 年 12 月 14 日，Proteus 8.15.34318，沿用教师原理图。所有截图均为仿真窗口局部或全图。在工程副本中逐个装入测试文件，启动后按下、释放 RESET，到 HLT 后暂停，分区读取电平。运行方式见[演示流程](../演示流程.md)。

红色为 1，蓝色为 0。寄存器按 Q7 到 Q0 读取，PSW 按 Q1（7 脚）及 Q2（11 脚）读取 ZF、SF，PC 从 PC_H4B 到 PC_L4B 各读 Q3～Q0。下表均为停机实测，IR 均为 01。点击各数值查看原图。AR 为 HLT 地址，PC 已递增。

|用例|R0 / R1|ZF / SF|AR|PC|P0|预期 P0|
|---|---|---|---|---|---|---|
|TEST_Z|[F0 / 0F](TEST_Z_REG.png)|[1 / 0](TEST_Z_PSW.png)|[0E](TEST_Z_REG.png)|[0F](TEST_Z_PC.png)|[22](TEST_Z_P0.png)|22|
|TEST_NZ|[F0 / 80](TEST_NZ_REG.png)|[0 / 1](TEST_NZ_PSW.png)|[0A](TEST_NZ_REG.png)|[0B](TEST_NZ_PC.png)|[11](TEST_NZ_P0.png)|11|
|CMP_LT|[03 / 04](CMP_LT_REG.png)|[0 / 1](CMP_LT_PSW.png)|[0E](CMP_LT_REG.png)|[0F](CMP_LT_PC.png)|[22](CMP_LT_P0.png)|22|
|CMP_GT|[04 / 03](CMP_GT_REG.png)|[0 / 0](CMP_GT_PSW.png)|[0A](CMP_GT_REG.png)|[0B](CMP_GT_PC.png)|[11](CMP_GT_P0.png)|11|
|CMP_EQ|[04 / 04](CMP_EQ_REG.png)|[1 / 0](CMP_EQ_PSW.png)|[0E](CMP_EQ_REG.png)|[0F](CMP_EQ_PC.png)|[22](CMP_EQ_P0.png)|22|
|JS_7F|[00 / 03](JS_7F_REG.png)|[1 / 0](JS_7F_PSW.png)|[7F](JS_7F_REG.png)|[80](JS_7F_PC.png)|[A5](JS_7F_P0.png)|A5|
|break_04|[F0 / 0F](break_04_REG.png)|[0 / 1](break_04_PSW.png)|[04](break_04_REG.png)|[05](break_04_PC.png)|[00](break_04_P0.png)|—|
|break_05|[F0 / 0F](break_05_REG.png)|[1 / 0](break_05_PSW.png)|[05](break_05_REG.png)|[06](break_05_PC.png)|[00](break_05_P0.png)|—|
|break_0B|[F0 / 0F](break_0B_REG.png)|[1 / 0](break_0B_PSW.png)|[0B](break_0B_REG.png)|[0C](break_0B_PC.png)|[00](break_0B_P0.png)|—|
|break_2C|[03 / 04](break_2C_REG.png)|[0 / 1](break_2C_PSW.png)|[2C](break_2C_REG.png)|[2D](break_2C_PC.png)|[F0](break_2C_P0.png)|—|
|initial|[04 / 04](initial_REG.png)|[0 / 1](initial_PSW.png)|[46](initial_REG.png)|[47](initial_PC.png)|[E7](initial_P0.png)|A5|

JS_7F 对应完整 JS.HEX。[全图](CPU.png)左下角为 P0。break 系列为独立的单断点副本，依次观察 TEST 前、TEST 后、JZ 落点、CMP 后。首次执行 TEST 前的标志是启动读数，不作为指令预期。断点程序尚未到最终输出，P0 仅记录当时端口。

initial 是修正前的失败样本。相等输入却有 SF=1、ZF=0。更正 JZ（18H）后仍出现 E7。交换 TEST 和 CMP 入口以满足减法的 IR4 条件，再把程序压缩到低 128 字节，最终在 7FH 停机。[片选连线](address.png)可见 AR7 控制 ROM 和 RAM。

[完整程序加载与告警](JS_log.png)显示控制 ROM 各 32 字节，程序 ROM 128 字节。这次运行在 5.04 s、5.46 s 出现 BUS_0～BUS_7 逻辑竞争警告。警告原因尚未确定，端口与停机读数仅支持所列功能结论。软件模型不包含门延时和总线竞争，不能据此排除时序问题。
