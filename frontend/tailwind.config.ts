import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)", "Inter", "-apple-system", "Segoe UI", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      colors: {
        studio: {
          bg: "var(--studio-bg)",
          surface: "var(--studio-surface)",
          muted: "var(--studio-surface-muted)",
          border: "var(--studio-border)",
          subtle: "var(--studio-border-subtle)",
          ink: "var(--studio-ink)",
          "ink-muted": "var(--studio-ink-muted)",
          accent: "var(--studio-accent)",
        },
      },
    },
  },
  plugins: [],
};

export default config;
