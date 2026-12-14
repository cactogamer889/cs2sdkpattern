#pragma once

#include <cstddef> // offsetof (asserts de layout abaixo)

// used: QAngle_t
#include "qangle.h"
// used: MEM_PAD
#include "../../others/utilities/memory.h"
#include "../../../core/utils/common.h"   // CLIENT_DLL / CS_XOR
// used: memalloc
#include "../../core/interfaces.h"
#include "../interfaces/imemalloc.h"

// @source: server.dll
enum ECommandButtons : std::uint64_t
{
	IN_ATTACK = 1 << 0,
	IN_JUMP = 1 << 1,
	IN_DUCK = 1 << 2,
	IN_FORWARD = 1 << 3,
	IN_BACK = 1 << 4,
	IN_USE = 1 << 5,
	IN_LEFT = 1 << 7,
	IN_RIGHT = 1 << 8,
	IN_MOVELEFT = 1 << 9,
	IN_MOVERIGHT = 1 << 10,
	IN_SECOND_ATTACK = 1 << 11,
	IN_RELOAD = 1 << 13,
	IN_SPEED = 1 << 16,
	IN_JOYAUTOSPRINT = 1 << 17,
	IN_SHOWSCORES = 1ULL << 33,
	IN_ZOOM = 1ULL << 34,
	IN_LOOKATWEAPON = 1ULL << 35,

	// Aliases used by Lua adapter
	IN_ATTACK2 = IN_SECOND_ATTACK,
	IN_SCORE = IN_SHOWSCORES
};

// compiled protobuf messages and looked at what bits are used in them
enum ESubtickMoveStepBits : std::uint32_t
{
	MOVESTEP_BITS_BUTTON = 0x1U,
	MOVESTEP_BITS_PRESSED = 0x2U,
	MOVESTEP_BITS_WHEN = 0x4U,
	MOVESTEP_BITS_ANALOG_FORWARD_DELTA = 0x8U,
	MOVESTEP_BITS_ANALOG_LEFT_DELTA = 0x10U
};

enum EInputHistoryBits : std::uint32_t
{
	INPUT_HISTORY_BITS_VIEWANGLES = 0x1U, // seems fine
	INPUT_HISTORY_BITS_SHOOTPOSITION = 0x20U, // FIXED . ,
	INPUT_HISTORY_BITS_TARGETHEADPOSITIONCHECK = 0x4U, // dont care
	INPUT_HISTORY_BITS_TARGETABSPOSITIONCHECK = 0x8U, //dont care
	INPUT_HISTORY_BITS_TARGETANGCHECK = 0x10U, // dont care
	INPUT_HISTORY_BITS_CL_INTERP = 0x10U, // Fixed.
	INPUT_HISTORY_BITS_SV_INTERP0 = 0x4U, // Fixed.
	INPUT_HISTORY_BITS_SV_INTERP1 = 0x8U, // fixed.
	INPUT_HISTORY_BITS_PLAYER_INTERP = 0x10U, // fixed.
	INPUT_HISTORY_BITS_RENDERTICKCOUNT = 0x200U, // correct.
	INPUT_HISTORY_BITS_RENDERTICKFRACTION = 0x400U, // dont care
	INPUT_HISTORY_BITS_PLAYERTICKCOUNT = 0x800U, // correct
	INPUT_HISTORY_BITS_PLAYERTICKFRACTION = 0x1000U, // dont care
	INPUT_HISTORY_BITS_FRAMENUMBER = 0x2000U, // dont care
	INPUT_HISTORY_BITS_TARGETENTINDEX = 0x4000U // correct.
};

enum EButtonStatePBBits : uint32_t
{
	BUTTON_STATE_PB_BITS_BUTTONSTATE1 = 0x1U,
	BUTTON_STATE_PB_BITS_BUTTONSTATE2 = 0x2U,
	BUTTON_STATE_PB_BITS_BUTTONSTATE3 = 0x4U
};

enum EBaseCmdBits : std::uint32_t
{
	// Máscaras do usercmd.pb.h GERADO (client atual) = verdade:
	// move_crc 1, buttons 2, viewangles 4, exec_notes 8, legacy 10, tick 20,
	// forwardmove 40, leftmove 80, upmove 100, impulse 200, weapon 400,
	// seed 800, mousedx 1000, mousedy 2000, prediction 4000,
	// consumed 8000, cmd_flags 10000, pawn 20000.
	// (LEERWARE enum antigo estava deslocado -1 daqui do CLIENT_TICK p/ frente
	//  — proto deles não tinha exec_notes com presence bit.)
	BASE_BITS_MOVE_CRC = 0x1U,
	BASE_BITS_BUTTONPB = 0x2U,
	BASE_BITS_VIEWANGLES = 0x4U,
	BASE_BITS_EXEC_NOTES = 0x8U,
	BASE_BITS_COMMAND_NUMBER = 0x10U,
	BASE_BITS_CLIENT_TICK = 0x20U,
	BASE_BITS_FORWARDMOVE = 0x40U,
	BASE_BITS_LEFTMOVE = 0x80U,
	BASE_BITS_UPMOVE = 0x100U,
	BASE_BITS_IMPULSE = 0x200U,
	BASE_BITS_WEAPON_SELECT = 0x400U,
	BASE_BITS_RANDOM_SEED = 0x800U,
	BASE_BITS_MOUSEDX = 0x1000U,
	BASE_BITS_MOUSEDY = 0x2000U,
	BASE_BITS_PREDICTION = 0x4000U,
	BASE_BITS_CONSUMED_SERVER_ANGLE = 0x8000U,
	BASE_BITS_CMD_FLAGS = 0x10000U,
	BASE_BITS_ENTITY_HANDLE = 0x20000U
};

enum ECSGOUserCmdBits : std::uint32_t
{
	CSGOUSERCMD_BITS_BASECMD = 0x1U,
	CSGOUSERCMD_BITS_LEFTHAND = 0x2U,
	CSGOUSERCMD_BITS_ATTACK3START = 0x4U,
	CSGOUSERCMD_BITS_ATTACK1START = 0x8U,
	CSGOUSERCMD_BITS_ATTACK2START = 0x10U
};

#include "../protobuf/repeated_ptr_field.hpp"   // RepeatedPtrField_t unico (SIG-based)
// [ponytail] Mirrors PB: nomes com sufixo PBm para nao colidir com os .pb.h gerados.

class CBasePB
{
private:
	void* VTable; // 0x0 VTABLE
public:
	std::uint64_t nCachedBits; // 0x8
	std::uint32_t nHasBits; // 0x10  (has_bits_offset=16 no dump vivo)

	void SetBits(std::uint64_t nBits)
	{
		// @note: you don't need to check if the bits are already set as bitwise OR will not change the value if the bit is already set
		nCachedBits |= nBits;
	}
};

static_assert(sizeof(CBasePB) == 0x18);
static_assert(offsetof(CBasePB, nCachedBits) == 0x8);
static_assert(offsetof(CBasePB, nHasBits) == 0x10);

class CMsgQAnglePB : public CBasePB
{
public:
	QAngle_t angValue; // 0x18
};

static_assert(sizeof(CMsgQAnglePB) == 0x28);

class CMsgVectorPB : public CBasePB
{
public:
	Vector4D_t vecValue; // 0x18
};

static_assert(sizeof(CMsgVectorPB) == 0x28);

class CCSGOInterpolationInfoPBm : public CBasePB
{
public:
	float flFraction; // 0x18
	int nSrcTick; // 0x1C
	int nDstTick; // 0x20
};

static_assert(sizeof(CCSGOInterpolationInfoPBm) == 0x28);

class CCSGOInterpolationInfoPB_CL : public CBasePB
{
public:
	float flFraction; // 0x18
};

static_assert(sizeof(CCSGOInterpolationInfoPB_CL) == 0x20);

class CCSGOInputHistoryEntryPBm : public CBasePB
{
public:
	class CMsgQAnglePB* pViewAngles; //0x0018
	class CCSGOInterpolationInfoPB_CL* cl_interp; //0x0020
	class CCSGOInterpolationInfoPBm* sv_interp0; //0x0028
	class CCSGOInterpolationInfoPBm* sv_interp1; //0x0030
	class CCSGOInterpolationInfoPBm* player_interp; //0x0038
	class CMsgVectorPB* pShootPosition; //0x0040
	class CMsgVectorPB* pTargetHeadPositionCheck; //0x0048
	class CMsgVectorPB* pTargetAbsPositionCheck; //0x0050
	class CMsgQAnglePB* pTargetAngPositionCheck; //0x0058
	int32_t nRenderTickCount; //0x0060
	float flRenderTickFraction; //0x0064
	int32_t nPlayerTickCount; //0x0068
	float flPlayerTickFraction; //0x006C
	int32_t nFrameNumber; //0x0070
	int32_t nTargetEntIndex; //0x0074

	CMsgQAnglePB* CreateQAngle()
	{
		using fOriginal = CMsgQAnglePB*(CS_FASTCALL*)(void*);
		auto oOriginal = reinterpret_cast<fOriginal>(MEM::FindPattern(CLIENT_DLL, CS_XOR("48 89 5C 24 10 57 48 83 EC 20 33 DB 48 8B F9 48 85 C9 75 2D B9 28 00 00 00 E8 82 FE 56 00 48 85 C0 74 10")));
		return oOriginal(nullptr);
	}

	CMsgVectorPB* CreateVector()
	{
		using fOriginal = CMsgVectorPB*(CS_FASTCALL*)(void*);
		auto oOriginal = reinterpret_cast<fOriginal>(MEM::FindPattern(CLIENT_DLL, CS_XOR("48 89 5C 24 10 57 48 83 EC 20 33 DB 48 8B F9 48 85 C9 75 2D B9 28 00 00 00 E8 C2 F4 56 00 48 85 C0 74 10")));
		return oOriginal(nullptr);
	}

	CCSGOInterpolationInfoPB_CL* CreateInterpCL()
	{
		using fOriginal = CCSGOInterpolationInfoPB_CL*(CS_FASTCALL*)(void*);
		auto oOriginal = reinterpret_cast<fOriginal>(MEM::FindPattern(CLIENT_DLL, CS_XOR("48 89 5C 24 10 57 48 83 EC 20 33 DB 48 8B F9 48 85 C9 75 2D B9 20 00 00 00 E8 82 3B 45 00 48 85 C0 74 10")));
		return oOriginal(nullptr);
	}

	CCSGOInterpolationInfoPBm* CreateInterp()
	{
		using fOriginal = CCSGOInterpolationInfoPBm*(CS_FASTCALL*)(void*);
		auto oOriginal = reinterpret_cast<fOriginal>(MEM::FindPattern(CLIENT_DLL, CS_XOR("48 89 5C 24 10 57 48 83 EC 20 33 DB 48 8B F9 48 85 C9 75 2D B9 28 00 00 00 E8 F2 3B 45 00 48 85 C0 74 10")));
		return oOriginal(nullptr);
	}
};

static_assert(sizeof(CCSGOInputHistoryEntryPBm) == 0x78);

struct CInButtonStatePB_L : CBasePB
{
	std::uint64_t nValue;
	std::uint64_t nValueChanged;
	std::uint64_t nValueScroll;
};

static_assert(sizeof(CInButtonStatePB_L) == 0x30);

struct CSubtickMoveStep_L : CBasePB
{
public:
	std::uint64_t nButton;             // 0x18
	bool bPressed;                     // 0x20
	float flWhen;                      // 0x24
	float flAnalogForwardDelta;        // 0x28
	float flAnalogLeftDelta;           // 0x2C
	float flPitchDelta;                // 0x30
	float flYawDelta;                  // 0x34
};

static_assert(sizeof(CSubtickMoveStep_L) == 0x38);
static_assert(offsetof(CSubtickMoveStep_L, flPitchDelta) == 0x30);
static_assert(offsetof(CSubtickMoveStep_L, flYawDelta) == 0x34);

class CBaseUserCmdExecutionNotes_L;

class CBaseUserCmdPB_L : public CBasePB
{
public:
	// Ordem/offsets = dump RE (ferramenta do client atual) + live BASECMD:
	// buttons_pb em 0x38 e viewangles em 0x40 (o dump antigo "viewangles 0x38"
	// lia o ptr de buttons como QAngle — e fwd "0x40" na verdade era os bytes
	// baixos do ptr de viewangles = o -8.2e11 histórico).
	//   subtick 0x18 | move_crc 0x30 | buttons_pb 0x38 | viewangles 0x40
	//   execution_notes 0x48 | legacy 0x50 | tick 0x54 | forwardmove 0x58
	//   leftmove 0x5C | upmove 0x60 | impulse 0x64 | weaponselect 0x68 | seed 0x6C
	//   mdx 0x70 | mdy 0x74 | pawn 0x78 | consumed 0x7C | flags 0x80
	//   prediction_offset_ticks_x256 0x84
	RepeatedPtrField_t<CSubtickMoveStep_L> subtickMovesField; // 0x18
	std::string* strMoveCrc;                                // 0x30
	CInButtonStatePB_L* pInButtonState;                       // 0x38
	CMsgQAnglePB* pViewAngles;                                // 0x40
	CBaseUserCmdExecutionNotes_L* pExecutionNotes;            // 0x48
	std::int32_t nLegacyCommandNumber;                      // 0x50
	std::int32_t nClientTick;                               // 0x54
	float flForwardMove;                                    // 0x58
	float flSideMove;                                       // 0x5C
	float flUpMove;                                         // 0x60
	std::int32_t nImpulse;                                  // 0x64
	std::int32_t nWeaponSelect;                             // 0x68
	std::int32_t nRandomSeed;                               // 0x6C
	std::int32_t nMousedX;                                  // 0x70
	std::int32_t nMousedY;                                  // 0x74
	std::uint32_t nPawnEntityHandle;                        // 0x78
	std::uint32_t nConsumedServerAngleChanges;              // 0x7C
	std::int32_t nCmdFlags;                                 // 0x80
	std::uint32_t nPredictionOffsetTicksX256;               // 0x84

	CSubtickMoveStep_L* AddSubtickMove()
	{
		using fn_add_subtick_move_step = CSubtickMoveStep_L* (__fastcall*)(void*);
		static fn_add_subtick_move_step fn_create_new_subtick_move_step = reinterpret_cast<fn_add_subtick_move_step>(MEM::GetAbsoluteAddress(MEM::FindPattern(CLIENT_DLL, CS_XOR("E8 ? ? ? ? 48 8B D0 48 8D 4F 18 E8 ? ? ? ? 48 8B D0")), 0x1));

		if (subtickMovesField.pRep && subtickMovesField.nCurrentSize < subtickMovesField.pRep->nAllocatedSize)
			return subtickMovesField.pRep->tElements[subtickMovesField.nCurrentSize++];

		CSubtickMoveStep_L* subtick = fn_create_new_subtick_move_step(nullptr);
		subtickMovesField.add(subtick);

		return subtick;
	}

	void WriteButtonEvent(std::uint64_t button, bool pressed, float when) noexcept
	{
		auto subtick = this->AddSubtickMove();
		subtick->nButton = button;
		subtick->bPressed = pressed;
		subtick->flWhen = when;
		subtick->SetBits(ESubtickMoveStepBits::MOVESTEP_BITS_BUTTON);
		subtick->SetBits(ESubtickMoveStepBits::MOVESTEP_BITS_PRESSED);
		subtick->SetBits(ESubtickMoveStepBits::MOVESTEP_BITS_WHEN);
	}

	void RemoveButtonEvent(std::uint64_t button) noexcept
	{
		if (subtickMovesField.pRep)
		{
			for (int i{}; i < subtickMovesField.nCurrentSize; i++)
				if (auto step_move = subtickMovesField[i]; step_move && step_move->nButton == button)
					step_move->nButton = 0;
		}
	}

	void PressButton(std::uint64_t button) noexcept
	{
		float frac = I::GlobalVars->tick_fraction1;
		this->WriteButtonEvent(button, true, frac);
		this->WriteButtonEvent(button, false, frac + 0.001f);
	}

	int CalculateCmdCRCSize()
	{
		return MEM::CallVFunc<int, 7U>(this);
	}
};

static_assert(sizeof(CBaseUserCmdPB_L) == 0x88);
static_assert(offsetof(CBaseUserCmdPB_L, pInButtonState) == 0x38);
static_assert(offsetof(CBaseUserCmdPB_L, pViewAngles) == 0x40);
static_assert(offsetof(CBaseUserCmdPB_L, pExecutionNotes) == 0x48);
static_assert(offsetof(CBaseUserCmdPB_L, flForwardMove) == 0x58);
static_assert(offsetof(CBaseUserCmdPB_L, flSideMove) == 0x5C);
static_assert(offsetof(CBaseUserCmdPB_L, flUpMove) == 0x60);
static_assert(offsetof(CBaseUserCmdPB_L, nMousedX) == 0x70);
static_assert(offsetof(CBaseUserCmdPB_L, nMousedY) == 0x74);
static_assert(offsetof(CBaseUserCmdPB_L, nPawnEntityHandle) == 0x78);
static_assert(offsetof(CBaseUserCmdPB_L, nPredictionOffsetTicksX256) == 0x84);

class CCSGOUserCmdPB
{
public:
	std::uint32_t nHasBits;
	std::uint64_t nCachedSize;
	RepeatedPtrField_t<CCSGOInputHistoryEntryPBm> inputHistoryField;
	CBaseUserCmdPB_L* pBaseCmd;
	bool bLeftHandDesired;
	std::int32_t nAttack3StartHistoryIndex;
	std::int32_t nAttack1StartHistoryIndex;
	std::int32_t nAttack2StartHistoryIndex;

	// @note: this function is used to check if the bits are set and set them if they are not
	void CheckAndSetBits(std::uint32_t nBits)
	{
		if (!(nHasBits & nBits))
			nHasBits |= nBits;
	}
};
static_assert(sizeof(CCSGOUserCmdPB) == 0x40);

struct CInButtonState
{
public:
	MEM_PAD(0x8); // 0x0 VTABLE
	std::uint64_t nValue; // 0x8
	std::uint64_t nValueChanged; // 0x10
	std::uint64_t nValueScroll; // 0x18
};
static_assert(sizeof(CInButtonState) == 0x20);

class CUserCmd
{
private:
	void* VTable;

public:
	MEM_PAD(0x10); // TODO: find out what this is, added 14.08.2024
	CCSGOUserCmdPB csgoUserCmd; // 0x18
	CInButtonState nButtons; // 0x58
	MEM_PAD(0x10);
	bool bHasBeenPredicted;
	MEM_PAD(0xF);

	CCSGOInputHistoryEntryPBm* GetInputHistoryEntry(int nIndex)
	{
		if (nIndex >= csgoUserCmd.inputHistoryField.pRep->nAllocatedSize || nIndex >= csgoUserCmd.inputHistoryField.nCurrentSize)
			return nullptr;

		return csgoUserCmd.inputHistoryField.pRep->tElements[nIndex];
	}

	CCSGOInputHistoryEntryPBm* AddInputHistoryEntry()
	{
		using fOriginal = CCSGOInputHistoryEntryPBm*(CS_FASTCALL*)(void*);
		auto oOriginal = reinterpret_cast<fOriginal>(MEM::FindPattern(CLIENT_DLL, CS_XOR("48 89 5C 24 18 55 57 41 56 48 8D 6C 24 C9 48 81 EC B0 00 00 00 8B 01 48 8B F9 81 4A 10 00 02 00 00")));
		return oOriginal(nullptr);
	}

	void ClearInputHistory()
	{
		for (int i = 0; i < csgoUserCmd.inputHistoryField.pRep->nAllocatedSize; i++)
		{
			I::MemAlloc->Free(csgoUserCmd.inputHistoryField.pRep->tElements[i]);
			csgoUserCmd.inputHistoryField.pRep->tElements[i] = nullptr;
		}
		csgoUserCmd.inputHistoryField.nCurrentSize = 0;
		csgoUserCmd.inputHistoryField.nTotalSize = 0;
		csgoUserCmd.inputHistoryField.pRep->nAllocatedSize = 0;
	}

	void SetSubTickAngle(const QAngle_t& angView)
	{
		for (int i = 0; i < this->csgoUserCmd.inputHistoryField.pRep->nAllocatedSize; i++)
		{
			CCSGOInputHistoryEntryPBm* pInputEntry = this->GetInputHistoryEntry(i);
			if (!pInputEntry || !pInputEntry->pViewAngles)
				continue;

			pInputEntry->pViewAngles->angValue = angView;
			pInputEntry->SetBits(EInputHistoryBits::INPUT_HISTORY_BITS_VIEWANGLES);
		}
	}
};
static_assert(sizeof(CUserCmd) == 0x98);
