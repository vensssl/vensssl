import { Composition, staticFile } from "remotion";
import { ALL_FORMATS, Input, UrlSource } from "mediabunny";
import { TikTok, TikTokProps } from "./TikTok";
import { BlackoutPart2, BLACKOUT_P2_FRAMES } from "./blackout/BlackoutPart2";
import { NextDoor, NEXT_DOOR_FRAMES } from "./nextdoor/NextDoor";
import { Cover } from "./nextdoor/Cover";
import { NextDoor2, NEXT_DOOR_2_FRAMES } from "./nextdoor2/NextDoor2";
import { Cover2 } from "./nextdoor2/Cover2";

const FPS = 30;

export const RemotionRoot: React.FC = () => (
  <>
  <Composition
    id="BlackoutPart2"
    component={BlackoutPart2}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={BLACKOUT_P2_FRAMES}
  />
  <Composition id="NextDoorFlat" component={NextDoor} width={1080} height={1920} fps={FPS} durationInFrames={NEXT_DOOR_FRAMES} defaultProps={{ look: "flat" as const }} />
  <Composition id="NextDoorFilm" component={NextDoor} width={1080} height={1920} fps={FPS} durationInFrames={NEXT_DOOR_FRAMES} defaultProps={{ look: "film" as const }} />
  <Composition id="NextDoor2" component={NextDoor2} width={1080} height={1920} fps={FPS} durationInFrames={NEXT_DOOR_2_FRAMES} defaultProps={{ look: "film" as const }} />
  <Composition id="NextDoor2Cover" component={Cover2} width={1080} height={1920} fps={FPS} durationInFrames={1} />
  <Composition id="NextDoorCover" component={Cover} width={1080} height={1920} fps={FPS} durationInFrames={1} />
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
