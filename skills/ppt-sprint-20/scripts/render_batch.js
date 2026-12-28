// PPT Sprint 20 — 批量渲染 1920x1080 PNG，并可同时生成逐页 PDF。
// 用法（Electron）：
//   electron render_batch.js --user-data-dir=... --no-sandbox --disable-gpu --ozone-platform=x11 \
//     --dir slides --out final-shots --pdfdir .tmp-pdf --wait 700
//   electron render_batch.js --files a.html,b.html --out shots
const { app, BrowserWindow } = require('electron');
const fs = require('fs');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i > -1 && process.argv[i + 1] ? process.argv[i + 1] : def;
}
const filesArg = arg('files', '');
const dir = arg('dir', '');
const outDir = path.resolve(arg('out', 'final-shots'));
const pdfDir = arg('pdfdir', '');
const W = parseInt(arg('width', '1920'), 10);
const H = parseInt(arg('height', '1080'), 10);
const wait = parseInt(arg('wait', '700'), 10);
const jpegWidth = parseInt(arg('thumbwidth', '0'), 10);
const skip = arg('skip', '_slide-template.html').split(',').filter(Boolean);
const prefix = arg('prefix', '');

let files = [];
if (filesArg) files = filesArg.split(',').map(s => path.resolve(s.trim()));
else if (dir) files = fs.readdirSync(path.resolve(dir)).filter(f => f.endsWith('.html') && !skip.includes(f)).sort().map(f => path.resolve(dir, f));

if (!files.length) { console.error('没有找到 HTML 页'); app.exit(2); }

app.commandLine.appendSwitch('force-device-scale-factor', '1');
app.commandLine.appendSwitch('no-sandbox');
app.commandLine.appendSwitch('disable-gpu');
app.disableHardwareAcceleration();

app.whenReady().then(async () => {
  try {
    fs.mkdirSync(outDir, { recursive: true });
    if (pdfDir) fs.mkdirSync(path.resolve(pdfDir), { recursive: true });
    const win = new BrowserWindow({
      width: W, height: H, show: false, useContentSize: true,
      webPreferences: { offscreen: true, nodeIntegration: false, contextIsolation: true, sandbox: false, backgroundThrottling: false }
    });
    win.setContentSize(W, H);
    for (const file of files) {
      if (!fs.existsSync(file)) { console.error('缺少文件', file); continue; }
      const base = prefix + path.basename(file).replace(/\.html$/, '');
      await win.loadFile(file);
      await new Promise(r => setTimeout(r, wait));
      try { await win.webContents.executeJavaScript('document.fonts ? document.fonts.ready.then(()=>true) : true'); } catch (e) {}
      await new Promise(r => setTimeout(r, 150));
      const img = await win.webContents.capturePage();
      const png = path.join(outDir, base + '.png');
      fs.writeFileSync(png, img.toPNG());
      if (jpegWidth > 0) {
        const jpeg = img.resize({ width: jpegWidth }).toJPEG(86);
        fs.writeFileSync(path.join(outDir, base + '.jpg'), jpeg);
      }
      console.log('SHOT', base, img.getSize().width + 'x' + img.getSize().height);
      if (pdfDir) {
        const data = await win.webContents.printToPDF({
          printBackground: true,
          pageSize: { width: 13.333333, height: 7.5 },
          margins: { top: 0, bottom: 0, left: 0, right: 0 },
          preferCSSPageSize: false
        });
        const pdf = path.join(path.resolve(pdfDir), base + '.pdf');
        fs.writeFileSync(pdf, data);
        console.log('PDF', base, data.length);
      }
    }
    app.quit();
  } catch (e) { console.error(e); app.exit(1); }
});
