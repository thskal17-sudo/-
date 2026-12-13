// HTML 파일을 A4 PDF 로 바꾼다. build_static.py 가 회사소개서를 만들 때 부른다.
//   node homepage/tools/html_to_pdf.cjs 입력.html 출력.pdf
// Playwright(크로미움)가 필요하다. 없으면 0 이 아닌 값으로 끝나고, build_static.py 는 예전 PDF 를 그대로 쓴다.
const path = require('path');

async function main() {
  const [src, out] = process.argv.slice(2);
  if (!src || !out) {
    console.error('사용법: node html_to_pdf.cjs 입력.html 출력.pdf');
    process.exit(2);
  }
  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto('file://' + path.resolve(src), { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true });
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(err && err.message ? err.message : err);
  process.exit(1);
});
