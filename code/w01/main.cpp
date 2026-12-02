#include "frame.h"
#include <iostream>

int main() {
    std::vector<std::uint8_t> output;
    if (parse_frame({}, output)) {
        std::cerr << "Empty input must be rejected\n";
        return 1;
    }
    std::cout << "Starter smoke passed; implement and add valid-frame tests.\n";
    return 0;
}
