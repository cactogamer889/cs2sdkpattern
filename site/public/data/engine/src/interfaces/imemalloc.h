#pragma once
#include "../../../include_cheat.h"

namespace sdk
{
	// Minimal IMemAlloc contract used by the utl* containers. The real game engine
	// instance is resolved at runtime through core/interfaces.h; only the vtable shape
	// is needed here to compile.
	class IMemAlloc
	{
	public:
		virtual ~IMemAlloc() = default;

		virtual void* Alloc(std::size_t nSize) = 0;
		virtual void Free(void* pMem) = 0;
		virtual void* ReAlloc(void* pMem, std::size_t nSize) = 0;
	};
}

// Global holder for the memory allocator instance. Filled in by the cheat's interface
// bootstrap; the utl* containers dereference it lazily.
namespace I
{
	inline ::sdk::IMemAlloc* MemAlloc = nullptr;
}
