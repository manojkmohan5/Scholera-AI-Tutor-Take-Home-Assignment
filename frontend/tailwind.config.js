/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        obsidian: "#070707",
        carbon: "#121212",
        graphite: "#1e1e1e",
        aurora: "#1ed760",
        auroraSoft: "#1aa34a",
        silver: "#b3b3b3",
        fog: "#2a2a2a"
      },
      fontFamily: {
        display: ["'Trebuchet MS'", "'Segoe UI'", "sans-serif"],
        body: ["'Segoe UI'", "sans-serif"]
      },
      boxShadow: {
        panel: "0 24px 80px rgba(0, 0, 0, 0.35)"
      }
    },
  },
  plugins: [],
};
