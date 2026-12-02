# W01 · 小型虚拟仪器读数解析器
[周计划](../../02-每周计划/阶段A-恢复与机台-W01-W04/W01.md) · [笔记](../../04-笔记/W01/note.md) · [周报](../../04-笔记/W01/report.md) · [主项目](../equipment-sim/README.md)
## 起步骨架
帧格式：0xAA | payload长度1字节 | payload（0–32字节）| payload逐字节异或校验（初值0）。输入必须恰好为一帧，返回bool；失败不修改out。初始 parse_frame 返回false，由你实现。冒烟测试只验证非法输入；添加合法帧、截断、超长、坏校验、含NUL、空payload、失败不修改out等测试。命令见[开发环境](../../08-设备与问题排查/开发环境.md)。

V4：解析函数移到frame.cpp（原TODO保留），main只负责冒烟。根目录F5调试，Test: debug / Test: asan。frame_test.cpp提供一个GoogleTest例子；自己补有效帧等测试。
