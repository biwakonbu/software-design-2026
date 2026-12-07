// lectures/assets/figures-src/*.svg を、スライドと同じフォントで PNG に書き出す。
//   node scripts/render-figures.mjs            全部
//   node scripts/render-figures.mjs 13-parse-stack
import { readdirSync, readFileSync, mkdirSync } from 'node:fs'
import { resolve } from 'node:path'
import { chromium } from 'playwright'

const src = 'lectures/assets/figures-src'
const out = 'lectures/assets/illustrations'
const only = process.argv.slice(2)
// setContent のページからは file:// を読めないので、フォントは data URL で埋め込む
const font = f => `data:font/woff2;base64,${readFileSync(resolve('node_modules', f)).toString('base64')}`
const fontCss = `
@font-face{font-family:'Noto Sans JP';font-weight:400;src:url(${font('@fontsource/noto-sans-jp/files/noto-sans-jp-japanese-400-normal.woff2')})}
@font-face{font-family:'Noto Sans JP';font-weight:700;src:url(${font('@fontsource/noto-sans-jp/files/noto-sans-jp-japanese-700-normal.woff2')})}
@font-face{font-family:'Noto Sans JP';font-weight:400;src:url(${font('@fontsource/noto-sans-jp/files/noto-sans-jp-latin-400-normal.woff2')})}
@font-face{font-family:'Noto Sans JP';font-weight:700;src:url(${font('@fontsource/noto-sans-jp/files/noto-sans-jp-latin-700-normal.woff2')})}
@font-face{font-family:'JetBrains Mono';font-weight:400;src:url(${font('@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2')})}
@font-face{font-family:'JetBrains Mono';font-weight:700;src:url(${font('@fontsource/jetbrains-mono/files/jetbrains-mono-latin-700-normal.woff2')})}
body{margin:0}svg{display:block}`

mkdirSync(out, { recursive: true })
const browser = await chromium.launch()
const page = await browser.newPage({ deviceScaleFactor: 2 })
for (const file of readdirSync(src).filter(f => f.endsWith('.svg')).sort()) {
  const name = file.replace(/\.svg$/, '')
  if (only.length && !only.includes(name)) continue
  const svg = readFileSync(`${src}/${file}`, 'utf8')
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${fontCss}</style></head><body>${svg}</body></html>`)
  await page.evaluate(() => document.fonts.ready)
  // 実際に使う文字のフォントを読み込ませてから撮る
  await page.evaluate(async () => {
    const text = document.body.innerText || document.querySelector('svg').textContent
    await Promise.all(['400', '700'].flatMap(w => [document.fonts.load(`${w} 20px "Noto Sans JP"`, text), document.fonts.load(`${w} 20px "JetBrains Mono"`, text)]))
  })
  await page.locator('svg').first().screenshot({ path: `${out}/${name}.png` })
  console.log(`rendered ${out}/${name}.png`)
}
await browser.close()
