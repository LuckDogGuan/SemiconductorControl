#include <thread>
#include <iostream>
// Deliberate shared-state data race. Diagnose and fix independently.
int sample_count = 0;
void collect() { for (int i=0; i<100000; ++i) ++sample_count; }
int main() {
    std::thread a(collect), b(collect);
    a.join(); b.join();
    std::cout << sample_count << '\n';
}
