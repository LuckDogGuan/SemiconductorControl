# V4 可运行实验环境（Linux优先）
提供服务端，不代写学生 C++ 客户端、状态机、测试或RCA。所有本地服务绑定127.0.0.1，非商业协议认证。
打开根目录 [VS Code图形化入口](../../08-设备与问题排查/VSCode图形调试.md)，WSL终端：
```bash
cd /mnt/d/VMShare/SemiconductorControl/code/lab
python3 smoke_test.py
python3 pty_smoke.py
```
| 实验 | 终端A（或VS Code任务） | 终端B |
|---|---|---|
| 运动 | python3 sim_server.py motion | C++ TCP连接127.0.0.1:15001 |
| SCPI | python3 sim_server.py scpi | C++ TCP连接127.0.0.1:15002 |
| 串口 | python3 pty_device.py | 打开打印的/dev/pts/N |
| 异常 | python3 sim_server.py scpi --fault garbage | 客户端验证非法响应 |
Ctrl+C停止。ASCII命令+换行，返回以换行结束，异常除外。
## 运动
HOME、MOVE 10、STATUS?、STOP、ESTOP、FAULT LIMIT、RESET。MOVE立即返回接受，按匀速模型在默认1秒内插值，可用--duration 3。STOP停止于当前点；ESTOP/限位锁存故障，RESET后须重新回零。多客户端可中途停止。教学状态机，不等于认证急停、电机物理或EtherCAT。
## SCPI
*IDN?、MEAS:VOLT?、MEAS:CURR?、SYST:ERR?、*OPC?；*CLS无应答；未知命令进错误队列。虚拟数值，不能冒充真实测量。
## PTY
在 VS Code 运行 **PTY self-test**，或从本目录在 WSL 运行 `python3 pty_smoke.py`。接自己写的客户端时，先运行 `python3 pty_device.py`，再打开它打印出的 `/dev/pts/N`。
## 故障注入
none/split/delay/disconnect/timeout/garbage/truncate。split=分段（TCP可能合并），delay=2秒，disconnect=执行后断开，timeout=执行后不回包（连接仍在，空闲读超时10秒），garbage=非法字节+换行，truncate=部分响应后关闭。--fault-once 限首次匹配响应；--fault-command MOVE 只匹配MOVE及参数。例如：
```bash
python3 sim_server.py motion --fault timeout --fault-once --fault-command MOVE
```
超时不等于未执行，先核对状态，禁止盲重试或假设软件回滚能回滚物理动作。后续自己写客户端测试。
## GEM（W05）
同一Linux环境，安装一次：
```bash
python3 -m venv ~/.venvs/semiconductor-control
~/.venvs/semiconductor-control/bin/python -m pip install -r requirements-gem.txt
~/.venvs/semiconductor-control/bin/python gem_smoke.py
```
Host passive、Equipment active，默认15003。可分别启动 `~/.venvs/semiconductor-control/bin/python gem_peer.py host --demo` 与 `~/.venvs/semiconductor-control/bin/python gem_peer.py equipment --demo`；观察Select、S1F13/F14、S1F1/F2、S1F3/F4、S2F41/F42、S5F1/F2、S6F11/F12。参考机台未实现START/STOP业务，实测返回HCACK=4（ACK不代表执行成功）；S6F11固定报告ID=1000、变量ID=1001（静态教学映射，动态订阅S2F33/F35/F37选修）。Host/EAP模拟器不是完整MES。先看真实报文，再完成[HSMS最小解析](hsms_samples.md)与主项目GEM业务映射；完整协议栈不必写。版本固定secsgem 0.3.0。[Host API](https://secsgem.readthedocs.io/en/v0.3.0/reference/gem/hosthandler.html) · [Equipment API](https://secsgem.readthedocs.io/en/v0.3.0/firststeps/gemequipment.html) · [SECS消息](https://secsgem.readthedocs.io/en/v0.3.0/reference/secs/functions.html)。若缺venv按GUI环境文档安装；Windows历史回环报文通过但有WinError 10057，Linux为主。真实重连、长期稳定、标准一致性未验证。
## 真机边界
W08只部署已有i.MX6ULL上的安全用户态模块，先核对工具链、接线、电压、现有系统，不刷板。CAN需收发器和驱动；无实物用vcan（若支持）/PTY。真实EtherCAT需要从站/网卡，不强制。禁止连接厂网、危险电源或真实运动。

本机 WSL 已准备 ~/.venvs/semiconductor-control（用户级环境，不必重新安装），VS Code 任务 GEM self-test 可直接运行。实测完整上述报文；双方同时建立通信出现额外S1F14警告，教学回环不等于标准认证，长期稳定、重连未测。
