import { loadFont as loadCinzel } from "@remotion/google-fonts/Cinzel";
import { loadFont as loadCormorant } from "@remotion/google-fonts/CormorantGaramond";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";

export const { fontFamily: cinzelFamily } = loadCinzel();
export const { fontFamily: cormorantFamily } = loadCormorant("normal", {
  weights: ["400", "600", "700"],
  subsets: ["latin", "latin-ext"],
});
export const { fontFamily: interFamily } = loadInter("normal", {
  weights: ["400", "500", "600", "700"],
  subsets: ["latin", "latin-ext"],
});
