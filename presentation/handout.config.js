// md-to-pdf configuration for handout.md (KaTeX math, A4, page numbers)
const markedKatex = require('marked-katex-extension');
module.exports = {
  stylesheet: [require.resolve('katex/dist/katex.min.css'), 'handout.css'],
  marked_extensions: [markedKatex({ throwOnError: false, nonStandard: true })],
  pdf_options: {
    format: 'A4', margin: '18mm 16mm', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<div></div>',
    footerTemplate: "<div style='font-size:8px;width:100%;text-align:center;color:#667'>ANNABELL handout &middot; <span class='pageNumber'></span>/<span class='totalPages'></span></div>",
  },
  launch_options: { executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome-stable' },
};
