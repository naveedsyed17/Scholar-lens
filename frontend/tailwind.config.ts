import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        paper: "#FAF8F3",
        surface: "#FFFFFF",
        ink: "#1C1B19",
        muted: "#6B6558",
        border: "#E6E1D6",
        indigo: {
          DEFAULT: "#2B3A67",
          light: "#3D4F86",
          dark: "#1B2647",
        },
        amber: {
          DEFAULT: "#B8763E",
          light: "#F3E6D4",
        },
        sage: "#5C7A5E",
      },
      fontFamily: {
        serif: ["var(--font-serif)", "Georgia", "serif"],
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(28,27,25,0.04), 0 1px 8px rgba(28,27,25,0.03)",
      },
    },
  },
  plugins: [],
};
export default config;
