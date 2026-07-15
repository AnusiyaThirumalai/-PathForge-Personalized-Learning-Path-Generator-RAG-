/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f2f6ff",
          100: "#e6edff",
          500: "#4f5df7",
          600: "#3d47e0",
          700: "#2f38b5",
          900: "#1c2170",
        },
      },
    },
  },
  plugins: [],
};
