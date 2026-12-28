/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Fira Sans"', 'system-ui', '-apple-system', 'Segoe UI', 'sans-serif'],
        mono: ['"Fira Code"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      colors: {
        brand: {
          50: '#eff4ff',
          100: '#dbe6fe',
          400: '#5b7fe0',
          500: '#2f54c4',
          600: '#24409c',
          700: '#1E40AF',
          800: '#1a3487',
          900: '#152a6b',
        },
      },
    },
  },
  plugins: [],
}
