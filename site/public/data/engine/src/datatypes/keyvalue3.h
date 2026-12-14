#pragma once
// used: MEM_PAD, FindPattern
#include "../../others/utilities/memory.h"
#include "../../../include_cheat.h"
#include "../../../core/utils/common.h"  // CS_FASTCALL

struct KV3ID_t
{
	const char* szName;
	std::uint64_t unk0;
	std::uint64_t unk1;
};

// KV3 resource. Só o caminho de criação é usado: material resource = KV3 com
// file type 6. LoadFromBuffer/LoadKV3 saíram junto com o shim de CUtlBuffer —
// dependiam de um layout que o projeto nunca teve (MEM_PAD(0x80) opaco) e
// nenhum call site usava.
class CKeyValues3
{
public:
	MEM_PAD(0x100);
	std::uint64_t uKey;
	void* pValue;
	MEM_PAD(0x8);

	static CKeyValues3* CreateMaterialResource()
	{
		using fnSetTypeKV3 = CKeyValues3* (CS_FASTCALL*)(CKeyValues3*, unsigned int, unsigned int);
		static const fnSetTypeKV3 oSetTypeKV3 = reinterpret_cast<fnSetTypeKV3>(MEM::FindPattern(XOR("client.dll"), XOR("40 53 48 83 EC 30 80 FA 06 0F B6 C2 41 B9 16 00 00 00 48 8B D9 44 0F 45 C8")));

		if (oSetTypeKV3 == nullptr)
			return nullptr;

		// Uma única instância: o array de 0x10 só vazava as outras 15.
		auto* pKeyValue = new CKeyValues3();
		return oSetTypeKV3(pKeyValue, 1U, 6U);
	}
};
