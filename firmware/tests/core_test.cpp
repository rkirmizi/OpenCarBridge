#include "core.hpp"
#include <cassert>

class FakeReader final : public ocb::CanReader {
public:
    ocb::ReadResult result = ocb::ReadResult::empty;
    ocb::Frame next{0x100, 2};
    unsigned calls = 0;
    ocb::ReadResult read(ocb::Frame& frame) override {
        ++calls;
        frame = next;
        return result;
    }
};

int main() {
    using namespace ocb;
    FakeReader fake;
    Core core(fake);
    assert(core.step() == State::idle);
    fake.result = ReadResult::frame;
    assert(core.step() == State::observing);
    fake.result = ReadResult::empty;
    assert(core.step() == State::idle);
    fake.result = ReadResult::fault;
    assert(core.step() == State::fault);
    auto calls = fake.calls;
    fake.result = ReadResult::frame;
    assert(core.step() == State::fault);
    assert(fake.calls == calls);
    Core malformed(fake);
    fake.next = {0x800, 2};
    assert(malformed.step() == State::fault);
    Core oversized(fake);
    fake.next = {0x100, 9};
    assert(oversized.step() == State::fault);
}
