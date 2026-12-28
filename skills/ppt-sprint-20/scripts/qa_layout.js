// PPT Sprint 20 — 自动布局检查（溢出/出画布/裁切/缺图/过小文字）。
// 用法：electron qa_layout.js --user-data-dir=... --dir slides --out .tmp-qa/layout-report.json
const { app, BrowserWindow } = require('electron');
const fs = require('fs');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i > -1 && process.argv[i + 1] ? process.argv[i + 1] : def;
}
const filesArg = arg('files', '');
const dir = arg('dir', '');
const outFile = path.resolve(arg('out', '.tmp-qa/layout-report.json'));
const W = parseInt(arg('width', '1920'), 10);
const H = parseInt(arg('height', '1080'), 10);
const wait = parseInt(arg('wait', '550'), 10);
const skip = arg('skip', '_slide-template.html').split(',').filter(Boolean);
let files = [];
if (filesArg) files = filesArg.split(',').map(s => path.resolve(s.trim()));
else if (dir) files = fs.readdirSync(path.resolve(dir)).filter(f => f.endsWith('.html') && !skip.includes(f)).sort().map(f => path.resolve(dir, f));
if (!files.length) { console.error('没有找到 HTML 页'); app.exit(2); }

app.commandLine.appendSwitch('force-device-scale-factor', '1');
app.commandLine.appendSwitch('no-sandbox');
app.commandLine.appendSwitch('disable-gpu');
app.disableHardwareAcceleration();

const CHECK = `(() => {
  const issues = [];
  const vw = innerWidth, vh = innerHeight;
  function visible(el) {
    if (!el || !(el instanceof Element)) return false;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0.5 && r.height > 0.5;
  }
  function snippet(s) { return (s || '').replace(/\\s+/g, ' ').trim().slice(0, 48); }
  const all = [...document.querySelectorAll('body *')];
  for (const el of all) {
    if (!visible(el)) continue;
    if (el.closest('[data-qa-ignore]')) continue;
    const r = el.getBoundingClientRect();
    const tag = el.tagName.toLowerCase();
    const cls = typeof el.className === 'string' ? el.className.split(/\\s+/).slice(0, 3).join('.') : '';
    const txt = snippet(el.innerText || el.textContent || '');
    // 1) 出画布（允许 2px 误差；全屏装饰可加 data-qa-ignore）
    if (r.left < -2 || r.top < -2 || r.right > vw + 2 || r.bottom > vh + 2) {
      // 背景/全幅图若被容器裁切，只报容器的内容更靠内，避免误报
      const isImage = tag === 'img';
      if (!isImage || el.closest('[data-qa-ignore]') === null) {
        issues.push({ type: 'out-of-canvas', severity: 'P0', tag, cls, text: txt,
          rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] });
      }
      continue;
    }
    // 2) 被固定框裁切（overflow hidden）；空装饰节点（伪元素/月相标等）不算内容裁切
    const hasContent = (el.innerText || '').trim().length > 0 || el.children.length > 0 || el.tagName === 'IMG';
    if (hasContent && (el.scrollHeight > el.clientHeight + 4 || el.scrollWidth > el.clientWidth + 4)) {
      const cs = getComputedStyle(el);
      if (cs.overflowY === 'hidden' || cs.overflowY === 'clip' || cs.overflowX === 'hidden' || cs.overflowX === 'clip') {
        issues.push({ type: 'clipped', severity: 'P0', tag, cls, text: txt,
          scroll: [el.scrollWidth, el.scrollHeight], client: [el.clientWidth, el.clientHeight] });
      }
    }
    // 3) 文本横向溢出（无换行/固定宽）
    if (el.children.length === 0 && (el.textContent || '').trim().length > 0) {
      if (el.scrollWidth > el.clientWidth + 3 && getComputedStyle(el).overflowX !== 'visible') {
        issues.push({ type: 'text-overflow', severity: 'P0', tag, cls, text: txt,
          scrollW: el.scrollWidth, clientW: el.clientWidth });
      }
      const fs = parseFloat(getComputedStyle(el).fontSize || '0');
      if (fs > 0 && fs < 12) {
        issues.push({ type: 'tiny-text', severity: 'P1', tag, cls, text: txt, fontSize: fs });
      }
    }
  }
  // 4) 缺图
  for (const img of document.querySelectorAll('img')) {
    if (!img.complete || img.naturalWidth === 0) {
      issues.push({ type: 'missing-image', severity: 'P0', tag: 'img', cls: img.className || '', text: img.getAttribute('src') || '' });
    }
  }
  // 去重同类型同文本
  const seen = new Set(); const uniq = [];
  for (const i of issues) {
    const k = [i.type, i.severity, i.tag, i.cls, i.text, i.rect ? i.rect.join(',') : ''].join('|');
    if (!seen.has(k)) { seen.add(k); uniq.push(i); }
  }
  return { viewport: [vw, vh], issues: uniq };
})()`;

app.whenReady().then(async () => {
  try {
    fs.mkdirSync(path.dirname(outFile), { recursive: true });
    const win = new BrowserWindow({
      width: W, height: H, show: false, useContentSize: true,
      webPreferences: { offscreen: true, nodeIntegration: false, contextIsolation: true, sandbox: false, backgroundThrottling: false }
    });
    win.setContentSize(W, H);
    const report = { generated_at: new Date().toISOString(), pages: [] };
    let p0 = 0;
    for (const file of files) {
      const base = path.basename(file).replace(/\.html$/, '');
      await win.loadFile(file);
      await new Promise(r => setTimeout(r, wait));
      try { await win.webContents.executeJavaScript('document.fonts ? document.fonts.ready.then(()=>true) : true'); } catch (e) {}
      const res = await win.webContents.executeJavaScript(CHECK);
      const issues = res.issues || [];
      const pageP0 = issues.filter(i => i.severity === 'P0').length;
      p0 += pageP0;
      report.pages.push({ page: base, viewport: res.viewport, p0: pageP0, issues });
      console.log('QA', base, 'P0=' + pageP0, 'issues=' + issues.length, issues.slice(0, 3).map(i => i.type).join(','));
    }
    fs.writeFileSync(outFile, JSON.stringify(report, null, 2), 'utf8');
    console.log('QA_REPORT', outFile, 'P0_TOTAL=' + p0);
    app.exit(p0 > 0 ? 3 : 0);
  } catch (e) { console.error(e); app.exit(1); }
});
