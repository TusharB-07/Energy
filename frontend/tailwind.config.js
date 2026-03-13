
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: '#060c1a',
        primary: '#7df9ff',
        success: '#00e5a0',
        warning: '#ffb800',
        danger: '#ff3b3b',
        'arima': '#4ecdc4',
        'lstm': '#a78bfa',
      }
    },
  },
  plugins: [],
}
