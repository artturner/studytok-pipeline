// Simple script to generate PWA icons from SVG
// This creates placeholder PNG files for testing
// For production, use a tool like https://realfavicongenerator.net/

const fs = require('fs');
const path = require('path');

const sizes = [192, 512];
const publicDir = path.join(__dirname, '../public');

// Create simple data URIs for placeholder icons
sizes.forEach(size => {
  // Create a simple canvas-based placeholder
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}">
      <defs>
        <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style="stop-color:#0ea5e9;stop-opacity:1" />
          <stop offset="100%" style="stop-color:#0369a1;stop-opacity:1" />
        </linearGradient>
      </defs>
      <rect width="${size}" height="${size}" fill="url(#grad)" rx="${size * 0.23}"/>
      <g transform="translate(${size * 0.2}, ${size * 0.23})">
        <rect x="${size * 0.08}" y="${size * 0.08}" width="${size * 0.55}" height="${size * 0.39}" rx="${size * 0.04}" fill="#ffffff" opacity="0.3"/>
        <rect x="${size * 0.04}" y="${size * 0.04}" width="${size * 0.55}" height="${size * 0.39}" rx="${size * 0.04}" fill="#ffffff" opacity="0.5"/>
        <rect x="0" y="0" width="${size * 0.55}" height="${size * 0.39}" rx="${size * 0.04}" fill="#ffffff"/>
        <text x="${size * 0.275}" y="${size * 0.275}" font-family="Arial, sans-serif" font-size="${size * 0.23}" font-weight="bold" fill="#0ea5e9" text-anchor="middle">?</text>
      </g>
    </svg>
  `;

  const filename = `icon-${size}x${size}.svg`;
  const filepath = path.join(publicDir, filename);

  fs.writeFileSync(filepath, svg);
  console.log(`✓ Created ${filename}`);
});

// Create favicon
const faviconSvg = `
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
    <defs>
      <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#0ea5e9;stop-opacity:1" />
        <stop offset="100%" style="stop-color:#0369a1;stop-opacity:1" />
      </linearGradient>
    </defs>
    <rect width="32" height="32" fill="url(#grad)" rx="7"/>
    <rect x="6" y="8" width="20" height="16" rx="2" fill="#ffffff"/>
    <text x="16" y="21" font-family="Arial, sans-serif" font-size="14" font-weight="bold" fill="#0ea5e9" text-anchor="middle">?</text>
  </svg>
`;

fs.writeFileSync(path.join(publicDir, 'favicon.svg'), faviconSvg);
console.log('✓ Created favicon.svg');

console.log('\n✅ Icon generation complete!');
console.log('\nNote: These are SVG placeholders. For production, consider using PNG files.');
console.log('You can convert SVGs to PNGs using online tools like:');
console.log('- https://realfavicongenerator.net/');
console.log('- https://www.favicon-generator.org/');
console.log('- Or use ImageMagick: convert icon.svg -resize 192x192 icon-192x192.png');
