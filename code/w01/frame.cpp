#include "frame.h"

// TODO: exact frame length, magic, payload limit and checksum.
// On failure leave out unchanged. Implement independently.
bool parse_frame(const std::vector<std::uint8_t>& input,
                 std::vector<std::uint8_t>& out) {
    (void)input;
    (void)out;
    return false;
}
