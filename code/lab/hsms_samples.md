# HSMS 最小C++练习（W05）
先运行 secsgem 双端、看 DEBUG 日志。然后在主项目实现一个独立长度/消息头解析函数：前4字节大端长度（不含自身，至少10），随后10字节header：session ID 2B、header byte2（数据消息W-bit/stream或控制消息字段）、byte3（function或控制字段）、PType、SType、system bytes 4B，后面body；检查长度上限与截断。控制消息不能简单按数据消息S/F解释。
从真实回环日志截取样本，例如 Select.req（十六进制）：
`00 00 00 0A FF FF 00 00 00 01 B9 58 A0 A6`
自己编写测试：完整、半帧、连续两帧、长度小于10、超过自定上限；System Bytes用于对应事务。先写解析不急着写完整协议栈，进度顺利再尝试Select/Linktest或S1F1。不要把本地样本当标准全文。参考 [HSMS header实现](https://secsgem.readthedocs.io/en/latest/_modules/secsgem/hsms/header.html)、[SECS消息](https://secsgem.readthedocs.io/en/v0.3.0/reference/secs/functions.html)。
