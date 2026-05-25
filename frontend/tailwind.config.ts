import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg:      "#0B0F17",
        panel:   "#121826",
        panel2:  "#0F1422",
        border:  "#1F2A3C",
        text:    "#E6EDF3",
        muted:   "#9AA7B8",
        dim:     "#6E7B8E",
        accent:  "#00E5A0",
        warn:    "#FFC107",
        danger:  "#FF6B6B",
      },
      fontFamily: {
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
    },
  },
  plugins: [],
};
export default config;
