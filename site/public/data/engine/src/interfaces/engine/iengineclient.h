#pragma once

// used: CallVFunc
#include "../../../../include_cheat.h"
#include "../../../others/utilities/memory.h"

// Valores provados no decomp de client.dll (CSource2Client::FrameStageNotify):
//   tools\exploit\decomp\client.dll_13342.c:2364209 sub_180B6D530 (switch(a2)).
//   O profiler abre o escopo "FrameNetUpdate" no case 5 e o fecha no case 8;
//   abre "FramePostDataUpdate" no case 6 e fecha no case 7 (aninhado em 5..8).
//   => 5=NET_UPDATE_START, 6=POSTDATAUPDATE_START, 7=POSTDATAUPDATE_END,
//      8=NET_UPDATE_END. Antes disto o enum estava deslocado 1 pra baixo.
enum EClientFrameStage : int
{
	FRAME_UNDEFINED = -1,
	FRAME_START = 0,
	FRAME_NET_UPDATE_START = 5,                    // case 5  (provado)
	FRAME_NET_UPDATE_POSTDATAUPDATE_START = 6,     // case 6  (provado)
	FRAME_NET_UPDATE_POSTDATAUPDATE_END = 7,       // case 7  (provado)
	FRAME_NET_UPDATE_END = 8,                      // case 8  (provado)
	// [FALTA-PATTERN] FSN-RENDER-START — case 9 por continuidade, NAO provado:
	// so chama C_BaseEntity::SetInterpolationPhase(1, curtime) e nao ha string
	// de escopo "FrameRender" no decomp. Nao inventar outro numero.
	FRAME_RENDER_START = 9,
	FRAME_RENDER_END = 10,                         // case 10 (fila "Client Restore Server State") [FALTA-PATTERN] FSN-RENDER-END
	FRAME_NET_FULL_FRAME_UPDATE_ON_REMOVE = 11     // case nao existe no switch (default = no-op)
};

// player_info_t and IEngineClient — guarded for coexistence with game_interfaces.hpp
#ifndef PLAYER_INFO_T_DEFINED
#define PLAYER_INFO_T_DEFINED
struct player_info_t
{
	std::uint64_t xuid = 0;
	char name[128] = {};
	int64_t steamID64 = 0;
	std::uint32_t friendsID = 0;
	char friendsName[128] = {};
	bool fakeplayer = false;
	bool isHLTV = false;
	std::uint32_t customFiles[4] = {};
	int8_t filesDownLoaded = 0;
};
#endif // PLAYER_INFO_T_DEFINED

#ifndef IENGINECLIENT_DEFINED
#define IENGINECLIENT_DEFINED
class IEngineClient
{
public:
	int GetMaxClients()
	{
		return MEM::CallVFunc<int, 34U>(this);
	}

	bool IsInGame()
	{
		return MEM::CallVFunc<bool, 35U>(this);
	}

	bool IsConnected()
	{
		return MEM::CallVFunc<bool, 36U>(this);
	}

	// return CBaseHandle index
	int GetLocalPlayer()
	{
		int nIndex = -1;
		MEM::CallVFunc<void, 49U>(this, std::ref(nIndex), 0);
		return nIndex + 1;
	}

	void GetViewAngles(void* ang)
	{
		MEM::CallVFunc<void, 18U>(this, ang);
	}

	// Overload for QAngle — adapter passes QAngle directly
	void GetViewAngles(struct QAngle_t& ang)
	{
		MEM::CallVFunc<void, 18U>(this, &ang);
	}

	void SetViewAngles(const void* ang)
	{
		MEM::CallVFunc<void, 19U>(this, ang);
	}

	void SetViewAngles(const struct QAngle_t& ang)
	{
		MEM::CallVFunc<void, 19U>(this, &ang);
	}

	bool GetPlayerInfo(int iSlot, player_info_t* pInfo)
	{
		return MEM::CallVFunc<bool, 56U>(this, iSlot, pInfo);
	}

	int GetPlayerForUserID(int nUserID)
	{
		return MEM::CallVFunc<int, 55U>(this, nUserID);
	}

	void ClientCmd(const char* szCommandString)
	{
		MEM::CallVFunc<void, 114U>(this, szCommandString);
	}

	void ClientCmd_Unrestricted(const char* szCommandString)
	{
		MEM::CallVFunc<void, 114U>(this, szCommandString);
	}

	[[nodiscard]] const char* GetLevelName()
	{
		return MEM::CallVFunc<const char*, 56U>(this);
	}

	[[nodiscard]] const char* GetLevelNameShort()
	{
		return MEM::CallVFunc<const char*, 57U>(this);
	}

	[[nodiscard]] const char* GetProductVersionString()
	{
		return MEM::CallVFunc<const char*, 84U>(this);
	}
};
#endif // IENGINECLIENT_DEFINED
