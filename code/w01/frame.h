#pragma once
#include <cstdint>
#include <vector>
bool parse_frame(const std::vector<std::uint8_t>& input, std::vector<std::uint8_t>& out);
