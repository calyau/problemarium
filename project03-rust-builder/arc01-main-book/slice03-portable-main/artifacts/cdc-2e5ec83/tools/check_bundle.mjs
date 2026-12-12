import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { chromium } from 'playwright';
const cfg = JSON.parse(await fs.readFile(process.argv[2], 'utf8'));
const out = path.resolve(process.argv[3]);
await fs.mkdir(out, { recursive:false });
const bundle = await fs.realpath(cfg.bundleRoot);
const viewer = await fs.realpath(cfg.viewerRoot);
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const requests = [], results = [], errors = [];
const downloadTargets = new Set(cfg.books.flatMap(book => book.links.map(link => link.target)));
const mime = {'.html':'text/html','.mjs':'text/javascript','.js':'text/javascript','.css':'text/css','.pdf':'application/pdf','.wasm':'application/wasm','.svg':'image/svg+xml','.ftl':'text/plain','.json':'application/json'};
const server = http.createServer(async (req,res) => {
  try {
    const url = new URL(req.url,'http://127.0.0.1');
    const raw = decodeURIComponent(url.pathname);
    const isViewer = raw.startsWith('/viewer/');
    const prefix = isViewer ? '/viewer/' : '/bundle/';
    if (!raw.startsWith(prefix)) throw new Error('Unknown mount');
    const mount = isViewer ? viewer : bundle;
    const relative = raw.slice(prefix.length);
    const file = await fs.realpath(path.resolve(mount,relative));
    if (!file.startsWith(mount + path.sep)) throw new Error('Outside mount');
    const bytes = await fs.readFile(file);
    const headers = {'Content-Type':mime[path.extname(file)] || 'application/octet-stream'};
    if (!isViewer && downloadTargets.has(relative)) headers['Content-Disposition'] = "attachment; filename*=UTF-8''" + encodeURIComponent(path.basename(file));
    requests.push({url:req.url,status:200,bytes:bytes.length,sha256:hash(bytes)});
    res.writeHead(200,headers); res.end(bytes);
  } catch (error) { requests.push({url:req.url,status:404,error:error.message});res.writeHead(404);res.end('Not found'); }
});
await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
const origin = `http://127.0.0.1:${server.address().port}`;
let browser;
try {
  browser = await chromium.launch({headless:true,executablePath:"/Users/oubiwann/Applications/Web/Google Chrome.app/Contents/MacOS/Google Chrome"});
  const context = await browser.newContext({acceptDownloads:true,viewport:{width:1200,height:1000}});
  await context.route('**/*',route => new URL(route.request().url()).origin === origin ? route.continue() : route.abort());
  for (const book of cfg.books) {
    const page = await context.newPage();
    page.on('pageerror',error => errors.push(error.message));
    await page.addInitScript(() => document.addEventListener('webviewerloaded',() => {
      const file = new URL(location.href).searchParams.get('file');
      window.PDFViewerApplicationOptions.set('docBaseUrl',new URL(file,location.href).href);
    },{once:true}));
    const pdfPath = '/bundle/' + book.pdf;
    const docURL = new URL(pdfPath,origin).href;
    await page.goto(origin+'/viewer/web/viewer.html?file='+encodeURIComponent(pdfPath));
    await page.waitForFunction(() => window.PDFViewerApplication?.pdfDocument?.numPages > 0);
    const actualPages = await page.evaluate(() => window.PDFViewerApplication.pdfDocument.numPages);
    if (actualPages !== book.pages) throw new Error(`Page count differs for ${book.pdf}`);
    const screenshotPages = new Set();
    for (const link of book.links) {
      const resolved = new URL(link.uri,docURL);
      if (resolved.origin !== origin || decodeURIComponent(resolved.pathname) !== '/bundle/'+link.target || resolved.search || resolved.hash) throw new Error('PDF URI does not resolve to intended bundle path: '+link.uri);
      const expected = await fs.readFile(path.join(bundle,link.target));
      if (hash(expected) !== link.sha256) throw new Error('Intended target differs from canonical expected hash: '+link.target);
      await page.evaluate(n => { window.PDFViewerApplication.page=n; },link.page);
      await page.waitForFunction(({n,href}) => [...(window.PDFViewerApplication.pdfViewer.getPageView(n-1)?.div.querySelectorAll('.annotationLayer a[href]') || [])].some(a => a.href === href),{n:link.page,href:resolved.href});
      const anchors = page.locator(`.page[data-page-number="${link.page}"] .annotationLayer a[href]`);
      const index = await anchors.evaluateAll((items,href) => items.findIndex(a => a.href === href),resolved.href);
      const anchor = anchors.nth(index);
      await anchor.scrollIntoViewIfNeeded();
      const box = await anchor.boundingBox();
      if (!screenshotPages.has(link.page)) {
        await page.screenshot({path:path.join(out,`${path.basename(book.pdf,'.pdf')}-page-${link.page}.png`)});
        screenshotPages.add(link.page);
      }
      const [download] = await Promise.all([page.waitForEvent('download',{timeout:20000}),anchor.click()]);
      const bytes = await fs.readFile(await download.path());
      if (!bytes.equals(expected) || download.suggestedFilename() !== path.posix.basename(link.target)) throw new Error('Actual click/download differs: '+link.target);
      results.push({book:book.pdf,page:link.page,uri:link.uri,target:link.target,scope:link.scope,role:link.role,href:resolved.href,clickBox:box,downloadName:download.suggestedFilename(),bytes:bytes.length,sha256:hash(bytes),pass:true});
      process.stdout.write(`Actual UI download ${results.length}: ${link.target}\n`);
    }
    await page.close();
  }
  const summary = {status:'PASS',configuration:'Official PDF.js generic viewer; explicit docBaseUrl equals loaded PDF URL; loopback HTTP only; intended targets served with attachment Content-Disposition; external requests blocked.',browser:browser.version(),bundleRoot:bundle,books:cfg.books.map(b=>({pdf:b.pdf,pages:b.pages,expectedDownloads:b.links.length})),results,errors,requests,limits:'No native Preview, file://, Firefox GUI or universal-viewer claim.'};
  if (errors.length) throw new Error('Unexpected viewer errors: '+errors.join('; '));
  await fs.writeFile(path.join(out,'viewer-results.json'),JSON.stringify(summary,null,2)+'\n');
} catch (error) {
  await fs.writeFile(path.join(out,'viewer-failure.json'),JSON.stringify({error:error.message,stack:error.stack,results,errors,requests},null,2)+'\n');
  throw error;
} finally {
  if (browser) await browser.close();
  await new Promise(resolve => server.close(resolve));
}
