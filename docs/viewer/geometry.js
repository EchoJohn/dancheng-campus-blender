// SPDX-License-Identifier: GPL-3.0-only
// Coordinates in the viewer follow Blender: X east, Y north, Z up.
export const rad = Math.PI / 180;
export const clamp = (n, a, b) => Math.max(a, Math.min(b, n));
export const plus = (a, b, s = 1) => a.map((v, i) => v + b[i] * s);
export const dot = (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2];

export function axes(yaw, pitch) {
  const s = Math.sin(yaw * rad), c = Math.cos(yaw * rad);
  const sn = Math.sin(pitch * rad), cs = Math.cos(pitch * rad);
  return {right: [c, s, 0], up: [-s*sn, c*sn, cs], eye: [s*cs, -c*cs, sn]};
}

export function corners(low, high) {
  const vertices = [];
  for (let i = 0; i < 8; i++)
    vertices.push(low.map((x, k) => (i & (1 << k)) ? high[k] : x));
  return vertices;
}

// Half-height on the focus plane, including the depth of each corner.
export function fit(cam, points, ratio, margin = .89) {
  const {right, up, eye} = axes(cam.yaw, cam.pitch);
  let h = 1;
  for (const point of points) {
    const r = plus(point, cam.at, -1);
    const size = Math.max(Math.abs(dot(r, right)) / ratio, Math.abs(dot(r, up)));
    h = Math.max(h, size/margin + dot(r, eye)*cam.slope);
  }
  return h;
}

export function frame(cam, width, height) {
  const {right, up, eye} = axes(cam.yaw, cam.pitch);
  const aspect = width / height, h = cam.h, k = cam.slope;
  const distance = h/k;
  const pos = plus(cam.at, eye, distance);
  const near = Math.max(.4, distance*.09, distance - 1200), far = distance + 1250;
  const A = (far + near) / (far - near), B = 2*far*near / (far-near);
  const rows = [right.map(t => t/aspect), up.slice(), eye.map(t => -A*k*t), eye.map(t => -k*t)];
  rows[0].push(-dot(cam.at, right)/aspect);
  rows[1].push(-dot(cam.at, up));
  rows[2].push(A*k*dot(pos, eye) - k*B);
  rows[3].push(k*dot(pos, eye));
  const matrix = new Float32Array(16);
  for (let i=0; i<4; i++) for (let j=0; j<4; j++) matrix[j*4+i] = rows[i][j];
  const project = p => {
    const rel = plus(p, cam.at, -1);
    const w = h-k*dot(rel, eye);
    if (w < near*k) return null;
    return [(1+dot(rel, right)/w/aspect)*width*.5, (1-dot(rel, up)/w)*height*.5];
  };
  function ground(x, y, z = cam.at[2]) {
    const dx = (2*x/width-1)*k*aspect, dy = (1-2*y/height)*k;
    const dir = plus(plus(eye.map(t => -t), right, dx), up, dy);
    if (dir[2] > -.022) return cam.at.slice();
    return plus(pos, dir, (z - pos[2])/dir[2]);
  }
  return {matrix, right, up, eye, pos, project, ground, width, height, h};
}

export function visible(matrix, bounds) {
  let mask = 63;
  for (const [x,y,z] of bounds) {
    const x1 = matrix[0]*x + matrix[4]*y + matrix[8]*z + matrix[12];
    const y1 = matrix[1]*x + matrix[5]*y + matrix[9]*z + matrix[13];
    const z1 = matrix[2]*x + matrix[6]*y + matrix[10]*z + matrix[14];
    const w = matrix[3]*x + matrix[7]*y + matrix[11]*z + matrix[15];
    mask &= (x1 < -w ? 1 : 0) | (x1 > w ? 2 : 0) |
            (y1 < -w ? 4 : 0) | (y1 > w ? 8 : 0) |
            (z1 < -w ? 16 : 0) | (z1 > w ? 32 : 0);
    if (!mask) return true;
  }
  return false;
}

async function asset(url, hint, progress) {
  const r = await fetch(url, {cache: 'default'});
  if (!r.ok) throw Error('HTTP ' + r.status);
  const n = Number(r.headers.get('Content-Length')) || hint;
  let b;
  if (r.body && progress) {
    const data = [], reader = r.body.getReader();
    let done = 0;
    for (;;) {
      const res = await reader.read();
      if (res.done) break;
      done += res.value.length;
      data.push(res.value);
      progress(Math.min(1, done / n));
    }
    b = new Blob(data);
  } else b = await r.blob();
  // Some static hosts already decompress .gz files.
  const sig = new Uint8Array(await b.slice(0, 2).arrayBuffer());
  if (sig[0] === 31 && sig[1] === 139) {
    if (!('DecompressionStream' in window)) throw Error('gzip');
    return new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  }
  return b.arrayBuffer();
}

// This is deliberately a small reader for the two self-contained GLBs produced by
// tools/preview/pack.py. No external URIs, arbitrary files or shader code are loaded.
export async function readModel(entry, progress) {
  const data = await asset('./model/' + entry.file + '?v=' + entry.sha256.slice(0, 10),
                           entry.bytes, progress);
  const head = new DataView(data);
  if (head.getUint32(0, true) !== 0x46546c67 || head.getUint32(4, true) !== 2 ||
      head.getUint32(8, true) !== data.byteLength) throw Error('Invalid GLB header');
  const len = head.getUint32(12, true), base = len + 28;
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 20, len)));
  const bytes = i => {
    const a = doc.accessors[i], b = doc.bufferViews[a.bufferView];
    return new Uint8Array(data, base + b.byteOffset, b.byteLength);
  };
  const parts = doc.nodes.map(node => {
    const prim = doc.meshes[node.mesh].primitives[0], index = doc.accessors[prim.indices];
    const p = doc.accessors[prim.attributes.POSITION];
    const position = bytes(prim.attributes.POSITION), color = bytes(prim.attributes.COLOR_0);
    const faces = bytes(prim.indices);
    if (p.count*8 !== position.length || index.count*2 !== faces.length ||
        color.length !== p.count*4 || index.componentType !== 5123) throw Error('Unexpected layout');
    const bound = q => [0, 2, 1].map((a, j) =>
      (node.translation[a] + node.scale[a]*q[a]) * (j===1 ? -1 : 1));
    return {position, color, faces, count: index.count, offset: node.translation,
            scale: node.scale, bounds: corners(bound(p.min), bound(p.max)), ...node.extras};
  });
  if (parts.reduce((n, item) => n+item.count, 0) !== entry.triangles*3) throw Error('Incomplete model');
  return {parts, data};
}