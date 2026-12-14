#pragma once

// ConVar.h — Fatality-style Source2 ConVar wrapper (vfuncs on the cvar object).
// Mirrors fatality sdk/ConVar.h, adapted to the project's vmt helper.
#include "../../../include_cheat.h"
#include "../../others/vfunc/vfunc.hpp"

union convar_value_t
{
	char* string{};
	float value;
	int   n_val;
};

class ConVar
{
public:
	static inline bool cl_lagcompensation = true;
	static inline bool cl_predict = true;

	// vfunc 5
	const char* get_name() const { return vmt::call_virtual<const char*>(const_cast<ConVar*>(this), 5); }
	// vfunc 12
	float get_float() const { return vmt::call_virtual<float>(const_cast<ConVar*>(this), 12); }
	// vfunc 13
	int get_int() const { return vmt::call_virtual<int>(const_cast<ConVar*>(this), 13); }
	// vfunc 14
	void set_value_internal_string(const char* value) { vmt::call_virtual<void>(this, 14, value); orig_value.string = const_cast<char*>(value); }
	// vfunc 15
	void set_value_internal_float(float value) { vmt::call_virtual<void>(this, 15, value); orig_value.value = value; }
	// vfunc 16
	void set_value_internal_int(int value) { vmt::call_virtual<void>(this, 16, value); orig_value.n_val = value; }

	bool get_bool() { return !!get_int(); }

	// convar fields (inline offsets as in fatality)
	char* name{};
	char* help_string{};
	int32_t flags{};
	convar_value_t value{};
	convar_value_t orig_value{};

	void set_string(const char* v) { set_value_internal_string(v); value.string = const_cast<char*>(v); }
	void set_float(float v) { set_value_internal_float(v); value.value = v; }
	void set_int(int v) { set_value_internal_int(v); value.n_val = v; }

	void unlock() { flags &= ~FCVAR_CHEAT; }
	void unarchive() { flags &= ~FCVAR_ARCHIVE; }
};