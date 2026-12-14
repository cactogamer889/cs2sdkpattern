#pragma once

// generated from cs2-sdk dump — build 14201
// Economy item system singleton. Reached from CCSource2Client the same way skinchangers do; obscures the global item definition & paint-kit schemas.
#include <cstddef>
#include <cstdint>

class CEconItemSystem {
public:
	CEconItemSchema*             m_ptrItemSchema       ; // 0x8 — GetEconItemSchema(): reads the schema pointer at +0x8

	// GetEconItemSchema — rva None
	// TODO: add signature call + prototype from dump
};
