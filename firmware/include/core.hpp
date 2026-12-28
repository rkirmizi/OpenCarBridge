#pragma once
#include <cstdint>

namespace ocb {
struct Frame {
    std::uint16_t id;
    std::uint8_t length;
};
enum class ReadResult { frame, empty, fault };
class CanReader {
public:
    virtual ~CanReader() = default;
    virtual ReadResult read(Frame& frame) = 0;
};
enum class State { idle, observing, fault };
class Core {
public:
    explicit Core(CanReader& reader) : reader_(reader) {}
    State step() {
        if (state_ == State::fault) return state_;
        Frame frame{};
        switch (reader_.read(frame)) {
        case ReadResult::empty: state_ = State::idle; break;
        case ReadResult::fault: state_ = State::fault; break;
        case ReadResult::frame:
            state_ = (frame.id <= 0x7ff && frame.length <= 8)
                ? State::observing : State::fault;
            break;
        }
        return state_;
    }
private:
    CanReader& reader_;
    State state_ = State::idle;
};
}
