#pragma once
namespace lab {
enum class State { Idle, Ready, Running, Fault, Stopping };
struct IDevice {
    virtual ~IDevice() = default;
    // Define device commands and explicit error results during W02.
    virtual State state() const = 0;
};
}
