/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        forest: {
          50: '#F0F6F2',
          100: '#EAF2EC',
          200: '#D9E4DB',
          300: '#B6C9B9',
          400: '#5E8870',
          500: '#2F855A',
          600: '#2F5D46',
          700: '#244936',
          800: '#1B3728',
          900: '#17231D',
        },
        surface: {
          page: '#F5F7F5',
          card: '#FFFFFF',
          subtle: '#EAF2EC',
          border: '#D9E4DB',
        },
        charcoal: {
          900: '#17231D',
          600: '#68776D',
          400: '#91A095',
        }
      }
    },
  },
  plugins: [],
}
