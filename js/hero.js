// The picture on the home page: 395 dots, one per student in the grade-risk project.
// The same dots rearrange into a monogram, a histogram and a scatter plot.
"use strict";
{
  const canvas = document.getElementById("dots");
  const ctx = canvas.getContext("2d");
  const caption = document.getElementById("dots-caption");
  const buttons = [...document.querySelectorAll("[data-view]")];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const PASS_MARK = 10;
  const captions = {
    monogram: "Each dot is one student in the grade-risk project. Pick a view and the same 395 dots become a chart.",
    grades: "Final maths grades from 0 to 20. The red dots are the 130 students below the pass mark of 10. Look at the tall column at zero.",
    absences: "Absences against final grade. Every one of the 38 students with a final grade of zero has zero recorded absences, which looks like missing data.",
  };
  const dots = STUDENTS.map(([absences, grade]) => ({ absences, grade, x: 0, y: 0, tx: 0, ty: 0 }));
  const pointer = { x: -999, y: -999 };
  let view = "monogram", width = 0, height = 0, radius = 4, frame = 0;

  // Draw "ZI" off screen, then pick evenly spaced points that land on the letters
  function monogramPoints() {
    const w = Math.round(width), h = Math.round(height);
    const off = document.createElement("canvas");
    off.width = w;
    off.height = h;
    const pen = off.getContext("2d", { willReadFrequently: true });
    pen.font = `900 ${Math.min(w * 0.72, h * 0.95)}px "Red Hat Display", sans-serif`;
    pen.textAlign = "center";
    pen.textBaseline = "middle";
    pen.fillText("ZI", w / 2, h / 2 + h * 0.03);
    const pixels = pen.getImageData(0, 0, w, h).data;
    let points = [];
    for (let gap = 24; gap > 3 && points.length < dots.length; gap -= 0.05) {
      points = [];
      for (let y = gap / 2; y < h; y += gap) {
        for (let x = gap / 2; x < w; x += gap) {
          if (pixels[(Math.floor(y) * w + Math.floor(x)) * 4 + 3] > 128) points.push([x, y]);
        }
      }
    }
    const step = points.length / dots.length;
    return dots.map((_, i) => points[Math.floor(i * step)] || [w / 2, h / 2]);
  }

  function setTargets() {
    const left = 34, right = 24, top = 30, bottom = 54;
    const plotW = width - left - right, plotH = height - top - bottom;
    if (view === "monogram") {
      monogramPoints().forEach(([x, y], i) => { dots[i].tx = x; dots[i].ty = y; });
    } else if (view === "grades") {
      const column = plotW / 21, size = column / 3, seen = {};
      for (const dot of dots) {
        const n = seen[dot.grade] = (seen[dot.grade] ?? -1) + 1;
        dot.tx = left + dot.grade * column + (n % 3 + 0.5) * size;
        dot.ty = height - bottom - (Math.floor(n / 3) + 0.5) * Math.min(size * 1.3, plotH / 20);
      }
    } else {
      dots.forEach((dot, i) => {
        dot.tx = left + (dot.absences / 75) * plotW + (i * 7 % 11) - 5;
        dot.ty = top + (1 - dot.grade / 20) * plotH + (i * 5 % 9) - 4;
      });
    }
    radius = view === "grades" ? Math.min(4.5, plotW / 21 / 6 * 0.86) : Math.min(5, width / 120);
  }

  function drawAxis() {
    if (view === "monogram") return;
    ctx.fillStyle = "#1d2b33";
    ctx.font = '14px "Red Hat Text", sans-serif';
    const y = height - 30;
    const plotW = width - 58;
    ctx.fillRect(34, height - 50, plotW, 1);
    ctx.textAlign = "center";
    if (view === "grades") {
      for (const g of [0, 5, 10, 15, 20]) ctx.fillText(g, 34 + (g + 0.5) * plotW / 21, y);
      ctx.fillText("Final grade", width / 2, height - 8);
    } else {
      for (const a of [0, 25, 50, 75]) ctx.fillText(a, 34 + a / 75 * plotW, y);
      ctx.fillText("Absences", width / 2, height - 8);
      for (const g of [0, 10, 20]) ctx.fillText(g, 14, 35 + (1 - g / 20) * (height - 84));
      ctx.textAlign = "left";
      ctx.fillText("Final grade", 6, 14);
    }
  }

  function draw() {
    ctx.clearRect(0, 0, width, height);
    drawAxis();
    for (const dot of dots) {
      ctx.fillStyle = view !== "monogram" && dot.grade < PASS_MARK ? "#c8553d" : "#0f6b70";
      ctx.beginPath();
      ctx.arc(dot.x, dot.y, radius, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function step() {
    let moving = false;
    for (const dot of dots) {
      let goalX = dot.tx, goalY = dot.ty;
      const dx = dot.tx - pointer.x, dy = dot.ty - pointer.y;
      const distance = Math.hypot(dx, dy);
      if (view === "monogram" && distance < 80) {
        const push = (80 - distance) * 0.6 / (distance || 1);
        goalX += dx * push;
        goalY += dy * push;
      }
      dot.x += (goalX - dot.x) * 0.12;
      dot.y += (goalY - dot.y) * 0.12;
      if (Math.abs(goalX - dot.x) + Math.abs(goalY - dot.y) > 0.2) moving = true;
    }
    draw();
    frame = moving ? requestAnimationFrame(step) : 0; // stop when every dot has arrived
  }

  function animate() {
    if (still) {
      for (const dot of dots) { dot.x = dot.tx; dot.y = dot.ty; }
      draw();
    } else if (!frame) {
      frame = requestAnimationFrame(step);
    }
  }

  function resize() {
    const box = canvas.getBoundingClientRect();
    if (!box.width || !box.height) return;
    const first = width === 0;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    width = box.width;
    height = box.height;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    setTargets();
    for (const dot of dots) {
      dot.x = first && !still ? Math.random() * width : dot.tx;
      dot.y = first && !still ? Math.random() * height : dot.ty;
    }
    draw();
    animate();
  }

  for (const button of buttons) {
    button.addEventListener("click", () => {
      view = button.dataset.view;
      for (const other of buttons) other.setAttribute("aria-pressed", String(other === button));
      caption.textContent = captions[view];
      setTargets();
      animate();
    });
  }
  canvas.addEventListener("pointermove", (event) => {
    if (still) return;
    const box = canvas.getBoundingClientRect();
    pointer.x = event.clientX - box.left;
    pointer.y = event.clientY - box.top;
    animate();
  });
  canvas.addEventListener("pointerleave", () => {
    pointer.x = pointer.y = -999;
    animate();
  });
  new ResizeObserver(resize).observe(canvas);
  document.fonts.load('900 40px "Red Hat Display"').then(resize, () => {});
}
