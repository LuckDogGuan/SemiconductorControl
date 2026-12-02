# 可直接启动的实操环境（V3）
服务端是教学仿真器；你负责C++客户端、设备状态机、测试和故障定位。不是实际设备SDK，也不是商业SCPI/GEM认证。
在 PowerShell: `cd D:\VMShare\SemiconductorControl\code\lab`；WSL: `cd /mnt/d/VMShare/SemiconductorControl/code/lab`（以下用 python3，Windows用python）。
| 实验 | 终端A | 终端B |
|---|---|---|
| 先验证环境 | python3 smoke_test.py | 不需要 |
| 模拟运动 | python3 sim_server.py motion | 自己用C++ TCP连接127.0.0.1:15001 |
| 模拟仪器 | python3 sim_server.py scpi | C++ TCP连接127.0.0.1:15002 |
| 异常 | python3 sim_server.py scpi --fault split | 测试分包；另试delay/disconnect |
| 虚拟串口（仅Linux） | python3 pty_device.py | C++ termios打开打印的/dev/pts/N |
| 串口自检（Linux） | python3 pty_smoke.py | 不需要 |
所有端口仅绑定本机127.0.0.1。Ctrl+C停止；同一端口不要启动两个服务。每条命令ASCII+换行，TCP返回以换行结束。
## 模拟运动（自定义练习协议，不是EtherCAT）
STATUS?、HOME、MOVE 10、STOP、FAULT LIMIT、RESET。未回零拒绝MOVE，位置范围0–100，0.3秒后到达目标（简化模型），RESET后必须重新回零。FAULT LIMIT模拟限位，不代表真实安全回路。MOVE返回OK表示接受，不表示完成；读STATUS?确认。每次实验重启服务清空状态。
## 模拟SCPI子集
*IDN?、MEAS:VOLT?、MEAS:CURR?、SYST:ERR?、*OPC?；*CLS无响应；错误命令进入错误队列，无即时响应。读数固定算法模拟，不是DUT真实电性。以限值做TestPlan；超时标Invalid。--fault delay使响应延迟2秒；--fault split将响应分两次发送（TCP仍可能合并）；--fault disconnect在处理命令后不返回，测试重复动作风险。
## 真正的HSMS/SECS-II（W05）
使用 secsgem==0.3.0，不用自定义JSON冒充SECS/GEM。
Windows PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-gem.txt
.\.venv\Scripts\python.exe gem_peer.py host
```
另开PowerShell同目录：
```powershell
.\.venv\Scripts\python.exe gem_peer.py equipment
```
Host passive, Equipment active, 127.0.0.1:15003；Host看到S1F1 response后退出；Equipment Ctrl+C。可用Wireshark loopback抓包，未装则看DEBUG日志。先对照[0.3.0 handler API](https://secsgem.readthedocs.io/en/latest/gem/handler.html)；扩展[status variable / event](https://secsgem.readthedocs.io/en/v0.3.0/firststeps/gemequipment.html)。若依赖安装失败记录日志，不宣称通过。无需为GEM购买硬件。不要将Windows回环和WSL回环假定为同一网络；两个GEM进程在同一Windows环境运行。
## 真机（W08）与模拟的边界
i.MX6ULL只使用现有Linux和安全的GPIO/串口/CAN；先核对板型、系统、串口接线和电压，不刷机。CAN需要驱动支持和收发器；无实物用vcan（需内核支持），命令见[环境](../../08-设备与问题排查/开发环境.md)。不控制真实运动、电源或生产设备。真实EtherCAT需要兼容从站及网卡，现阶段不强制；不把虚拟轴说成EtherCAT实操。

## 本机已验证（2026-12-02）
WSL: `python3 smoke_test.py` 与 `python3 pty_smoke.py` 实际通过。Windows 的 `.venv` 已安装 secsgem==0.3.0，无需重复安装。执行 `.\.venv\Scripts\python.exe gem_smoke.py` 可自动启动两个本地进程、观察Select.req/rsp、S1F13/F14和S1F1/F2、清理子进程。实际报文交换通过；Windows secsgem 0.3.0 被动端有 WinError 10057 的监听线程异常，双端仍完成上述报文；长期运行、断线重连及优雅退出未验证。自检会终止自身创建的进程。不要把冒烟通过当作完整协议或长期运行通过。实际安装包用 HsmsSettings 而非部分在线示例中的 Settings。
