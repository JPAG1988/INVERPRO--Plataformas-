// Captura las vistas de escena.html a PNG.
// Uso: node capturar.js <url base del servidor> <carpeta de salida> [escala] [vista ...]
const { chromium } = require('playwright');

(async () => {
  const [base, salida, escala = '2', ...pedidas] = process.argv.slice(2);
  const vistas = pedidas.length ? pedidas : ['sw', 'ne', 'aerea', 'corredor', 'interior', 'estructura', 'explotada', 'corte',
    'f_sur', 'f_norte', 'f_oriente', 'f_occidente'];
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const v of vistas) {
    const orto = v.startsWith('f_');
    const p = await b.newPage({ viewport: orto ? { width: 1600, height: 640 } : { width: 1600, height: 1000 }, deviceScaleFactor: Number(escala) });
    p.on('pageerror', e => console.error(v, e.message));
    await p.goto(`${base}/escena.html?v=${v}`);
    await p.waitForFunction('window.LISTO === true', null, { timeout: 180000 });
    await p.screenshot({ path: `${salida}/vista-${v}.png` });
    await p.close();
    console.log('ok', v);
  }
  await b.close();
})();
