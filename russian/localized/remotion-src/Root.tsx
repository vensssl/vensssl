import "./ru.css";
import { Absurd01, ABSURD_01_FRAMES } from "./absurd/Absurd01";
import { Composition, staticFile } from "remotion";
import { ALL_FORMATS, Input, UrlSource } from "mediabunny";
import { TikTok, TikTokProps } from "./TikTok";
import { BlackoutPart2, BLACKOUT_P2_FRAMES } from "./blackout/BlackoutPart2";
import { EmuWar, EMU_WAR_FRAMES } from "./emu/EmuWar";
import { ArchiveAvatar, WideBanner, YouTubeBanner } from "./brand/archive";
import { EmuCover } from "./emu/Cover";
import { Wojtek, WOJTEK_FRAMES } from "./wojtek/Wojtek";
import { WojtekCover } from "./wojtek/Cover";
import { Swiss, SWISS_FRAMES } from "./swiss/Swiss";
import { SwissCover } from "./swiss/Cover";

const FPS = 30;

export const RemotionRoot: React.FC = () => (
  <>
  <Composition id="YouTubeBanner" component={YouTubeBanner} width={2560} height={1440} fps={FPS} durationInFrames={1} />
  <Composition id="WideBanner" component={WideBanner} width={1500} height={500} fps={FPS} durationInFrames={1} />
  <Composition id="ArchiveAvatar" component={ArchiveAvatar} width={1080} height={1080} fps={FPS} durationInFrames={1} />
  <Composition id="EmuCover" component={EmuCover} width={1080} height={1920} fps={FPS} durationInFrames={1} />
  <Composition id="Wojtek" component={Wojtek} width={1080} height={1920} fps={FPS} durationInFrames={WOJTEK_FRAMES} />
  <Composition id="WojtekCover" component={WojtekCover} width={1080} height={1920} fps={FPS} durationInFrames={1} />
  <Composition id="Swiss" component={Swiss} width={1080} height={1920} fps={FPS} durationInFrames={SWISS_FRAMES} />
  <Composition id="SwissCover" component={SwissCover} width={1080} height={1920} fps={FPS} durationInFrames={1} />
  <Composition id="Absurd01" component={Absurd01} width={1080} height={1920} fps={FPS} durationInFrames={ABSURD_01_FRAMES} />
  <Composition id="EmuWar" component={EmuWar} width={1080} height={1920} fps={FPS} durationInFrames={EMU_WAR_FRAMES} />
  <Composition
    id="BlackoutPart2"
    component={BlackoutPart2}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={BLACKOUT_P2_FRAMES}
  />
  <Composition
    id="TikTok"
    component={TikTok}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS * 10}
    defaultProps={{ video: "clip.mp4", captions: "clip.json" } satisfies TikTokProps}
    // Match the composition length to the clip's length.
    calculateMetadata={async ({ props }) => {
      const input = new Input({
        formats: ALL_FORMATS,
        source: new UrlSource(staticFile(props.video)),
      });
      const seconds = await input.computeDuration();
      return { durationInFrames: Math.ceil(seconds * FPS) };
    }}
  />
  </>
);
