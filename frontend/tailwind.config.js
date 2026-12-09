/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        wa: { dark: "#075E54", teal: "#128C7E", green: "#25D366", bubble: "#DCF8C6", bg: "#ECE5DD" },
        brand: { 50: "#f0fdf9", 100: "#ccfbef", 600: "#0d9488", 700: "#0f766e", 800: "#115e59", 900: "#134e4a" },
      },
      fontFamily: { sans: ["Inter", "Noto Sans", "Noto Sans Devanagari", "Noto Sans Telugu", "Noto Sans Bengali", "system-ui", "sans-serif"] },
    },
  },
  plugins: [],
};
