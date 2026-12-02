#include <cstdint>
#include <iostream>
#include <vector>

// TODO: exact frame length, magic, payload limit and checksum.
// On failure leave out unchanged. Implement independently.
bool parse_frame(const std::vector<std::uint8_t>& input,
                 std::vector<std::uint8_t>& out) {
    (void)input;
    (void)out;
    return false;
}

int main() {
    std::vector<std::uint8_t> output;
    if (parse_frame({}, output)) {
        std::cerr << "Empty input must be rejected\n";
        return 1;
    }
    std::cout << "Starter smoke passed; implement and add valid-frame tests.\n";
    return 0;
}
