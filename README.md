<p align="center">
  <a href="assets/PSVita_Screen.png"><img src="assets/PSVita_Screen.png" alt="FANTASIAN Neo Dimension artwork shown on a PlayStation Vita" width="900"></a>
</p>

<h1 align="center">FANTASIAN Neo Dimension for PS Vita</h1>

<p align="center"><em>The Father of FINAL FANTASY, Hironobu Sakaguchi, and renowned composer Nobuo Uematsu return to deliver an original RPG story. Now being brought to PlayStation Vita.</em></p>

<p align="center"><em>An unofficial Unity backport by <strong>Wolff's Room</strong></em></p>

<p align="center">
  <a href="https://wolffsroom.store/FantasianND-Vita/">Website and Web Patcher</a> ·
  <a href="https://wolffsroom.github.io/WolffsRoomSite/">Wolff's Room</a> ·
  <a href="https://github.com/WolffsRoom/FantasianND-Vita/releases">Releases</a> ·
  <a href="https://github.com/WolffsRoom/FantasianND-Vita/issues">Report a bug</a> ·
  <a href="https://store.steampowered.com/app/2844850/">Original game on Steam</a>
</p>

<div align="center">
  <a href="https://github.com/WolffsRoom/FantasianND-Vita/releases"><img src="https://img.shields.io/github/v/release/WolffsRoom/FantasianND-Vita?include_prereleases&style=for-the-badge&color=brightgreen&logo=github" alt="Latest release"></a>
  <a href="https://github.com/WolffsRoom/FantasianND-Vita/releases"><img src="https://img.shields.io/github/downloads/WolffsRoom/FantasianND-Vita/total?style=for-the-badge&color=blue&logo=github" alt="Downloads"></a>
  <img src="https://img.shields.io/badge/VPK-COMING%20SOON-ffc107?style=for-the-badge" alt="VPK coming soon">
  <br>
  <img src="https://img.shields.io/badge/SOURCE-PC%2FSTEAM-004aa5?style=for-the-badge&logo=steam&logoColor=white" alt="Source: PC Steam">
  <img src="https://img.shields.io/badge/PLATFORM-PS%20VITA-003791?style=for-the-badge&logo=playstation&logoColor=white" alt="Platform: PS Vita">
  <img src="https://img.shields.io/badge/ENGINE-UNITY%202018.2.19f1-222222?style=for-the-badge&logo=unity&logoColor=white" alt="Engine: Unity 2018.2.19f1">


### Support this and others projects

_If you enjoy my work, consider supporting the development!_

[<img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" height="48">](https://www.buymeacoffee.com/5rsrt7j4z8f)

</div>

## Announcement Teaser

<p align="center">
  <a href="https://www.youtube.com/watch?v=ujvrI9PevsQ"><img src="assets/Teaser-Thumbnail.jpg" width="85%" alt="FANTASIAN Neo Dimension for PS Vita (Unofficial Fan Port) - Announcement Teaser"></a>
  <br><br>
  <a href="https://www.youtube.com/watch?v=ujvrI9PevsQ"><img src="https://img.shields.io/badge/YouTube-Watch%20Announcement%20Teaser-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Watch the announcement teaser on YouTube"></a>
</p>

## Contents

[Teaser](#announcement-teaser) · [About](#about-the-project) · [Screenshots](#screenshots) · [Controls](#controls) · [Languages](#languages) · [Vita adaptations](#vita-adaptations) · [Website and patcher](#website-and-patcher) · [Installation](#installation) · [Reporting a bug](#reporting-a-bug) · [Tools and workflow](#tools-and-development-workflow) · [Building](docs/BUILDING.md) · [Credits](#credits) · [AI notice](#ai-notice) · [Disclaimer](#disclaimer)

## About the project

FANTASIAN Neo Dimension is a role-playing game by Mistwalker, published by Square Enix. Its environments are real dioramas, built by hand, photographed and turned into places you can walk through.

This project brings the PC version to the PlayStation Vita as a native application. The game is not streamed or emulated. It was moved from **Unity 2022.3** back to **Unity 2018.2.19f1**, an older version that still supports the PS Vita, and rebuilt with **IL2CPP for PSP2**.

The goal is a faithful conversion: same story, battles, music, voices and menus, with controls, textures and rendering adapted to the 960 × 544 screen and to the memory of the handheld.

## Screenshots

<table align="center">
  <tr>
    <td align="center"><a href="assets/Prints/01-Title-Screen.png"><img src="assets/Prints/01-Title-Screen.png" alt="Title screen" width="300"></a><br><sub>Title screen</sub></td>
    <td align="center"><a href="assets/Prints/05-Thaumatech-Factory.png"><img src="assets/Prints/05-Thaumatech-Factory.png" alt="Leo inside the Thaumatech Factory" width="300"></a><br><sub>Thaumatech Factory</sub></td>
    <td align="center"><a href="assets/Prints/02-Southern-Forest.png"><img src="assets/Prints/02-Southern-Forest.png" alt="Leo at the entrance of the Southern Forest" width="300"></a><br><sub>Southern Forest</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="assets/Prints/03-Ancient-Hill.png"><img src="assets/Prints/03-Ancient-Hill.png" alt="Leo next to a save point on the Ancient Hill" width="300"></a><br><sub>Ancient Hill</sub></td>
    <td align="center"><a href="assets/Prints/04-Ancient-Mountain-Path.png"><img src="assets/Prints/04-Ancient-Mountain-Path.png" alt="Quarry on the Ancient Mountain Path" width="300"></a><br><sub>Ancient Mountain Path</sub></td>
    <td align="center"><a href="assets/Prints/06-Battle-Command.png"><img src="assets/Prints/06-Battle-Command.png" alt="Choosing a command in battle" width="300"></a><br><sub>Battle command</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="assets/Prints/07-Battle-Aiming.png"><img src="assets/Prints/07-Battle-Aiming.png" alt="Aiming an attack at a Robo Guard" width="300"></a><br><sub>Aiming an attack</sub></td>
    <td align="center"><a href="assets/Prints/08-Camp-Menu.png"><img src="assets/Prints/08-Camp-Menu.png" alt="Camp Menu with the area map" width="300"></a><br><sub>Camp Menu</sub></td>
    <td align="center"><a href="assets/Prints/10-Equipment.png"><img src="assets/Prints/10-Equipment.png" alt="Equipment screen for Leo" width="300"></a><br><sub>Equipment</sub></td>
  </tr>
</table>

<p align="center"><sub>Development captures at 960 × 544, taken in Vita3K with the English text. Details may change in later builds.</sub></p>

## Controls

The icons below are the ones used by the game itself. On-screen prompts always show the actions available at that moment.

| Input | Field and events | Menus | Battle |
| --- | --- | --- | --- |
| <img src="assets/Glyphs/LeftStick.png" alt="Left stick" height="30"> Left stick | Move | Move the cursor | Move the cursor, aim and curve skills |
| <img src="assets/Glyphs/DPad.png" alt="D-pad" height="30"> D-pad | | Move the cursor | Choose a command |
| <img src="assets/Glyphs/Cross.png" alt="Cross" height="30"> Cross | Interact and advance dialogue. Hold to fast-forward events. | Select | Confirm |
| <img src="assets/Glyphs/Circle.png" alt="Circle" height="30"> Circle | | Return | Cancel the action |
| <img src="assets/Glyphs/Square.png" alt="Square" height="30"> Square | Turn the Dimengeon on or off, once it is unlocked | Open the map, or use Auto Equip on the equipment screen | |
| <img src="assets/Glyphs/Triangle.png" alt="Triangle" height="30"> Triangle | Open the Camp Menu | Clear equipment on the equipment screen | Details, where shown |
| <img src="assets/Glyphs/L1.png" alt="L1" height="30"> L | | Previous character | Show active effects |
| <img src="assets/Glyphs/R1.png" alt="R1" height="30"> R | Item shortcuts | Next character | Enemy info |
| <img src="assets/Glyphs/L2.png" alt="L2" height="30"> Rear touchpad, left half | | Status | Actions marked with L2 |
| <img src="assets/Glyphs/R2.png" alt="R2" height="30"> Rear touchpad, right half | | Actions marked with R2 | Actions marked with R2 |
| <img src="assets/Glyphs/Start.png" alt="START" height="30"> START | Open the Camp Menu | | |
| Front touchscreen | Uses the touch controls of the original game | Tap an option | Tap commands and drag to aim |

> [!NOTE]
> The game shows PlayStation prompts, so the shoulder buttons appear as L1 and R1, and START appears as OPTIONS.

## Languages

The original game includes English and Japanese. The port adds the text of fan translations as options in the game's own language menu. All credit for these texts goes to their authors.

| Language | Author |
| --- | --- |
| English, Japanese | Original game |
| German | [fragi166](https://github.com/fragi166/FANTASIAN-Neo-Dimension-German-Subtitles-Deutscher-Text) |
| Spanish | [GradienWords and SwitchCord](https://www.reddit.com/r/fantasian/comments/1ovxc20/fantasian_neo_dimension_espa%C3%B1ol/) |
| Brazilian Portuguese | [Traduções PKG](https://pkgtraducoes.com.br/traducoes/) |
| Italian | [TurinaR](https://www.nexusmods.com/fantasianneodimension/mods/6?tab=files&file_id=37), reviewed by Manlyo |
| Russian | [Orionus, The User Zone](https://www.playground.ru/fantasian/file/fantasian_neo_dimension_nejrosetevoj_perevod-1771543) |

## Vita adaptations

| Area | Adaptation |
| --- | --- |
| Rendering | Native 960 × 544 output. Shaders converted to the Vita GPU and rewritten where they were too heavy. Fewer full-screen passes per frame. |
| Dioramas | Photographic backgrounds and depth data resized and compressed for the Vita screen. |
| Memory | Assets loaded on demand and released between areas, with textures in formats the GPU reads directly. |
| Audio | Music and voices in OGG Vorbis, streamed from storage. Sound effects in a format decoded with little CPU cost. |
| Video | Opening movies converted to H.264 for the native video player. |
| Controls | PlayStation prompts, L2 and R2 on the rear touchpad, and touch support. |
| Scripts | The original Lua event scripts run on a native library built for the Vita. |
| Storage | A small VPK for quick installation, with the game data kept in `ux0:data/FANTASIAN/`. |

## Website and patcher

The official project website and browser-based Data Builder are live:

<p align="center">
  <a href="https://wolffsroom.store/FantasianND-Vita/"><img src="https://img.shields.io/badge/Open%20Website%20and%20Data%20Builder-wolffsroom.store%2FFantasianND--Vita-003791?style=for-the-badge" alt="Open FANTASIAN Neo Dimension Vita Website and Data Builder"></a>
</p>

> [!NOTE]
> The **VPK has not been published yet**, but the **website and web patcher are ready**. You can already convert your Steam copy and prepare the `ux0:data/FANTASIAN/` data folder ahead of the first VPK release.

What is available on the site:

- **[Data Builder (Web Patcher)](https://wolffsroom.store/FantasianND-Vita/#builder):** Converts your Steam installation of *FANTASIAN Neo Dimension* into the PS Vita `ux0:data/FANTASIAN/` data folder (dioramas, textures, shaders, OGG/HEVAG audio, H.264 videos, and optional fan translation packs). Everything runs locally on your machine — no game files are uploaded.
- **[Save Transfer](https://wolffsroom.store/FantasianND-Vita/#saves):** Converts save files from PC, Mac, or Nintendo Switch for use on PS Vita.

## Installation

The VPK has not been published yet — watch the [Releases](https://github.com/WolffsRoom/FantasianND-Vita/releases) page for the first public build.

The port has two parts:

1. **The VPK** *(coming soon)*, installed with VitaShell.
2. **The data folder** *(ready to build now)*, generated from your own Steam copy via the [Web Patcher](https://wolffsroom.store/FantasianND-Vita/#builder) and copied to `ux0:data/FANTASIAN/`.

Updates usually replace only the VPK. Each release will say when the data also needs to be updated.

## Reporting a bug

Open an [issue](https://github.com/WolffsRoom/FantasianND-Vita/issues) with:

- The version shown on the title screen.
- Where it happened and what you did before it.
- The device: PS Vita, PS TV or Vita3K.
- The file `ux0:data/FANTASIAN/log.txt`, copied before you start the game again.
- The crash dump from `ux0:data/`, if the game closed with an error.

## Tools and development workflow

| Tool | Role |
| --- | --- |
| AssetRipper and UnityPy | Read the scenes, assets and serialized data of the PC version. |
| Unity 2018.2.19f1 and IL2CPP | Compile the game code and the player for PSP2. |
| Mono.Cecil | Adapt the game assemblies to the older engine. |
| PSP2 SDK 3.570 | Compile shaders and native code for the Vita. |
| C and Lua 5.3 with SLua | Native optimizations and the event script runtime. |
| Python and PowerShell | Convert assets, audit the build and package the VPK. |
| FFmpeg | Convert video and audio. |
| Vita3K and PS Vita | Automated tests in the emulator, then performance and stability checks on hardware. |

```text
PC version (Unity 2022.3)
        |
        v
Asset and code analysis
        |
        +-- Scenes, prefabs and animations converted to Unity 2018
        +-- Shaders rebuilt for the Vita GPU
        +-- Textures, audio and video converted
        +-- Game code adapted and compiled with IL2CPP
        |
        v
VPK and data folder
        |
        v
Tests in Vita3K and on a physical PS Vita
```

### Repository layout

```text
FantasianND-Vita/
├── README.md
├── assets/          Cover, LiveArea artwork, screenshots and button icons
├── docs/            Build notes and third-party licenses
├── src/
│   ├── compat/      C# classes that adapt the game to the older engine
│   ├── patcher/     Tools that patch the game assemblies
│   └── native/      C code for the Vita: scripts, audio, memory and GPU
└── tools/
    ├── build/       Build scripts
    ├── convert/     Asset converters
    ├── shaders/     Shader translation and fast shaders
    ├── package/     Data files, player patches and VPK
    ├── vita3k/      Automated tests in the emulator
    └── diagnostics/ Profiling tools
```

See [Building](docs/BUILDING.md) for how the parts fit together. You need your own copy of the game, Unity and the SDK. None of them are included.

## Credits

- **Original game** developed by Mistwalker and published by Square Enix. [Steam page](https://store.steampowered.com/app/2844850/)
- **Vita port** by [Wolff's Room](https://github.com/WolffsRoom).
- **Fan translations** by the authors listed in [Languages](#languages).
- **Acknowledgements** to [xob0t](https://github.com/xob0t) for the tools and research on Unity for PS Vita, and to the PS Vita homebrew community.
- **Libraries** and their licenses are listed in [Third-party code](docs/THIRD_PARTY.md).

## AI Notice

AI tools assisted with code analysis, compatibility fixes, build scripts, log analysis, optimization and documentation. Wolff's Room oversees the integration, tests on hardware and decides what to release.

## Disclaimer

This is an independent and unofficial fan project. It is not affiliated with or endorsed by Mistwalker, Square Enix, Sony Interactive Entertainment or Unity.

This repository contains the source and tools written for the port. It does not contain the original game, its code or data, Unity or SDK files, or the texts of the fan translations. Characters, artwork, music, text and all other game content belong to their respective owners. Please support the creators by buying the [official game on Steam](https://store.steampowered.com/app/2844850/).

---

<div align="center">
  <a href="https://wolffsroom.github.io/WolffsRoomSite/">
    <img src="https://github.com/user-attachments/assets/57c4ecdc-c759-41d9-9105-6c10487aad6b" alt="Wolff's Room" width="140">
  </a>
  <p><b>Wolff's Room</b></p>
</div>
