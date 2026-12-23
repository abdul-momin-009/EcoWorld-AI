const BIOME_MARKERS = [
  { name: "Mountain", x: 166, y: 174, icon: "\u25b2" },
  { name: "Forest", x: 475, y: 146, icon: "\u2663" },
  { name: "Desert", x: 716, y: 164, icon: "\u2600" },
  { name: "Grassland", x: 729, y: 389, icon: "\u223f" },
  { name: "Wetland", x: 335, y: 390, icon: "\u2248" },
  { name: "Ocean", x: 77, y: 390, icon: "\u25c9" }
];

function getHealth(biome) {
  if (!biome) return null;

  // App.jsx already supplies the average as `health`; raw API fields are a fallback.
  if (typeof biome.health === "number" && Number.isFinite(biome.health)) {
    return Math.round(biome.health);
  }

  if (biome.data) return getHealth(biome.data);

  const indicators = [
    biome.vegetation_health,
    biome.wildlife_health,
    biome.water_availability
  ].filter(value => typeof value === "number" && Number.isFinite(value));

  if (!indicators.length) return null;
  return Math.round(indicators.reduce((sum, value) => sum + value, 0) / indicators.length);
}

function statusColor(condition) {
  switch (condition?.toLowerCase()) {
    case "normal": return "#78d8a5";
    case "warning": return "#efbd69";
    case "critical": return "#f07870";
    default: return "#9aabb0";
  }
}

function BiomeMarker({ marker, biome }) {
  const health = getHealth(biome);
  const condition = biome?.condition || "Unknown";
  const color = statusColor(condition);

  return (
    <g className="map-biome-marker" transform={`translate(${marker.x} ${marker.y})`}>
      <rect className="map-marker-card" x="-53" y="-29" width="106" height="58" rx="8" />
      <circle cx="-39" cy="-15" r="8" fill={color} className="map-status-dot" />
      <text x="-27" y="-11" className="map-biome-name">{marker.name}</text>
      <text x="-39" y="5" className="map-health-label">Health</text>
      <text x="39" y="5" textAnchor="end" className="map-health-value">
        {health === null ? "\u2014" : `${health}%`}
      </text>
      <text x="-39" y="21" className="map-condition" fill={color}>{condition}</text>
      <text x="39" y="21" textAnchor="end" className="map-biome-glyph">{marker.icon}</text>
    </g>
  );
}

export default function Planet({ biomes = [], riverWater = 0 }) {
  const biomeByName = Object.fromEntries(biomes.map(biome => [biome.name, biome]));
  const riverLevel = Math.max(0, Math.min(100, Number(riverWater) || 0));
  const riverWidth = 2.5 + riverLevel * 0.045;
  const riverOpacity = 0.42 + riverLevel * 0.005;

  return (
    <div className="planet-map" role="img" aria-label="Illustrated EcoWorld map with six live biome health indicators">
      <div className="planet-map-live"><i /> LIVE WORLD DATA</div>
      <div className="planet-map-meta">WORLD / PLANET 001</div>

      <svg className="planet-map-art" viewBox="0 0 900 560" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
        <defs>
          <linearGradient id="land" x1="0.1" y1="0" x2="0.85" y2="1">
            <stop offset="0" stopColor="#71836e" />
            <stop offset="0.38" stopColor="#63775e" />
            <stop offset="0.72" stopColor="#526b58" />
            <stop offset="1" stopColor="#385956" />
          </linearGradient>
          <linearGradient id="mountain" x1="0" y1="0" x2="1" y2="1">
            <stop stopColor="#d4d7cf" /><stop offset=".48" stopColor="#89999a" /><stop offset="1" stopColor="#586f70" />
          </linearGradient>
          <linearGradient id="forest" x1="0" y1="0" x2="1" y2="1">
            <stop stopColor="#254c3d" /><stop offset="1" stopColor="#193b35" />
          </linearGradient>
          <linearGradient id="desert" x1="0" y1="0" x2="1" y2="1">
            <stop stopColor="#c8a875" /><stop offset="1" stopColor="#92734f" />
          </linearGradient>
          <linearGradient id="plain" x1="0" y1="0" x2="1" y2="1">
            <stop stopColor="#9eaa70" /><stop offset="1" stopColor="#647653" />
          </linearGradient>
          <linearGradient id="marsh" x1="0" y1="0" x2="1" y2="1">
            <stop stopColor="#56877a" /><stop offset="1" stopColor="#315e5b" />
          </linearGradient>
          <linearGradient id="river" x1="0" y1="0" x2="1" y2="0">
            <stop stopColor="#b1ded1" /><stop offset=".5" stopColor="#69b9c5" /><stop offset="1" stopColor="#378ca8" />
          </linearGradient>
          <pattern id="forestCanopy" width="29" height="25" patternUnits="userSpaceOnUse">
            <circle cx="7" cy="8" r="6" fill="#4b7650" opacity=".75" />
            <circle cx="21" cy="17" r="7" fill="#102f2d" opacity=".8" />
            <circle cx="26" cy="3" r="3" fill="#91a06c" opacity=".38" />
          </pattern>
          <pattern id="duneLines" width="75" height="35" patternUnits="userSpaceOnUse">
            <path d="M-8 24 Q18 3 45 20 T90 16" fill="none" stroke="#f0d3a0" strokeWidth="1.4" opacity=".45" />
            <path d="M-8 31 Q18 10 45 27 T90 23" fill="none" stroke="#785f42" strokeWidth="1" opacity=".35" />
          </pattern>
          <pattern id="grassTufts" width="34" height="28" patternUnits="userSpaceOnUse">
            <path d="M8 25l3-9 2 7 5-12m7 14 2-8 3 6" fill="none" stroke="#d0cc8d" strokeWidth="1.4" opacity=".55" />
          </pattern>
          <pattern id="wetlandReeds" width="32" height="30" patternUnits="userSpaceOnUse">
            <path d="M8 29q-2-11 1-22m2 22q4-12 8-18m6 18q-1-8 2-14" fill="none" stroke="#b2c48d" strokeWidth="1.6" opacity=".55" />
          </pattern>
          <filter id="landShadow" x="-20%" y="-20%" width="140%" height="150%">
            <feDropShadow dx="0" dy="13" stdDeviation="12" floodColor="#020b11" floodOpacity=".58" />
          </filter>
          <clipPath id="islandClip">
            <path d="M81 178 Q105 120 187 95 L260 83 Q316 66 374 91 Q430 66 489 84 L563 80 Q625 72 687 101 Q759 112 806 164 L828 225 Q844 274 817 310 Q835 363 794 410 Q753 465 683 470 L610 461 Q553 496 491 477 L423 482 Q361 498 302 470 L230 467 Q168 450 126 406 Q89 376 96 326 Q63 285 74 235Z" />
          </clipPath>
        </defs>

        <g className="map-bathymetry" fill="none">
          <path d="M10 122 Q130 65 236 128 T465 115 T688 117 T910 81" />
          <path d="M-15 147 Q120 90 234 153 T463 140 T689 143 T910 108" />
          <path d="M3 430 Q116 388 213 438 T425 426 T661 435 T909 391" />
          <path d="M6 456 Q112 414 215 464 T426 452 T662 461 T906 418" />
          <path d="M731 14 Q687 119 744 202 T735 365 T801 552" />
        </g>
        {/* Shallow coastal shelf marks the Ocean biome beside the southwest coast. */}
        <path d="M22 330 Q66 315 103 348 Q127 371 147 402 Q125 426 144 457 Q99 477 22 449Z" fill="#1c5264" opacity=".68" />
        <path d="M21 342 Q67 327 102 359 M18 359 Q65 344 111 378 M22 431 Q74 414 124 448 M26 447 Q78 431 125 462" fill="none" stroke="#80bdc4" strokeWidth="1.5" opacity=".45" />
        <path className="map-island-shadow" filter="url(#landShadow)" d="M81 178 Q105 120 187 95 L260 83 Q316 66 374 91 Q430 66 489 84 L563 80 Q625 72 687 101 Q759 112 806 164 L828 225 Q844 274 817 310 Q835 363 794 410 Q753 465 683 470 L610 461 Q553 496 491 477 L423 482 Q361 498 302 470 L230 467 Q168 450 126 406 Q89 376 96 326 Q63 285 74 235Z" fill="url(#land)" />

        <g clipPath="url(#islandClip)">
          <rect x="60" y="60" width="790" height="450" fill="url(#land)" />
          {/* Subtle connected elevation bands */}
          <g className="map-contours" fill="none">
            <path d="M91 255 Q185 203 284 236 T471 232 T665 227 T830 252" />
            <path d="M89 274 Q188 222 285 255 T475 251 T668 245 T830 272" />
            <path d="M109 411 Q200 371 297 400 T488 391 T685 393 T809 367" />
            <path d="M118 428 Q211 388 307 417 T493 409 T691 410 T800 387" />
            <path d="M303 88 Q349 141 321 196 T355 275" />
            <path d="M323 83 Q369 136 341 192 T374 268" />
            <path d="M594 98 Q555 158 601 209 T583 290" />
            <path d="M612 100 Q573 160 619 211 T601 291" />
          </g>

          {/* Mountain uplands */}
          <path d="M93 207 Q106 135 178 108 L250 96 L306 133 L317 202 L281 266 L193 283 L120 256Z" fill="url(#mountain)" />
          <path d="M106 211 L155 158 L176 177 L219 111 L248 164 L270 132 L307 203 L268 253 L194 267 L127 245Z" fill="#586f72" opacity=".68" />
          <path d="M137 184 L218 109 L201 151 L180 163 L168 191Z M218 109 L271 133 L247 157 L234 143Z M218 109 L251 191 L224 171 L207 184Z" fill="#e6e9e1" opacity=".93" />
          <path d="M123 222 Q178 193 239 220 M145 245 Q201 216 273 243 M159 261 Q216 236 280 258" fill="none" stroke="#c7d0c7" strokeWidth="2" opacity=".55" />

          {/* Forest belt */}
          <path d="M286 108 Q359 79 432 98 Q500 111 536 168 L529 226 L473 265 L399 247 L335 264 L295 214Z" fill="url(#forest)" />
          <path d="M286 108 Q359 79 432 98 Q500 111 536 168 L529 226 L473 265 L399 247 L335 264 L295 214Z" fill="url(#forestCanopy)" opacity=".82" />
          <path d="M315 118 Q378 96 438 116 T514 176 M321 223 Q385 191 449 222 T517 205" fill="none" stroke="#9a9a68" strokeWidth="1.5" opacity=".32" />

          {/* Desert plateau and dune fields */}
          <path d="M560 114 Q646 87 730 112 Q799 139 820 206 L805 264 L757 306 L684 287 L619 303 L570 246Z" fill="url(#desert)" />
          <path d="M560 114 Q646 87 730 112 Q799 139 820 206 L805 264 L757 306 L684 287 L619 303 L570 246Z" fill="url(#duneLines)" />
          <path d="M601 141 Q650 117 694 143 T792 160 M591 225 Q649 194 702 218 T805 227 M632 271 Q682 243 748 267" fill="none" stroke="#efd7a8" strokeWidth="2" opacity=".32" />

          {/* Grassland transition plains */}
          <path d="M523 294 Q601 263 681 292 Q742 282 802 327 L801 399 Q763 449 689 454 L611 435 L551 455 L501 393Z" fill="url(#plain)" />
          <path d="M523 294 Q601 263 681 292 Q742 282 802 327 L801 399 Q763 449 689 454 L611 435 L551 455 L501 393Z" fill="url(#grassTufts)" />
          <path d="M539 329 Q618 303 682 325 T786 337 M529 377 Q607 350 673 374 T790 374 M569 419 Q635 393 715 420" fill="none" stroke="#d1ce98" strokeWidth="1.5" opacity=".4" />

          {/* Wetlands and braided floodplain */}
          <path d="M306 303 Q377 274 453 297 L525 335 L549 391 L509 452 L433 465 L359 441 L302 399Z" fill="url(#marsh)" />
          <path d="M306 303 Q377 274 453 297 L525 335 L549 391 L509 452 L433 465 L359 441 L302 399Z" fill="url(#wetlandReeds)" opacity=".78" />
          <ellipse cx="396" cy="343" rx="43" ry="17" fill="#225c69" opacity=".83" />
          <ellipse cx="475" cy="412" rx="31" ry="12" fill="#286576" opacity=".8" />
          <ellipse cx="352" cy="397" rx="22" ry="10" fill="#337a7a" opacity=".82" />
          <path d="M320 365 Q363 337 403 365 T481 373 M343 418 Q384 388 423 419 T507 412" fill="none" stroke="#a5d1b7" strokeWidth="2" opacity=".55" />

          {/* High-country lake and coastal estuary */}
          <path d="M257 225 Q276 214 292 226 Q300 237 288 245 Q271 249 258 239Z" fill="#28778a" stroke="#a3d2c8" strokeWidth="2" />
          <path d="M521 409 Q542 390 567 399 Q581 409 565 422 Q544 431 525 421Z" fill="#26758a" stroke="#9fc9b7" strokeWidth="2" />
          <path d="M727 344 Q766 321 800 334 L830 359 Q800 378 762 372Z" fill="#246b80" stroke="#a3c8ba" strokeWidth="2" />
          {/* Natural coastal shelves */}
          <path d="M78 178 Q105 120 187 95 L260 83 Q316 66 374 91 Q430 66 489 84 L563 80 Q625 72 687 101 Q759 112 806 164 L828 225 Q844 274 817 310 Q835 363 794 410 Q753 465 683 470 L610 461 Q553 496 491 477 L423 482 Q361 498 302 470 L230 467 Q168 450 126 406 Q89 376 96 326 Q63 285 74 235Z" fill="none" stroke="#c1c49b" strokeWidth="5" opacity=".23" />

          {/* Alpine river connects snowmelt to the eastern coastal estuary. */}
          <path d="M219 190 Q260 207 282 228 Q311 250 340 259 Q372 270 393 299 Q414 328 435 340 Q460 352 474 378 Q487 401 507 416 Q544 440 583 428 Q625 414 667 395 Q710 377 744 356 Q771 346 797 356 Q821 363 842 365" fill="none" stroke="#153f51" strokeWidth={riverWidth + 4} strokeLinecap="round" opacity=".72" />
          <path d="M219 190 Q260 207 282 228 Q311 250 340 259 Q372 270 393 299 Q414 328 435 340 Q460 352 474 378 Q487 401 507 416 Q544 440 583 428 Q625 414 667 395 Q710 377 744 356 Q771 346 797 356 Q821 363 842 365" fill="none" stroke="url(#river)" strokeWidth={riverWidth} strokeLinecap="round" opacity={riverOpacity} />
          <path d="M219 190 Q260 207 282 228 Q311 250 340 259 Q372 270 393 299 Q414 328 435 340 Q460 352 474 378 Q487 401 507 416 Q544 440 583 428 Q625 414 667 395 Q710 377 744 356 Q771 346 797 356 Q821 363 842 365" fill="none" stroke="#d5eee0" strokeWidth="1" strokeLinecap="round" opacity={riverOpacity * .75} />
          <circle cx="219" cy="190" r="4" fill="#d5eee0" opacity={riverOpacity} />
        </g>
        <path d="M81 178 Q105 120 187 95 L260 83 Q316 66 374 91 Q430 66 489 84 L563 80 Q625 72 687 101 Q759 112 806 164 L828 225 Q844 274 817 310 Q835 363 794 410 Q753 465 683 470 L610 461 Q553 496 491 477 L423 482 Q361 498 302 470 L230 467 Q168 450 126 406 Q89 376 96 326 Q63 285 74 235Z" fill="none" stroke="#9eb39a" strokeWidth="2" opacity=".72" />
        {/* Continue the estuary beyond the clipped island edge into open water. */}
        <path d="M797 356 Q820 362 844 366" fill="none" stroke="#153f51" strokeWidth={riverWidth + 4} strokeLinecap="round" opacity=".72" />
        <path d="M797 356 Q820 362 844 366" fill="none" stroke="url(#river)" strokeWidth={riverWidth} strokeLinecap="round" opacity={riverOpacity} />
        <path d="M797 356 Q820 362 844 366" fill="none" stroke="#d5eee0" strokeWidth="1" strokeLinecap="round" opacity={riverOpacity * .75} />

        <g className="map-coordinate-lines" fill="none">
          <path d="M40 280H860 M450 70V490" />
        </g>
        {BIOME_MARKERS.map(marker => (
          <BiomeMarker key={marker.name} marker={marker} biome={biomeByName[marker.name]} />
        ))}
      </svg>

      <div className="planet-map-footer">
        <span className="map-legend-title">BIOME CONDITION</span>
        <span><i className="legend-dot healthy" /> Normal</span>
        <span><i className="legend-dot warning" /> Warning</span>
        <span><i className="legend-dot critical" /> Critical</span>
        <span className="river-key"><i /> River flow <b>{Math.round(riverLevel)}%</b></span>
      </div>
    </div>
  );
}
