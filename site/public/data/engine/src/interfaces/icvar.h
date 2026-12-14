#pragma once

// ICVar.h — Fatality-style Source2 cvar interface (VEngineCvar007, vstdlib.dll).
// Mirrors fatality sdk/interfaces/ICVar.h: FindVar returns ConVar*, and
// ConsoleColorPrintf is vtable index 25.
#include "../../../include_cheat.h"
#include "ConVar.h"
#include "../datatypes/color.h"

class IAppSystem2
{
public:
	virtual void func0() = 0;
	virtual void func1() = 0;
	virtual void func2() = 0;
	virtual void func3() = 0;
	virtual void func4() = 0;
	virtual void func5() = 0;
	virtual void func6() = 0;
	virtual void func7() = 0;
	virtual void func8() = 0;
	virtual void func9() = 0;
};

struct CVarDLLIdentifier_t;

class ICVar : public IAppSystem2
{
public:
	virtual void                 func10() = 0;
	virtual void                 RegisterConCommand(ConVar* pCommandBase) = 0;
	virtual void                 UnregisterConCommand(ConVar* pCommandBase) = 0;
	virtual void                 func13() = 0;
	virtual ConVar*              FindVar(const char* var_name) = 0;

	// vtable index 25 — ConsoleColorPrintf(const Color&, const char*, ...)
	template <typename... Values>
	void ConsoleColorPrintf(const Color_t& color, const char* fmt, Values... parameters)
	{
		using fn_t = void(__thiscall*)(void*, const Color_t&, const char*, ...);
		const auto fn = (reinterpret_cast<fn_t*>(*reinterpret_cast<void***>(this)))[25];
		fn(this, color, fmt, parameters...);
	}
};
