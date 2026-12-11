export interface SubtitleCue {
  start: number;
  end: number;
  text: string;
}

export interface VideoScene {
  id: string;
  title: string;
  subtitleYear: string;
  quote: string;
  quoteSource: string;
  narration: string;
  videoPrompt: string;
  videoFile: string; // legacy single-clip fallback e.g. "videos/ch01_s01.mp4"
  videoFiles: string[]; // multi-clip e.g. ["videos/ch01_s01_a.mp4", ...]
  audioFile: string; // e.g. "audio/ch01_s01.mp3"
  durationSec: number;
  leadPad: number;
  tailPad: number;
  subtitles: SubtitleCue[];
}

export interface ChapterData {
  id: string; // e.g. "Bolum01_DogumuVeCocuklugu"
  chapterNumber: number;
  part: "I. BÖLÜM • HAYATI" | "II. BÖLÜM • ÖĞÜTLERİ" | "III. BÖLÜM • CENKLERİ";
  title: string;
  subtitle: string;
  description: string;
  nextEpisodeTitle?: string;
  totalDurationSec: number;
  totalFrames: number;
  scenes: VideoScene[];
}

export interface ProjectManifest {
  bookTitle: string;
  author: string;
  fps: number;
  width: number;
  height: number;
  bgMusicFile: string;
  watermarkText?: string;
  availableVideos?: Record<string, boolean>;
  chapters: ChapterData[];
}
