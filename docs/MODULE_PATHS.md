# Game binaries and reference sources

## CS2 (current build)

Steam root:

`C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive`

Game-specific modules:

- `game\csgo\bin\win64\client.dll`
- `game\csgo\bin\win64\server.dll`

Shared Source 2 modules:

- `game\bin\win64\engine2.dll`
- `game\bin\win64\tier0.dll`
- `game\bin\win64\scenesystem.dll`
- `game\bin\win64\rendersystemdx11.dll`
- `game\bin\win64\materialsystem2.dll`
- `game\bin\win64\particles.dll`
- `game\bin\win64\animationsystem.dll`
- `game\bin\win64\panorama.dll`
- `game\bin\win64\schemasystem.dll`
- `game\bin\win64\resourcesystem.dll`
- `game\bin\win64\soundsystem.dll`
- `game\bin\win64\inputsystem.dll`
- `game\bin\win64\networksystem.dll`

Open IDA databases from these current binaries. Do not validate CS2 patterns
against an older IDB copied from another build.

## CS:GO legacy

Steam root:

`D:\SteamLibrary\steamapps\common\csgo legacy`

Main binaries:

- `csgo.exe`
- `csgo\bin\client.dll`
- `csgo\bin\server.dll`
- `bin\engine.dll`
- `bin\tier0.dll`
- `bin\materialsystem.dll`
- `bin\vstdlib.dll`

CS:GO signatures, vtables and feature names are comparison references only.
They are not valid CS2 patterns.

## Reference repositories

- `D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-dumper`
  - Public offset/signature extraction patterns and output conventions.
- `D:\projetos\abandonados\cheats\CHEATS\RAGE\GameTracking-CS2`
  - Current strings, schemas, metadata and tracked Valve resources.
- `D:\projetos\abandonados\cheats\CHEATS\RAGE\sources\CSGO\fatality-source-fixed`
  - CS:GO feature/signature/vtable comparison source.
- `D:\projetos\abandonados\cheats\CHEATS\RAGE\sources\CS2\velocity-fixed-main`
  - CS2 feature implementation reference. Its patterns are not imported into
    the canonical pattern database.

## Pattern validation rule

1. Scan the live CS2 process.
2. Require every canonical pattern to resolve.
3. For REL32/RIPREL patterns, count unique resolved targets rather than raw
   call/load sites.
4. Treat multiple distinct targets as ambiguous.
5. Verify not-found or semantically suspicious matches in the current IDA IDB.
