#pragma once

#include <cstdint>
#include <cstring>

struct Vector2D { float x, y; };
struct Vector { float x, y, z; };
struct QAngle { float x, y, z; };

enum EConVarFlag : int
{
	FCVAR_NONE = 0,
	FCVAR_UNREGISTERED = (1 << 0),
	FCVAR_DEVELOPMENTONLY = (1 << 1),
	FCVAR_GAMEDLL = (1 << 2),
	FCVAR_CLIENTDLL = (1 << 3),
	FCVAR_HIDDEN = (1 << 4),
	FCVAR_PROTECTED = (1 << 5),
	FCVAR_SPONLY = (1 << 6),
	FCVAR_ARCHIVE = (1 << 7),
	FCVAR_NOTIFY = (1 << 8),
	FCVAR_USERINFO = (1 << 9),
	FCVAR_CHEAT = (1 << 14),
	FCVAR_PRINTABLEONLY = (1 << 10),
	FCVAR_UNLOGGED = (1 << 11),
	FCVAR_NEVER_AS_STRING = (1 << 12),
	FCVAR_REPLICATED = (1 << 13),
	FCVAR_DEMO = (1 << 16),
	FCVAR_DONTRECORD = (1 << 17),
	FCVAR_RELOAD_MATERIALS = (1 << 20),
	FCVAR_RELOAD_TEXTURES = (1 << 21),
	FCVAR_NOT_CONNECTED = (1 << 22),
	FCVAR_MATERIAL_SYSTEM_THREAD = (1 << 23),
	FCVAR_ARCHIVE_XBOX = (1 << 24),
	FCVAR_ACCESSIBLE_FROM_THREADS = (1 << 25),
	FCVAR_SERVER_CAN_EXECUTE = (1 << 28),
	FCVAR_SERVER_CANNOT_QUERY = (1 << 29),
	FCVAR_CLIENTCMD_CAN_EXECUTE = (1 << 30),
	FCVAR_MATERIAL_THREAD_MASK = (FCVAR_RELOAD_MATERIALS | FCVAR_RELOAD_TEXTURES | FCVAR_MATERIAL_SYSTEM_THREAD)
};

enum EConVarType : short
{
	EConVarType_Invalid = -1,
	EConVarType_Bool,
	EConVarType_Int16,
	EConVarType_UInt16,
	EConVarType_Int32,
	EConVarType_UInt32,
	EConVarType_Int64,
	EConVarType_UInt64,
	EConVarType_Float32,
	EConVarType_Float64,
	EConVarType_String,
	EConVarType_Color,
	EConVarType_Vector2,
	EConVarType_Vector3,
	EConVarType_Vector4,
	EConVarType_Qangle,
	EConVarType_MAX
};

struct ColorVal {
	uint8_t r, g, b, a;
};

struct Vec4 {
	float x, y, z, w;
};

using Vec2 = Vector2D;
using Vec3 = Vector;
using QAngle_t = QAngle;

union CVValue_t
{
	bool i1;
	short i16;
	uint16_t u16;
	int i32;
	uint32_t u32;
	int64_t i64;
	uint64_t u64;
	float fl;
	double db;
	const char* sz;
	ColorVal clr;
	Vec2 vec2;
	Vec3 vec3;
	Vec4 vec4;
	QAngle_t ang;
};

class CConVar
{
public:
	const char* szName;              // 0x00
	CVValue_t* m_pDefaultValue;      // 0x08
	uint8_t pad_0010[16];            // 0x10
	const char* szDescription;       // 0x20
	uint32_t nType;                  // 0x28
	uint32_t nRegistered;            // 0x2C
	uint32_t nFlags;                 // 0x30
	uint8_t pad_0034[36];            // 0x34
	CVValue_t value;                 // 0x58
};

class IEngineCvar
{
public:
	CConVar* Find(const char* name)
	{
		uint16_t size = *reinterpret_cast<uint16_t*>(reinterpret_cast<uintptr_t>(this) + 66) & 0x7FFF;
		uintptr_t array_ptr = *reinterpret_cast<uintptr_t*>(reinterpret_cast<uintptr_t>(this) + 72);
		if (!array_ptr)
			return nullptr;

		struct Node_t {
			CConVar* pConVar;
			uint16_t prev;
			uint16_t next;
			uint32_t pad;
		};

		Node_t* nodes = reinterpret_cast<Node_t*>(array_ptr);
		for (uint16_t i = 0; i < size; i++)
		{
			CConVar* pConVar = nodes[i].pConVar;
			if (pConVar && pConVar->szName && strcmp(pConVar->szName, name) == 0)
				return pConVar;
		}

		return nullptr;
	}

	void UnlockHiddenCVars()
	{
		uint16_t size = *reinterpret_cast<uint16_t*>(reinterpret_cast<uintptr_t>(this) + 66) & 0x7FFF;
		uintptr_t array_ptr = *reinterpret_cast<uintptr_t*>(reinterpret_cast<uintptr_t>(this) + 72);
		if (!array_ptr)
			return;

		struct Node_t {
			CConVar* pConVar;
			uint16_t prev;
			uint16_t next;
			uint32_t pad;
		};

		Node_t* nodes = reinterpret_cast<Node_t*>(array_ptr);
		for (uint16_t i = 0; i < size; i++)
		{
			CConVar* pConVar = nodes[i].pConVar;
			if (pConVar && (pConVar->nFlags & FCVAR_HIDDEN))
			{
				pConVar->nFlags &= ~FCVAR_HIDDEN;
			}
		}
	}
};
