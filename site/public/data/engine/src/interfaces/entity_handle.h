#pragma once
#include "../../../include_cheat.h"

// Minimal entity handle types for IMaterialSystem2
struct CEntityHandle
{
    std::uint32_t m_Index = 0xFFFFFFFF;
    bool IsValid() const { return m_Index != 0xFFFFFFFF; }
};

struct CBaseHandle
{
    std::uint32_t m_Index = 0xFFFFFFFF;
    bool IsValid() const { return m_Index != 0xFFFFFFFF; }
};
