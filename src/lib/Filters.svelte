<script>
  // the shared SVG filters every scene uses to look painted (url(#paint), #rough, #brush, #star, #wobble)
  import tex from '../art/texture.webp'
</script>

<!-- one shared filter that makes any flat drawn shape look painted: its edges wobble a little like a brush line, and
     a grey painted relief is blended into its colour (texture.webp, made by scripts/paint/) -->
<svg class="defs" aria-hidden="true" width="0" height="0">
  <filter id="paint" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.018 0.05" numOctaves="2" seed="4" result="n" />
    <feDisplacementMap in="SourceGraphic" in2="n" scale="7" xChannelSelector="R" yChannelSelector="G" result="w" />
    <feImage href={tex} x="0" y="0" width="1000" height="620" preserveAspectRatio="none" result="t" />
    <feBlend in="t" in2="w" mode="overlay" result="b" />
    <feComposite in="b" in2="w" operator="in" />
  </filter>
  <!-- between the two: a brush that wanders enough that nothing looks ruled, for the fence -->
  <filter id="brush" x="-3%" y="-6%" width="106%" height="112%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.03 0.09" numOctaves="3" seed="12" result="n" />
    <feDisplacementMap in="SourceGraphic" in2="n" scale="11" xChannelSelector="R" yChannelSelector="G" result="w" />
    <feImage href={tex} x="0" y="0" width="1000" height="620" preserveAspectRatio="none" result="t" />
    <feBlend in="t" in2="w" mode="multiply" result="b" />
    <feComposite in="b" in2="w" operator="in" />
  </filter>
  <!-- a heavier hand: lines that drift and bulge, for things that still looked ruled -->
  <filter id="rough" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.011 0.026" numOctaves="3" seed="7" result="n" />
    <feDisplacementMap in="SourceGraphic" in2="n" scale="22" xChannelSelector="R" yChannelSelector="G" result="w" />
    <feImage href={tex} x="0" y="0" width="1000" height="620" preserveAspectRatio="none" result="t" />
    <feBlend in="t" in2="w" mode="overlay" result="b" />
    <feComposite in="b" in2="w" operator="in" />
  </filter>
  <!-- a star as a dab of paint: a ragged core with a soft blot of light around it -->
  <filter id="star" x="-200%" y="-200%" width="500%" height="500%">
    <feTurbulence type="fractalNoise" baseFrequency="0.4" numOctaves="2" seed="2" result="n" />
    <feDisplacementMap in="SourceGraphic" in2="n" scale="3" xChannelSelector="R" yChannelSelector="G" result="d" />
    <feGaussianBlur in="d" stdDeviation="3.5" result="g" />
    <feMerge><feMergeNode in="g" /><feMergeNode in="g" /><feMergeNode in="d" /></feMerge>
  </filter>
  <filter id="wobble" x="-3%" y="-3%" width="106%" height="106%">
    <feTurbulence type="fractalNoise" baseFrequency="0.03 0.07" numOctaves="2" seed="9" result="n" />
    <feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G" />
  </filter>
</svg>

<style>
  .defs { position: absolute; width: 0; height: 0; }
</style>
