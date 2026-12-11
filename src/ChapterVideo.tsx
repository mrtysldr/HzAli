import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Video,
} from "remotion";
import { cinzelFamily, cormorantFamily, interFamily } from "./fonts";
import type { ChapterData, VideoScene } from "./types";

const INTRO_DURATION_SEC = 5.0;
const OUTRO_DURATION_SEC = 5.0;

const ChapterIntro: React.FC<{ chapter: ChapterData }> = ({ chapter }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const totalFrames = Math.round(INTRO_DURATION_SEC * fps);

  const opacity = interpolate(
    frame,
    [0, 20, totalFrames - 20, totalFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const scale = interpolate(frame, [0, totalFrames], [0.98, 1.03], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 50% 45%, #2b1e12 0%, #120d08 60%, #070504 100%)",
        justifyContent: "center",
        alignItems: "center",
        padding: "0 120px",
        opacity,
        transform: `scale(${scale})`,
      }}
    >
      <div
        style={{
          border: "1px solid rgba(212, 175, 55, 0.38)",
          padding: "58px 76px",
          borderRadius: 12,
          backgroundColor: "rgba(10, 8, 6, 0.68)",
          textAlign: "center",
          maxWidth: 1320,
          boxShadow: "0 24px 80px rgba(0,0,0,0.65)",
        }}
      >
        <div
          style={{
            fontFamily: cinzelFamily,
            fontSize: 22,
            letterSpacing: 6,
            color: "#d4af37",
            textTransform: "uppercase",
            marginBottom: 16,
          }}
        >
          ZİYA ŞAKİR • HAZRETİ ALİ: HAYATI, ÖĞÜTLERİ, CENKLERİ
        </div>
        <div
          style={{
            fontFamily: interFamily,
            fontSize: 20,
            letterSpacing: 3,
            color: "rgba(255,255,255,0.75)",
            marginBottom: 22,
          }}
        >
          DİZİ SERİSİ • {chapter.chapterNumber} / 8. BÖLÜM • {chapter.part}
        </div>
        <h1
          style={{
            fontFamily: cormorantFamily,
            fontSize: 64,
            fontWeight: 700,
            color: "#f8f1e5",
            margin: "0 0 22px 0",
            lineHeight: 1.15,
          }}
        >
          {chapter.title}
        </h1>
        <div
          style={{
            width: 140,
            height: 2,
            background:
              "linear-gradient(90deg, transparent, #d4af37, transparent)",
            margin: "0 auto 22px auto",
          }}
        />
        <p
          style={{
            fontFamily: interFamily,
            fontSize: 24,
            color: "rgba(248, 241, 229, 0.82)",
            margin: 0,
            lineHeight: 1.45,
          }}
        >
          {chapter.subtitle}
        </p>
      </div>
    </AbsoluteFill>
  );
};

const ChapterOutro: React.FC<{ chapter: ChapterData }> = ({ chapter }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const totalFrames = Math.round(OUTRO_DURATION_SEC * fps);

  const opacity = interpolate(
    frame,
    [0, 20, totalFrames - 20, totalFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const isFinale = chapter.chapterNumber === 8;

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 50% 45%, #24190e 0%, #0e0a06 65%, #050403 100%)",
        justifyContent: "center",
        alignItems: "center",
        padding: "0 120px",
        opacity,
      }}
    >
      <div
        style={{
          border: "1px solid rgba(212, 175, 55, 0.32)",
          padding: "52px 68px",
          borderRadius: 12,
          backgroundColor: "rgba(10, 8, 6, 0.72)",
          textAlign: "center",
          maxWidth: 1180,
        }}
      >
        <div
          style={{
            fontFamily: cinzelFamily,
            fontSize: 20,
            letterSpacing: 5,
            color: "#d4af37",
            marginBottom: 16,
          }}
        >
          {isFinale ? "DİZİ FİNALİ" : "GELECEK BÖLÜMDE"}
        </div>
        <h2
          style={{
            fontFamily: cormorantFamily,
            fontSize: 52,
            fontWeight: 700,
            color: "#f8f1e5",
            margin: "0 0 18px 0",
          }}
        >
          {chapter.nextEpisodeTitle || "Ziya Şakir — Hazreti Ali"}
        </h2>
        <div
          style={{
            fontFamily: interFamily,
            fontSize: 20,
            color: "rgba(248, 241, 229, 0.72)",
          }}
        >
          Hazreti Ali: Hayatı, Öğütleri, Cenkleri • {chapter.chapterNumber}. Bölüm Sonu
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SceneView: React.FC<{
  scene: VideoScene;
  chapter: ChapterData;
  availableVideos: Record<string, boolean>;
}> = ({ scene, chapter, availableVideos }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const totalFrames = Math.round(scene.durationSec * fps);
  const currentTimeSec = frame / fps;

  const sceneOpacity = interpolate(
    frame,
    [0, 15, totalFrames - 15, totalFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  // Subtle cinematic drift so looped live-action clips feel continuous
  const videoScale = interpolate(frame, [0, totalFrames], [1.0, 1.05], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const activeCue = scene.subtitles.find(
    (c) => currentTimeSec >= c.start && currentTimeSec <= c.end,
  );

  const candidateClips =
    scene.videoFiles && scene.videoFiles.length > 0
      ? scene.videoFiles
      : [scene.videoFile];
  const existingClips = candidateClips.filter(
    (f) => availableVideos[f] === true,
  );
  if (existingClips.length === 0 && availableVideos[scene.videoFile] === true) {
    existingClips.push(scene.videoFile);
  }
  const hasVideo = existingClips.length > 0;
  const clipFrames = hasVideo
    ? Math.ceil(totalFrames / existingClips.length)
    : totalFrames;

  return (
    <AbsoluteFill style={{ backgroundColor: "#090705", opacity: sceneOpacity }}>
      {/* Live-action AI video layer (multi-clip sequence) or atmospheric fallback */}
      {hasVideo ? (
        existingClips.map((clipFile, idx) => {
          const fromFrame = idx * clipFrames;
          const dur =
            idx === existingClips.length - 1
              ? Math.max(1, totalFrames - fromFrame)
              : clipFrames;
          return (
            <Sequence key={clipFile} from={fromFrame} durationInFrames={dur}>
              <div
                style={{
                  width: "100%",
                  height: "100%",
                  transform: `scale(${videoScale})`,
                }}
              >
                <Video
                  src={staticFile(clipFile)}
                  muted
                  loop
                  playbackRate={0.85}
                  style={{
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                  }}
                />
              </div>
            </Sequence>
          );
        })
      ) : (
        <AbsoluteFill
          style={{
            background:
              "radial-gradient(circle at 50% 40%, #24190e 0%, #100c08 65%, #060504 100%)",
            justifyContent: "center",
            alignItems: "center",
          }}
        >
          <div
            style={{
              fontFamily: interFamily,
              fontSize: 20,
              color: "rgba(212, 175, 55, 0.55)",
              border: "1px dashed rgba(212, 175, 55, 0.3)",
              padding: "16px 28px",
              borderRadius: 8,
            }}
          >
            Video klipleri bekleniyor: {scene.id}_a/b/c.mp4
          </div>
        </AbsoluteFill>
      )}

      {/* Cinematic vignette & readability gradient */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(6,5,4,0.68) 0%, rgba(6,5,4,0.12) 28%, rgba(6,5,4,0.18) 65%, rgba(6,5,4,0.88) 100%)",
        }}
      />

      {/* Narration audio */}
      <Sequence from={Math.round(scene.leadPad * fps)}>
        <Audio src={staticFile(scene.audioFile)} volume={1} />
      </Sequence>

      {/* Top bar: Chapter & Scene info */}
      <div
        style={{
          position: "absolute",
          top: 38,
          left: 54,
          right: 54,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div
          style={{
            backgroundColor: "rgba(12, 9, 6, 0.72)",
            border: "1px solid rgba(212, 175, 55, 0.35)",
            borderRadius: 8,
            padding: "10px 20px",
          }}
        >
          <div
            style={{
              fontFamily: cinzelFamily,
              fontSize: 15,
              letterSpacing: 3,
              color: "#d4af37",
            }}
          >
            {chapter.chapterNumber}. BÖLÜM • {scene.subtitleYear}
          </div>
          <div
            style={{
              fontFamily: cormorantFamily,
              fontSize: 30,
              fontWeight: 700,
              color: "#f8f1e5",
              marginTop: 2,
            }}
          >
            {scene.title}
          </div>
        </div>
      </div>

      {/* Quote overlay card */}
      <div
        style={{
          position: "absolute",
          top: 155,
          left: 54,
          maxWidth: 660,
          backgroundColor: "rgba(12, 9, 6, 0.68)",
          borderLeft: "3px solid #d4af37",
          padding: "16px 24px",
          borderRadius: "0 8px 8px 0",
        }}
      >
        <div
          style={{
            fontFamily: cormorantFamily,
            fontSize: 28,
            fontStyle: "italic",
            color: "#f5ebd6",
            lineHeight: 1.35,
          }}
        >
          {scene.quote}
        </div>
        <div
          style={{
            fontFamily: interFamily,
            fontSize: 15,
            color: "#d4af37",
            marginTop: 8,
            letterSpacing: 1,
          }}
        >
          — {scene.quoteSource}
        </div>
      </div>

      {/* Bottom synchronized Turkish subtitles */}
      {activeCue && (
        <div
          style={{
            position: "absolute",
            bottom: 58,
            left: 120,
            right: 120,
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              backgroundColor: "rgba(8, 6, 4, 0.82)",
              border: "1px solid rgba(212, 175, 55, 0.25)",
              borderRadius: 10,
              padding: "14px 28px",
              fontFamily: interFamily,
              fontSize: 30,
              fontWeight: 500,
              color: "#ffffff",
              textAlign: "center",
              lineHeight: 1.35,
              boxShadow: "0 8px 30px rgba(0,0,0,0.6)",
            }}
          >
            {activeCue.text}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

export const ChapterVideo: React.FC<{
  chapter: ChapterData;
  bgMusicFile: string;
  availableVideos: Record<string, boolean>;
  watermarkText?: string;
}> = ({ chapter, bgMusicFile, availableVideos, watermarkText = "Antigravity&M.Y&E.A." }) => {
  const { fps } = useVideoConfig();
  const introFrames = Math.round(INTRO_DURATION_SEC * fps);
  const outroFrames = Math.round(OUTRO_DURATION_SEC * fps);

  let cursor = introFrames;

  return (
    <AbsoluteFill style={{ backgroundColor: "#070504" }}>
      <Audio src={staticFile(bgMusicFile)} loop volume={0.18} />

      <Sequence from={0} durationInFrames={introFrames}>
        <ChapterIntro chapter={chapter} />
      </Sequence>

      {chapter.scenes.map((scene) => {
        const durFrames = Math.round(scene.durationSec * fps);
        const startFrame = cursor;
        cursor += durFrames;
        return (
          <Sequence
            key={scene.id}
            from={startFrame}
            durationInFrames={durFrames}
          >
            <SceneView
              scene={scene}
              chapter={chapter}
              availableVideos={availableVideos}
            />
          </Sequence>
        );
      })}

      <Sequence from={cursor} durationInFrames={outroFrames}>
        <ChapterOutro chapter={chapter} />
      </Sequence>

      {/* Sürekli hayalet imza / watermark (baştan sona sağ üst köşede) */}
      {watermarkText && (
        <div
          style={{
            position: "absolute",
            top: 38,
            right: 54,
            fontFamily: cinzelFamily,
            fontSize: 20,
            letterSpacing: 4,
            color: "rgba(248, 241, 229, 0.28)",
            textShadow: "0 2px 10px rgba(0, 0, 0, 0.45)",
            pointerEvents: "none",
            userSelect: "none",
          }}
        >
          {watermarkText}
        </div>
      )}
    </AbsoluteFill>
  );
};
