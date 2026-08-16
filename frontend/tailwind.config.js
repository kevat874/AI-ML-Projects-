/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        ink: {
          50: '#f6f7f9',
          100: '#eceef2',
          200: '#d3d8e0',
          300: '#aab3c2',
          400: '#7c8aa0',
          500: '#5c6b82',
          600: '#48546a',
          700: '#3a4356',
          800: '#282e3d',
          900: '#171b25',
          950: '#0d0f16',
        },
        signal: {
          50: '#eefbf5',
          100: '#d6f5e6',
          400: '#3ecf8e',
          500: '#22b378',
          600: '#178f60',
        },
        ember: {
          400: '#e8a13d',
          500: '#d6862a',
        },
      },
      fontFamily: {
        display: ['"Newsreader"', 'Georgia', 'serif'],
        sans: ['"Inter"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
    },
  },
  plugins: [],
}
