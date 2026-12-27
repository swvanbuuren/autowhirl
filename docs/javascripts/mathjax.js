// MathJax for pymdownx.arithmatex (generic mode). Equations are numbered
// with \label and cited with \eqref (AMS style).
window.MathJax = {
  loader: { load: ['[tex]/boldsymbol'] },
  tex: {
    packages: { '[+]': ['boldsymbol'] },
    inlineMath: [['\\(', '\\)']],
    displayMath: [['\\[', '\\]']],
    processEscapes: true,
    processEnvironments: true,
    tags: 'ams',
  },
  options: {
    ignoreHtmlClass: '.*|',
    processHtmlClass: 'arithmatex',
  },
};

// Typeset again after each page change with instant navigation.
document$.subscribe(() => {
  MathJax.startup.output.clearCache();
  MathJax.typesetClear();
  MathJax.texReset();
  MathJax.typesetPromise();
});
