#include "lab/device.hpp"
#include <gtest/gtest.h>
TEST(Scaffold, StateNamesAreDistinct) {
    EXPECT_NE(lab::State::Idle, lab::State::Running);
}
// Add state transitions, timeout, interlock and recovery tests as you implement them.
