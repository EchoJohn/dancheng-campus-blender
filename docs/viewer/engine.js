// SPDX-License-Identifier: GPL-3.0-only
import {visible} from './geometry.js';

const glsl = String.raw;
const site = glsl`
const vec2 center = vec2(-4., 55.);
const vec2 span = vec2(159., 472.);
const vec2 sun = vec2(.61, -.68);
vec3 lightClip(vec3 p, vec2 direction) {
    return vec3((p.xy - direction*p.z - center)/span, (23.-p.z)/40.);
}`;
const coordinates = glsl`
layout(location=0) in vec3 point;
uniform vec3 translate;
uniform vec3 scale;
vec3 world() {
    vec3 p = point * scale + translate;
    return vec3(p.x, -p.z, p.y);
}`;

const depthVertex = glsl`#version 300 es
precision highp float;
${coordinates}
${site}
uniform float side;
void main() {
    gl_Position = vec4(lightClip(world(), sun*side), 1.);
}`;
const depthFragment = glsl`#version 300 es
precision highp float;
void main() {}`;

const vertex = glsl`#version 300 es
precision highp float;
${coordinates}
layout(location=1) in vec4 pigment;
uniform mat4 vp;
out vec3 pos;
out vec3 base;
flat out int finish;
void main() {
    pos = world();
    base = pigment.rgb;
    finish = int(round(pigment.a*255.));
    gl_Position = vp*vec4(pos,1.);
}`;

const fragment = glsl`#version 300 es
precision highp float;
precision highp sampler2DShadow;
precision highp sampler2D;
${site}
uniform vec3 eye;
uniform sampler2DShadow shadow;
uniform sampler2D heightMap;
uniform sampler2D paint;
uniform bool white;
uniform bool fast;
in vec3 pos;
in vec3 base;
flat in int finish;
out vec4 outColor;

float grain(vec2 c) {
    vec3 p = fract(vec3(c.xyx)*vec3(.1031,.103,.0973));
    p += dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float lightAt(vec3 p, vec3 n) {
    vec3 uv = lightClip(p + n*.18 + vec3(sun,1.)*.06, sun)*.5+.5;
    if (fast) return texture(shadow, uv);
    vec2 t = 1./vec2(textureSize(shadow,0));
    vec2 jitter = vec2(.52,.77)*t;
    return .25*(texture(shadow, uv+vec3(jitter,0.)) +
                texture(shadow, uv-vec3(jitter,0.)) +
                texture(shadow, uv+vec3(-jitter.y,jitter.x,0.)) +
                texture(shadow, uv+vec3(jitter.y,-jitter.x,0.)));
}
float higher(vec2 p, float z, float d) {
    vec2 uv = (p-center)/span*.5+.5;
    float h = 63. - texture(heightMap, uv).r * 80.;
    return smoothstep(.18*d, 1.82*d, h-z);
}
float contact(vec3 p, vec3 n) {
    if (fast || p.z < -1.0) return 1.;
    vec2 axis = n.xy;
    float f = min(1.,length(axis));
    vec2 side = vec2(-axis.y,axis.x);
    vec2 r = mix(vec2(.97,.25),axis,f), s = mix(vec2(-.25,.97),side,f);
    vec2 o = p.xy + axis*.49;
    float z = p.z + .18;
    float a = higher(o+r*.86,z,.86) + higher(o+s*.85,z,.85) +
              higher(o-s*.85,z,.85) + higher(o-r*.86+axis*1.9,z,1.);
    float b = higher(o+(r+s)*1.91,z,2.65) + higher(o+(r-s)*1.91,z,2.65) +
              higher(o+(-r-s)*1.91+axis*4.2,z,2.65) +
              higher(o+(-r+s)*1.91+axis*4.2,z,2.65);
    return clamp(1.-.083*a-.047*b, .53,1.);
}
float seam(vec2 p) {
    vec2 edge = abs(fract(p-.5)-.5) / max(fwidth(p),vec2(.0001));
    return (1.-min(min(edge.x,edge.y),1.))*clamp(1.-length(fwidth(p))*1.1,0.,1.);
}
void main() {
    vec3 dx = dFdx(pos), dy = dFdy(pos);
    vec3 n = normalize(cross(dx,dy));
    vec3 v = normalize(eye-pos);
    if (dot(n,v)<0.) n = -n;
    vec3 l = normalize(vec3(sun,1.));
    float diffuse = dot(l,n);
    float ndl = max(diffuse,0.);
    float sky = clamp(.53+.47*n.z,0.,1.);
    float shadowLight = lightAt(pos,n);
    float occlusion = contact(pos,n);
    vec3 albedo = base;
    float textureScale = length(dx)+length(dy);
    vec2 st = abs(n.z) > .65 ? pos.xy : vec2(abs(n.y)>.61 ? pos.x : pos.y, pos.z);
    float noise = grain(floor(st*12.3));
    float visibleGrain = clamp(1.-textureScale*.95,0.,1.);
    if (finish==1) {
        float grey = dot(base, vec3(.24,.67,.09));
        albedo = mix(base,grey*vec3(.64,1.13,.73),.26);
        albedo *= .87+.17*sky;
        ndl = max(.18,.32+.68*diffuse);
        occlusion = mix(occlusion,1.,.42);
    }
    if (!fast && !white) {
        if (finish==8) {
            vec2 brick = st*vec2(4.,11.);
            brick.x += mod(floor(brick.y),2.)*.5;
            albedo *= 1.+.26*seam(brick);
        }
        if (finish==9) albedo *= 1.-.20*seam(st*vec2(1.1,1.65));
        if (finish==7) albedo = mix(albedo,albedo*vec3(.76,1.02,1.07),.55);
        if (finish==3) albedo *= 1.-.14*seam(st*.51);
        if (finish!=2) albedo *= 1.+(noise-.5)*.15*visibleGrain;
    }
    float tile = pos.y>0. ? 0. : 1.;
    vec2 inkUV = (pos.xy - vec2(-112.,mix(268.,-352.,tile))) / 224.;
    if (pos.z>=-.002 && pos.z<.092 && n.z>.95 && all(greaterThanEqual(inkUV,vec2(0.)))
        && all(lessThanEqual(inkUV,vec2(1.)))) {
        inkUV.y = (inkUV.y+tile)*.5;
        float ink = textureGrad(paint,inkUV,dx.xy/vec2(224.,448.),dy.xy/vec2(224.,448.)).r;
        albedo = mix(albedo, vec3(.92,.906,.87), min(.94,ink*1.5));
    }
    if (white) albedo = finish==1 ? vec3(.49,.54,.48) :
                        finish==2 ? vec3(.32,.38,.40) : vec3(.83,.815,.77);
    vec3 ambient = mix(vec3(.36,.361,.355),vec3(.446,.507,.595),sky);
    ambient += vec3(.081,.056,.032)*max(0.,-n.x);
    vec3 sunColor = vec3(.906,.818,.693);
    vec3 lit = albedo*(ambient*occlusion + sunColor*ndl*shadowLight*mix(.76,1.,occlusion));
    if ((finish==2 || finish==6) && !white) {
        float fresnel = pow(1.-max(dot(v,n),0.),3.);
        vec3 r = reflect(-v,n);
        vec3 env = mix(vec3(.09,.13,.12),vec3(.52,.69,.78),smoothstep(-.21,.52,r.z));
        lit = mix(lit,env*(.43+.56*shadowLight),.16+.39*fresnel);
        lit += vec3(1.,.89,.73)*pow(max(0.,dot(l,r)),42.)*shadowLight*.55;
    }
    // Keep highlights warm on plaster while retaining cool shadow detail.
    lit = lit/(1.+max(vec3(0.),lit-.65)*.60);
    lit = mix(lit,vec3(.83,.864,.858),min(.077,distance(eye,pos)*.000030));
    vec3 rgb = max(vec3(0.),lit);
    rgb = 1.055 * pow(rgb,vec3(1./2.4))-.055;
    outColor = vec4(rgb,1.);
}`;

const floorVertex = glsl`#version 300 es
precision highp float;
uniform mat4 vp;
out vec2 xy;
void main() {
    vec2 corners[4] = vec2[4](vec2(-1,-1),vec2(1,-1),vec2(-1,1),vec2(1,1));
    xy = 3800.*corners[gl_VertexID];
    gl_Position = vp*vec4(xy,-5.5,1.);
}`;

const floorFragment = glsl`#version 300 es
precision highp float;
in vec2 xy;
out vec4 outColor;
uniform vec2 viewport;
void main() {
    vec2 uv = gl_FragCoord.xy / viewport;
    vec2 q = abs(xy-vec2(-9.,60.))-vec2(112.,423.);
    float d = length(max(q,0.))+min(max(q.x,q.y),0.)-5.;
    float ambient = exp(-max(0.,d)*.020)*.11 + exp(-max(0.,d)*.101)*.20;
    vec2 g = abs(fract(xy/25.-.5)-.5)/max(fwidth(xy/25.),vec2(.0001));
    float grid = (1.-min(min(g.x,g.y),1.))*.018;
    grid *= 1.-smoothstep(.14,.45,length(fwidth(xy/25.)));
    vec3 color = mix(vec3(.957,.954,.926),vec3(.858,.899,.892),uv.y*.82+uv.x*.18);
    color -= vec3(.98,.91,.75)*(ambient+grid);
    outColor = vec4(color,1.);
}`;

function pipeline(gl, vs, fs) {
  const program = gl.createProgram();
  for (const [stage, source] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
    const s = gl.createShader(stage);
    gl.shaderSource(s,source);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(program,s);
    gl.deleteShader(s);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  const uniforms = {};
  for (let i=0; i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS); i++) {
    const {name} = gl.getActiveUniform(program,i);
    uniforms[name] = gl.getUniformLocation(program,name);
  }
  return {program, ...uniforms};
}

function depthBuffer(gl, width, height, compare) {
  const texture = gl.createTexture(), buffer = gl.createFramebuffer();
  gl.bindTexture(gl.TEXTURE_2D,texture);
  gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,width,height);
  for (const pname of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])
    gl.texParameteri(gl.TEXTURE_2D,pname,compare ? gl.LINEAR : gl.NEAREST);
  for (const pname of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])
    gl.texParameteri(gl.TEXTURE_2D,pname,gl.CLAMP_TO_EDGE);
  if (compare) {
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER,buffer);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,texture,0);
  gl.drawBuffers([gl.NONE]);
  gl.readBuffer(gl.NONE);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)
    throw Error('Depth target unavailable');
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  return {texture, buffer, width, height};
}

export function engine(canvas) {
  const gl = canvas.getContext('webgl2', {antialias:true, alpha:false, depth:true,
    preserveDrawingBuffer:false, powerPreference:'high-performance'});
  if (!gl) throw Error('WebGL 2');
  const color = pipeline(gl,vertex,fragment);
  const floor = pipeline(gl,floorVertex,floorFragment);
  const depth = pipeline(gl,depthVertex,depthFragment);
  const small = matchMedia('(pointer:coarse)').matches || (navigator.deviceMemory || 8) < 4;
  const size = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), small ? 2048 : 4096);
  const maps = [depthBuffer(gl,size/2,size,true), depthBuffer(gl,1024,Math.min(size,3072),false)];
  const paint = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,paint);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,1,1,0,gl.RED,gl.UNSIGNED_BYTE,new Uint8Array([0]));
  gl.generateMipmap(gl.TEXTURE_2D);
  function uploadPaint(image) {
    gl.activeTexture(gl.TEXTURE2);
    gl.bindTexture(gl.TEXTURE_2D,paint);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,gl.RED,gl.UNSIGNED_BYTE,image);
    gl.generateMipmap(gl.TEXTURE_2D);
  }
  const sets = new Map();
  let shadowKey;
  gl.enable(gl.DEPTH_TEST);
  gl.depthFunc(gl.LEQUAL);

  function upload(key, model) {
    if (sets.has(key)) return;
    const items = [];
    for (const part of model.parts) {
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      for (const [slot, data, n, type, stride] of [
          [0,part.position,3,gl.UNSIGNED_SHORT,8],[1,part.color,4,gl.UNSIGNED_BYTE,4]]) {
        gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
        gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
        gl.vertexAttribPointer(slot,n,type,slot===1,stride,0);
        gl.enableVertexAttribArray(slot);
      }
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,part.faces,gl.STATIC_DRAW);
      items.push({vao, count:part.count, offset:part.offset, scale:part.scale,
                  bounds:part.bounds, plants:part.plants});
    }
    gl.bindVertexArray(null);
    if (gl.getError()!==gl.NO_ERROR) throw Error('Geometry allocation failed');
    sets.set(key,items);
  }

  function drawParts(parts, program, frame) {
    for (const p of parts) {
      if (frame && !visible(frame.matrix,p.bounds)) continue;
      gl.uniform3fv(program.translate,p.offset);
      gl.uniform3fv(program.scale,p.scale);
      gl.bindVertexArray(p.vao);
      gl.drawElements(gl.TRIANGLES,p.count,gl.UNSIGNED_SHORT,0);
    }
    gl.bindVertexArray(null);
  }

  function bake(key) {
    if (shadowKey===key) return;
    gl.useProgram(depth.program);
    gl.colorMask(false,false,false,false);
    for (let i=0;i<maps.length;i++) {
      const m=maps[i];
      gl.bindFramebuffer(gl.FRAMEBUFFER,m.buffer);
      gl.viewport(0,0,m.width,m.height);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.uniform1f(depth.side,i===0?1:0);
      drawParts(sets.get(key),depth);
    }
    gl.colorMask(true,true,true,true);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    shadowKey=key;
  }

  function render(view, key, white, moving) {
    if (!sets.has(key) || gl.isContextLost()) return;
    bake(key);
    const pixelRatio=Math.min(window.devicePixelRatio||1, small?1.8:2,
      Math.sqrt((small?2300000:4500000)/(view.width*view.height)));
    const w = Math.max(1, Math.round(view.width*pixelRatio));
    const h = Math.max(1, Math.round(view.height*pixelRatio));
    if (canvas.width!==w || canvas.height!==h) {
      canvas.width=w;
      canvas.height=h;
    }
    gl.viewport(0,0,w,h);
    gl.clearColor(.89,.915,.896,1.);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.useProgram(floor.program);
    gl.uniformMatrix4fv(floor.vp,false,view.matrix);
    gl.uniform2f(floor.viewport,w,h);
    gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    gl.useProgram(color.program);
    gl.uniformMatrix4fv(color.vp,false,view.matrix);
    gl.uniform3fv(color.eye,view.pos);
    gl.uniform1i(color.white,white?1:0);
    gl.uniform1i(color.fast,moving?1:0);
    maps.forEach((m,i) => {
      gl.activeTexture(gl.TEXTURE0+i);
      gl.bindTexture(gl.TEXTURE_2D,m.texture);
      gl.uniform1i(i===0?color.shadow:color.heightMap,i);
    });
    gl.activeTexture(gl.TEXTURE2);
    gl.bindTexture(gl.TEXTURE_2D,paint);
    gl.uniform1i(color.paint,2);
    const current = moving && view.h>100 ? 'overview' : key;
    drawParts(sets.get(current),color,view);
  }
  return {render,upload,uploadPaint,has:key=>sets.has(key)};
}