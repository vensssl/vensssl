# Absurd Archive Brand Implementation Plan

> Executed natively (inline) in this session.

**Goal:** Apply the Absurd Archive brand to the emu video and produce profile picture, cover and post texts.
**Architecture:** Shared brand module `src/brand/archive.tsx` (palette, `ArchiveLogo`, `SeriesTag`, `BrandEndCard`), used by
`src/emu/EmuWar.tsx` and by two still compositions in `src/Root.tsx` (`ArchiveAvatar` 1080x1080, `EmuCover` 1080x1920).
**Tech Stack:** Remotion 4, React SVG, existing fonts (Anton, Montserrat).
**Spec:** docs/superpowers/specs/2026-12-08-absurd-archive-brand-design.md

## Global Constraints
- Name: "ABSURD ARCHIVE". Tag: `ABSURD ARCHIVE [FILE #001]`. End card lines: "FILE #001 · TRUE STORY", "FOLLOW FOR MORE ABSURD FILES".
- Palette: ink #1d140c, paper #f6ecd0, cardboard #c9945a, red #E5243B, yellow #FFD34D, orange #ff9a4d.
- No emu in brand assets (logo, avatar, end card).

## Review Focus
- Logo legible at TikTok avatar size (~110px circle crop): check a downscaled render.
- Avatar content inside the centre circle (circular crop on all platforms).
- Tag and end card stay inside 9:16 safe zones (tag top ≥ 250px, text ≤ y 1250).

### Task 1: Brand module + avatar
Files: create `src/brand/archive.tsx`; modify `src/Root.tsx` (add `ArchiveAvatar` still).
Produces: `A` (palette), `ArchiveLogo({x,y,s,t,pop})`, `SeriesTag({file})`, `BrandEndCard({t,start,file})`, `ArchiveAvatar`.
Verify: `npx remotion still ArchiveAvatar out/brand/absurd-archive-avatar.png` + 110px circle-crop check.

### Task 2: Rebrand the emu video
Modify `src/emu/EmuWar.tsx` (tag → `SeriesTag file="001"`), `src/emu/scenes.tsx` (EndCard → `BrandEndCard`).
Verify: render stills at 60 and 790, then full render `out/emu-war.mp4`, ebur128 ≈ -16 LUFS.

### Task 3: Cover + post texts
Create `src/emu/Cover.tsx` (`EmuCover` still, headline "AUSTRALIA LOST A WAR TO BIRDS"), `out/brand/file-001-post.txt`.
Verify: render cover still and inspect. Commit + push all.
