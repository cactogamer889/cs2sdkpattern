#pragma once

#include <cstddef>
#include <cstdint>

namespace button {
    constexpr std::ptrdiff_t attack = 0x222BED0;
    constexpr std::ptrdiff_t attack2 = 0x222BF60;
    constexpr std::ptrdiff_t back = 0x222C1A0;
    constexpr std::ptrdiff_t duck = 0x222C470;
    constexpr std::ptrdiff_t forward = 0x222C110;
    constexpr std::ptrdiff_t jump = 0x222C3E0;
    constexpr std::ptrdiff_t left = 0x222C230;
    constexpr std::ptrdiff_t lookatweapon = 0x2572380;
    constexpr std::ptrdiff_t reload = 0x222BE40;
    constexpr std::ptrdiff_t right = 0x222C2C0;
    constexpr std::ptrdiff_t showscores = 0x2572260;
    constexpr std::ptrdiff_t sprint = 0x222BDB0;
    constexpr std::ptrdiff_t turnleft = 0x222BFF0;
    constexpr std::ptrdiff_t turnright = 0x222C080;
    constexpr std::ptrdiff_t use = 0x222C350;
    constexpr std::ptrdiff_t zoom = 0x25722F0;
    // turnup — stateless input event
    // turndown — stateless input event
    // moveup — stateless input event
    // movedown — stateless input event
    // klook — stateless input event
    // strafe — stateless input event
    // yaw — stateless input event
    // pitch — stateless input event
    // forwardback — stateless input event
    // rightleft — stateless input event
}
