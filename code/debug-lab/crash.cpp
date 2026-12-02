#include <csignal>
#include <iostream>
#include <stdexcept>
// Deliberate crash in an isolated learning binary; no real hardware.
void driver_read(int status) {
    if (status == 7) std::raise(SIGABRT);
    std::cout << "read OK\n";
}
void acquire(int status) { driver_read(status); }
int main() { acquire(7); }
