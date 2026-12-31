/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './creatina/index.html', './proteina/index.html', './producto/index.html', './404.html'],
  theme: {
    extend: {
      colors: {
        brand: { navy: '#051322', 'navy-hover': '#16304F', lime: '#98F13E' }
      }
    }
  }
};
