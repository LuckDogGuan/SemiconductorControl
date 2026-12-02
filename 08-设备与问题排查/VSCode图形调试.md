# VS Code 图形化实操（优先入口）
**不用背 GDB 命令；核心是独立定位。** Windows只编辑、看资料，所有 C++ 编译、调试、仿真优先同一 WSL2 Ubuntu。
## 第一次
1. VS Code 安装 WSL 扩展，连接 Luckfox-Ubuntu-22.04，打开 /mnt/d/VMShare/SemiconductorControl（整个根目录，不是某个周目录）。左下角必须显示 WSL。
2. 扩展页在 WSL 中安装 C/C++、CMake Tools（仓库已推荐）。系统缺 GDB、Python venv 时，自己在有权限的 WSL 终端一次性执行：
```bash
sudo apt update
sudo apt install -y build-essential cmake gdb python3-venv python3-pip
```
远程权限禁止提权，不能代装系统包；Windows已有 Python 环境不等于WSL。仅学习机运行，不对生产环境操作。
3. F5 或 Run and Debug 下拉选择 W01: debug frame parser。点击行号左侧打断点 F9；F10单步、F11进入、Shift+F11跳出。VARIABLES/WATCH看变量，CALL STACK看栈和线程。
4. Ctrl+Shift+P → Tasks: Run Task → Test: debug / Test: asan / Test: tsan（独立构建目录，不混用）。默认 Debug 无 Sanitizer，保持单步体验；ASan+UBSan 用来查内存，TSan 查数据竞争，Release用来交付。
5. GoogleTest已提供小例子；若本机没有，先用CTest smoke。联网时可用 `cmake --preset debug -DFETCH_GOOGLETEST=ON`（固定v1.14.0）或安装 libgtest-dev；本机 .local/googletest 存在会优先使用。不要为环境阻塞延长学习。
## 调试考核
W04选 W04: deliberate crash，定位崩溃的栈与参数；若生成core文件，选择 W04: inspect existing core 并输入绝对路径（需同一次构建的二进制）。在终端仅需了解 `ulimit -c unlimited` 与 `cat /proc/sys/kernel/core_pattern`；若系统不生成core，用GUI实时崩溃栈并记录限制。W08运行 TSan: race practice，阅读报告后自行修复并回归。详细见[实验](../code/debug-lab/README.md)。允许GUI、官方文档，不允许AI代答。备用命令了解 bt、info threads、thread apply all bt 即可。
## 官方图文
- [VS Code C++调试](https://code.visualstudio.com/docs/cpp/cpp-debug)
- [WSL开发](https://code.visualstudio.com/docs/cpp/config-wsl)
- [CMake Tools Linux](https://code.visualstudio.com/docs/cpp/cmake-linux)
- [launch.json与coreDumpPath](https://code.visualstudio.com/docs/cpp/launch-json-reference)
- [GoogleTest CMake入门](https://google.github.io/googletest/quickstart-cmake.html)
- [GCC Sanitizer选项](https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html)

## 本机已配置
- .local/googletest 已下载 v1.14.0（不上传）；Debug 5项冒烟/GTest测试通过。
- WSL 用户级 ~/.venvs/semiconductor-control 已配置 secsgem 0.3.0（不上传）；Tasks: Run Task → GEM self-test。
- 当前 WSL GCC 11.4 TSan 能构建但运行报 unexpected memory mapping；不改系统ASLR，不强行绕过。W08可在支持TSan的Linux虚拟机/服务器运行并记录真实结果。
- GDB 尚缺；首次由用户授权安装后再F5验证；本次未验证GUI实际连接与core保存。
