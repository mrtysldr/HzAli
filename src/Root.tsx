import React from "react";
import { Composition } from "remotion";
import { ChapterVideo } from "./ChapterVideo";
import manifestRaw from "./data/manifest.json";
import type { ProjectManifest } from "./types";

const manifest = manifestRaw as ProjectManifest;

const availableVideos: Record<string, boolean> = manifest.availableVideos ?? {};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {manifest.chapters.map((chapter) => (
        <Composition
          key={chapter.id}
          id={chapter.id}
          component={ChapterVideo}
          durationInFrames={chapter.totalFrames}
          fps={manifest.fps}
          width={manifest.width}
          height={manifest.height}
          defaultProps={{
            chapter,
            bgMusicFile: manifest.bgMusicFile,
            availableVideos,
            watermarkText: manifest.watermarkText ?? "Antigravity&M.Y&E.A.",
          }}
        />
      ))}
    </>
  );
};
