// One 1024 x 512 atlas, in 512-unit source coordinates. The body pivots
// about the pelvis. Only its trailing layers mirror: eyes and clips do not.
(function (root) {
  "use strict";
  const tau = Math.PI * 2;
  const mix = (a, b, k) => a + (b - a) * k;
  const point = (a, b, k) => [mix(a[0], b[0], k), mix(a[1], b[1], k)];
  const ink = "#211e47";
  const hand = "M326 269L361 270L368 240L416 245V403L356 409L343 348L309 307Z";
  const sleeve = "M229 242L262 272L161 315L119 318L124 292L148 287L148 270L175 266L207 254Z";
  const mask = {
    throw: new Path2D("M0 0H358V232L430 248V512H0Z"),
    eyelids: new Path2D("M196 212Q215 193 247 216L246 241Q220 247 200 239ZM269 207Q300 193 324 208L319 237Q295 243 273 236Z"),
    head: new Path2D("M80 0H432V216L344 195L323 215Q257 275 178 214L150 182L80 210Z"),
    coat: new Path2D("M49 192L174 158H355L370 229H417V408H347L331 349L316 381L283 386Q268 366 229 377L177 371L129 407L116 429H47Z"),
    boot: new Path2D("M273 454Q283 439 306 435L357 457V510H284L276 466Z"),
    front: new Path2D("M50 0H448V357L352 373L314 390L280 394L235 398L184 388L140 368L50 358Z"),
    sleeve: new Path2D(sleeve),
    hand: new Path2D(hand)
  };

  const shoulders = new Path2D("M0 0H512V512H0Z" + sleeve + hand);

  function line(c, a, b, width, color) {
    c.strokeStyle = color;
    c.lineWidth = width;
    c.beginPath();
    c.moveTo(...a);
    c.lineTo(...b);
    c.stroke();
  }

  function ellipse(c, x, y, w, h, fill) {
    c.beginPath();
    c.ellipse(x, y, w, h, 0, 0, tau);
    c.fillStyle = fill;
    c.fill();
  }

  function pose(c, image, index, clip) {
    if (clip) { c.save(); c.clip(clip); }
    c.drawImage(image, (index % 4) * 256, index < 4 ? 0 : 256, 256, 256, 0, 0, 512, 512);
    if (clip) c.restore();
  }

  function spark(c, x, y, r) {
    if (r < .5) return;
    c.save();
    c.translate(x, y);
    const color = c.createLinearGradient(-r, -r, r, r);
    ["#92f9ff", "#438eff", "#9961fa", "#ffb1d7"].forEach((v, i) => color.addColorStop(i/3, v));
    c.beginPath();
    c.moveTo(0, -r);
    c.bezierCurveTo(.12*r, -.3*r, .3*r, -.12*r, r, 0);
    c.bezierCurveTo(.3*r, .12*r, .12*r, .3*r, 0, r);
    c.bezierCurveTo(-.12*r, .3*r, -.3*r, .12*r, -r, 0);
    c.bezierCurveTo(-.3*r, -.12*r, -.12*r, -.3*r, 0, -r);
    c.closePath();
    c.fillStyle = color;
    c.strokeStyle = "#f4fbff";
    c.lineWidth = r * .065;
    c.fill();
    c.stroke();
    c.restore();
  }

  function leg(c, image, foot, far, size, side) {
    const { hip, knee, ankle, roll } = foot;
    // One continuous contour through the bend; no outlined socket at the knee.
    const shade = c.createLinearGradient(...hip, ...ankle);
    shade.addColorStop(0, far ? "#827aac" : "#d1c7ec");
    shade.addColorStop(.54, far ? "#cec8e6" : "#fff8f1");
    shade.addColorStop(1, far ? "#958eb9" : "#ccbde2");
    const thigh = point(hip, knee, .66);
    const shin = point(knee, ankle, .31);
    for (const [color, width] of [[ink, 38], [shade, 32]]) {
      c.strokeStyle = color;
      c.lineWidth = width * size;
      c.beginPath();
      c.moveTo(...hip);
      c.lineTo(...thigh);
      c.quadraticCurveTo(...knee, ...shin);
      c.lineTo(...ankle);
      c.stroke();
    }
    line(c, hip, point(hip, knee, .28), 32 * size, far ? "#b396b5" : "#ffe0d7");
    const band = point(hip, knee, .40);
    c.save();
    c.translate(...band);
    c.rotate(Math.atan2(knee[1]-hip[1], knee[0]-hip[0]));
    c.scale(size, size);
    line(c, [0,-16], [0,16], 7, ink);
    line(c, [3,-15], [3,-6], 1.8, "#fdce8b");
    c.restore();
    c.save();
    c.translate(...ankle);
    c.scale(size * side, size);
    c.rotate(roll);
    c.translate(-296, -455);
    pose(c, image, 4, mask.boot);
    c.restore();
  }

  function run(c, image, p) {
    const side = p.cos >= 0 ? 1 : -1;
    const stride = Math.sin(p.cycle * tau);
    const pivot = Math.abs(p.cos) < .19;
    leg(c, image, p.far, true, p.size, side);
    leg(c, image, p.near, false, p.size, side);
    c.save();
    c.translate(0, -p.height * p.size);
    c.scale(p.size, p.size);
    c.rotate((.04 * stride + .035) * p.cos);
    if (pivot) {
      // She turns toward the viewer as she cuts the corner.
      c.translate(-249, -362);
      pose(c, image, p.sin < 0 ? 3 : 2, mask.front);
    } else {
      c.save();
      c.scale(side * (.84 + .16 * Math.abs(p.cos)), 1);
      c.translate(-258, -354);
      c.save();
      c.clip(shoulders, "evenodd");
      pose(c, image, 4, mask.coat);
      c.restore();
      for (const [x, y, part, angle] of [[230,258,mask.sleeve,.18], [319,286,mask.hand,-.18]]) {
        c.save();
        c.translate(x, y);
        c.rotate(angle * stride);
        c.scale(1.04, 1.04);
        c.translate(-x, -y);
        pose(c, image, 4, part);
        c.restore();
      }
      c.restore();
    }
    c.restore();
    if (pivot) return;
    c.save();
    c.translate(31 * p.cos, (-p.height-189 + 3 * stride) * p.size);
    c.rotate(p.cos * (.035 + .036 * Math.sin(p.cycle * tau * 2 - .6)));
    c.scale(1.04 * p.size, 1.04 * p.size);
    const smile = Math.abs(p.cos) < .31 && p.sin < 0;
    c.translate(smile ? -259 : -252, smile ? -161 : -165);
    pose(c, image, smile ? 3 : 2, mask.head);
    c.restore();
  }

  function sit(c, image, m) {
    const { phase, elapsed, weight, blink } = m;
    const smile = m.celebrate && elapsed < 820;
    const typing = phase === "typing";
    const stretch = Math.sin(elapsed / 81);
    const nod = typing ? stretch * .028 : 0;
    const scale = smile ? 1.04 : 1.36;
    c.save();
    c.scale(scale * (1 + weight*.12), scale * (1 + nod - weight*.38));
    c.rotate(nod * .46 - (phase === "error" ? .04 : 0));
    c.translate(smile ? -269 : -256, smile ? -489 : -384);
    pose(c, image, smile ? 1 : 0);
    if (blink && !smile) {
      // Register the closed eyelids to the open eyes, keeping the hair,
      // hands and laptop fixed during a short blink.
      c.save();
      c.translate(249, 182);
      c.scale(.78, .82);
      c.translate(-256, -223);
      pose(c, image, 1, mask.eyelids);
      c.restore();
    }
    if (typing) spark(c, 159 - stretch*15, 207 - 16 * stretch, 9 + 4 * stretch);
    c.restore();
  }

  function paint(c, image, m, w, h, light) {
    const { weight, radius, pose: p } = m;
    const scale = Math.min(w / 1800, h / 822);
    c.clearRect(0, 0, w, h);
    c.save();
    c.translate(w/2, h - scale * 110);
    c.scale(scale, scale);
    c.lineJoin = c.lineCap = "round";
    if (radius > 0) {
      c.beginPath();
      c.ellipse(0, -88*radius, 628*radius, 88*radius, 0, 0, tau);
      c.lineWidth = 2.5;
      c.strokeStyle = light ? "#6c60ae50" : "#acbaff45";
      c.stroke();
    }
    c.translate(p.x * radius, p.y * radius);
    ellipse(c, 0, 0, 150 - 70*weight, 14, light ? "#44397330" : "#00031c63");
    const throwing = m.busy && m.lap < .09 && weight < .54;
    const k = Math.min(1, weight / .54);
    const x = mix(-120, p.starX - p.x, k) + (throwing ? 58 * Math.sin(Math.PI * k) : 0);
    const target = mix(-116, p.starY - p.y, k) - (throwing ? 4 : 225) * Math.sin(Math.PI * k);
    const y = Math.min(39 - p.y * radius, target);
    if (weight && (m.busy || m.celebrate)) {
      const r = 19 + 40*k;
      const stageY = y + p.y*radius;
      const halo = Math.min(r*1.8, 711 + stageY, 109 - stageY, 899 - Math.abs(x + p.x*radius));
      const g = c.createRadialGradient(x, y, 1, x, y, halo);
      g.addColorStop(0, light ? "#7973fc75" : "#78cbff8a");
      g.addColorStop(1, "#8382ff00");
      ellipse(c, x, y, halo, halo, g);
      spark(c, x, y, r);
      if (radius > 0) {
        spark(c, x - p.cos * 76, y + p.sin * 71 + 16, radius * 15);
        spark(c, x - p.cos * 105, y + p.sin * 99 - 8, radius * 8);
      }
    }
    if (weight < .24) {
      sit(c, image, m);
      if (m.busy && !weight) spark(c, -120, -116, 28);
    } else if (m.celebrate && weight < .62) {
      // Only long completed replies get the little catch. Never celebrate
      // a cancel, error, or an answer that arrived before take-off.
      const jump = Math.sin(Math.PI * (weight - .24) / .38);
      c.translate(0, -67 * jump);
      c.scale(1.09, 1.09);
      c.translate(-257, -450);
      pose(c, image, 6);
    } else if (throwing && weight < .50) {
      c.scale(1.1, 1 + .11 * Math.sin((weight-.24)*10));
      c.translate(-241,-455);
      pose(c, image, 7, mask.throw);
    } else if (weight < .43) {
      c.scale(1, .94 + .06 * Math.sin((weight - .24) * 16.5));
      c.translate(-249, -487);
      pose(c, image, 5);
    } else run(c, image, p);
    c.restore();
  }

  root.GeminiPaint = { paint };
})(globalThis);
