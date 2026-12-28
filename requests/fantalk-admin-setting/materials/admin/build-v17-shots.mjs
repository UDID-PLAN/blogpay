// v1.7 : 블로그페이 관리자 화면(c-link-* · d-*) 이미지를 새 GNB·LNB 로 다시 캡처한다. 높이는 기존 이미지와 같게 고정해 마커 좌표를 유지한다.
// 실행: (cwd = materials/admin) FT_V15=1 FT_V14=1 FT_V17=1 python3 build-real-v12.py && FT_V15=1 FT_V14=1 FT_V17=1 python3 build-real-v12-req.py && node build-v17-shots.mjs
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const ROOT = path.resolve('../../../..');
const REQ = path.resolve('../..');
const V = path.join(REQ, 'v1.7');
const MAT = 'requests/fantalk-admin-setting/materials/admin';
const sh = (c, a, env = {}) => spawnSync(c, a, { encoding: 'utf8', cwd: ROOT, maxBuffer: 1 << 26, env: { ...process.env, ...env } });
const names = fs.readdirSync(path.join(V, 'screens')).filter((f) => /^(c-link|d-).*\.webp$/.test(f)).map((f) => f.replace(/\.webp$/, ''));
for (const name of names) {
  const img = path.join(V, 'screens', name + '.webp');
  const h = Number(sh('python3', ['-c', `from PIL import Image;print(Image.open('${img}').size[1])`]).stdout.trim());
  const out = `/tmp/v17-${name}.png`; fs.rmSync(out, { force: true });
  const r = sh('node', ['tools/capture/shot.mjs', `${MAT}/real/${name}.html`, out, 'pc', String(h)], { CAP_W: '1920', ...(/consent|approve|terms/.test(name) ? { SHOW_SCROLLBARS: '1' } : {}) });
  if (!fs.existsSync(out)) throw new Error('shot ' + name + r.stderr);
  sh('python3', ['-c', `from PIL import Image;im=Image.open('${out}').convert('RGB');assert im.size[1]==${h},(im.size,${h});im.save('${img}','WEBP',quality=72,method=6)`]);
  console.log('✔', name, h);
}
