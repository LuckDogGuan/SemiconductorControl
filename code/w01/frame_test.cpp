#include "frame.h"
#include <gtest/gtest.h>
// Starter example only. Add your own valid-frame and boundary cases in W01.
TEST(FrameStarter, EmptyInputIsRejectedWithoutChangingOutput) {
    std::vector<std::uint8_t> output{42};
    EXPECT_FALSE(parse_frame({}, output));
    EXPECT_EQ(output, (std::vector<std::uint8_t>{42}));
}
