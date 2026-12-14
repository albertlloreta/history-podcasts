#!/bin/sh
# Publica history.allr.cat (Worker history-podcasts, només fitxers estàtics).
# Copia a dist/ només el que fa servir la web i la ràdio, i després wrangler deploy.
set -e
cd "$(dirname "$0")/.."
node scripts/radio-schedule.mjs
rm -rf dist && mkdir -p dist/radio
cp index.html legal.html search.js list.json details.json og-image.jpg preaulx-cisterna.webp LICENSE dist/
cp -R fonts img dist/
cp -R radio/index.html radio/schedule.json radio/map.json radio/og.jpg radio/f radio/art radio/fonts radio/img dist/radio/
printf '/list.json\n  Cache-Control: public, max-age=300\n/details.json\n  Cache-Control: public, max-age=3600\n/radio/schedule.json\n  Cache-Control: public, max-age=300\n' > dist/_headers
npx wrangler@4.156.0 deploy "$@"
