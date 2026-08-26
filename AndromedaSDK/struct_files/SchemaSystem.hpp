#pragma once

#include <cstdint>

struct SchemaClassInfoData_t;
struct SchemaClassFieldData_t;
struct SchemaBaseClassInfoData_t;
struct CSchemaType;
class CSchemaSystemTypeScope;

struct CUtlMemoryPoolBase
{
	int32_t m_nBlockSize;
	int32_t m_nBlocksPerPage;
	int32_t m_nGrowMode;
	int32_t m_nBlocksAllocated;
	int32_t m_nPeakBlocksAllocated;
	int32_t m_nAlignment;
	int32_t m_nNumPages;
	uint8_t m_pad[68];
};

template <typename T, int BucketCount = 256>
struct CUtlTSHash
{
	CUtlMemoryPoolBase m_EntryPool; // 0x00

	struct HashBucket_t
	{
		void* m_pLock;     // 0x00
		void* m_pad;       // 0x08
		void* m_pHead;     // 0x10
	} m_Buckets[BucketCount]; // 0x60

	bool m_bDirty;             // 0x1860
	uint8_t m_pad2[15];        // 0x1861
};

struct SchemaClassFieldData_t
{
	const char* m_pszName;            // 0x00
	CSchemaType* m_pSchemaType;       // 0x08
	int32_t m_nOffset;                // 0x10
	int32_t m_nMetadataCount;         // 0x14
	void* m_pMetadata;                // 0x18
};

struct SchemaBaseClassInfoData_t
{
	int32_t m_nOffset;                // 0x00
	SchemaClassInfoData_t* m_pClass;  // 0x08
};

struct SchemaClassInfoData_t
{
	void* m_pVTable;                            // 0x00
	const char* m_pszName;                      // 0x08
	const char* m_pszModuleName;                // 0x10
	CSchemaType* m_pSchemaType;                 // 0x18
	int32_t m_nSize;                            // 0x20
	int16_t m_nFieldCount;                      // 0x24
	int16_t m_nStaticFieldCount;                // 0x26
	uint8_t m_nMetadataCount;                   // 0x28
	uint8_t m_nBaseClassesCount;                // 0x29
	int16_t m_nDerivationLevel;                 // 0x2A
	int16_t m_nInheritanceDepth;                // 0x2C
	int16_t m_pad0;                             // 0x2E
	SchemaClassFieldData_t* m_pFields;          // 0x30
	SchemaBaseClassInfoData_t* m_pBaseClasses;  // 0x38
	void* m_pMetadata;                          // 0x40
	void* m_pStaticFields;                      // 0x48
	CSchemaSystemTypeScope* m_pSchemaTypeScope; // 0x50
	CSchemaType* m_pSchemaType2;                // 0x58
	uint32_t m_nFlags;                          // 0x60
	int32_t m_pad1;                             // 0x64
	void* m_pfnCallback;                        // 0x68
};

struct CSchemaType
{
	void* m_pVTable;                            // 0x00
	const char* m_pszName;                      // 0x08
	CSchemaSystemTypeScope* m_pTypeScope;       // 0x10
	uint8_t m_nTypeCategory;                    // 0x18
	uint8_t m_nETypeCategory;                   // 0x19
	uint8_t m_pad0[6];                          // 0x1A
};

class CSchemaSystemTypeScope
{
public:
	void* m_pVTable;                            // 0x00
	char m_szName[256];                         // 0x08
	void* m_pSchemaSystem;                      // 0x108
	uint8_t m_pad0;                             // 0x110
	uint8_t m_pad1[7];                          // 0x111
	uint8_t m_pad2[560];                        // 0x118
	uint8_t m_pad3;                             // 0x348
	uint8_t m_pad4[7];                          // 0x349
	uint8_t m_pad5[528];                        // 0x350
	CUtlTSHash<SchemaClassInfoData_t*> m_ClassMap; // 0x560
	CUtlTSHash<void*> m_EnumMap;                // 0x1DD0

	SchemaClassInfoData_t* FindDeclaredClass(const char* name)
	{
		void** vtable = *reinterpret_cast<void***>(this);
		using FindDeclaredClass_t = SchemaClassInfoData_t*(__fastcall*)(CSchemaSystemTypeScope*, const char*);
		auto FindDeclaredClass_fn = reinterpret_cast<FindDeclaredClass_t>(vtable[25]);
		return FindDeclaredClass_fn(this, name);
	}

	const char* GetName()
	{
		void** vtable = *reinterpret_cast<void***>(this);
		using GetName_t = const char*(__fastcall*)(CSchemaSystemTypeScope*);
		auto GetName_fn = reinterpret_cast<GetName_t>(vtable[28]);
		return GetName_fn(this);
	}
};

class ISchemaSystem
{
public:
	CSchemaSystemTypeScope* FindTypeScopeForModule(const char* name)
	{
		void** vtable = *reinterpret_cast<void***>(this);
		using FindTypeScopeForModule_t = CSchemaSystemTypeScope*(__fastcall*)(ISchemaSystem*, const char*, void*);
		auto FindTypeScopeForModule_fn = reinterpret_cast<FindTypeScopeForModule_t>(vtable[13]);
		return FindTypeScopeForModule_fn(this, name, nullptr);
	}
};