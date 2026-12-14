#pragma once

// used: MEM::CallVFunc
#include "../../../../include_cheat.h"
#include "../../../others/utilities/memory.h"

class CPVS
{
public:
	void Set(bool bState)
	{
		MEM::CallVFunc<void*, 6U>(this, bState);
	}
};