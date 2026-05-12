import streamlit as st
import streamlit.components.v1 as components

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Flappy Bird",
    page_icon="🐦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Hide default Streamlit chrome ─────────────────────────────────────────────
st.markdown(
    """
    <style>
        #MainMenu, footer, header { visibility: hidden; }
        .block-container { padding-top: 1rem; padding-bottom: 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🐦 Flappy Bird")
st.caption("Press **Space / ↑** or tap the canvas to flap. Don't hit the pipes!")

# ── Full game as a self-contained HTML string ─────────────────────────────────
GAME_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Flappy Bird</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: #1a1a2e;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100vh;
    font-family: 'Segoe UI', sans-serif;
    overflow: hidden;
  }
  canvas {
    border-radius: 12px;
    box-shadow: 0 0 40px rgba(100, 200, 255, 0.25);
    cursor: pointer;
    display: block;
  }
  #score-badge {
    position: absolute;
    top: 12px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(0,0,0,0.45);
    color: #fff;
    font-size: 28px;
    font-weight: 700;
    padding: 4px 22px;
    border-radius: 20px;
    pointer-events: none;
    letter-spacing: 2px;
  }
</style>
</head>
<body>

<div style="position:relative; display:inline-block;">
  <canvas id="c"></canvas>
  <div id="score-badge">0</div>
</div>

<script>
// ── Canvas setup ──────────────────────────────────────────────────────────────
const canvas  = document.getElementById('c');
const ctx     = canvas.getContext('2d');
const badge   = document.getElementById('score-badge');

const W = 400, H = 600;
canvas.width  = W;
canvas.height = H;

// ── Constants ─────────────────────────────────────────────────────────────────
const GRAVITY       = 0.45;
const JUMP          = -9.5;
const PIPE_W        = 58;
const PIPE_GAP      = 155;
const PIPE_SPEED    = 2.6;
const PIPE_INTERVAL = 90;   // frames between pipe spawns
const GROUND_H      = 70;
const BIRD_R        = 16;   // collision radius

// ── Colour palette ────────────────────────────────────────────────────────────
const SKY_TOP    = '#74b9ff';
const SKY_BOT    = '#0984e3';
const GROUND_COL = '#6ab04c';
const DIRT_COL   = '#c0a06a';
const PIPE_FILL  = '#27ae60';
const PIPE_EDGE  = '#1e8449';
const PIPE_CAP   = '#2ecc71';

// ── State ─────────────────────────────────────────────────────────────────────
let state, bird, pipes, score, hiScore, frameCount, particles;

function resetGame(start = false) {
  state      = start ? 'idle' : 'idle';
  bird       = { x: 90, y: H / 2 - 30, vy: 0, angle: 0, frame: 0 };
  pipes      = [];
  score      = 0;
  frameCount = 0;
  particles  = [];
  badge.textContent = '0';
}

// persistent hi-score across page refreshes
try { hiScore = parseInt(localStorage.getItem('fbird_hi') || '0'); }
catch(e) { hiScore = 0; }

resetGame(true);

// ── Input ─────────────────────────────────────────────────────────────────────
function flap() {
  if (state === 'idle') {
    state = 'playing';
  }
  if (state === 'playing') {
    bird.vy = JUMP;
    spawnParticles(bird.x, bird.y, '#fff', 6);
  }
  if (state === 'dead') {
    resetGame();
  }
}

document.addEventListener('keydown', e => {
  if (e.code === 'Space' || e.code === 'ArrowUp') { e.preventDefault(); flap(); }
});
canvas.addEventListener('pointerdown', e => { e.preventDefault(); flap(); });

// ── Particle helpers ──────────────────────────────────────────────────────────
function spawnParticles(x, y, color, count) {
  for (let i = 0; i < count; i++) {
    particles.push({
      x, y,
      vx: (Math.random() - 0.5) * 4,
      vy: (Math.random() - 0.5) * 4 - 2,
      life: 1,
      r: Math.random() * 4 + 2,
      color
    });
  }
}

// ── Pipe factory ──────────────────────────────────────────────────────────────
function addPipe() {
  const minY = 80;
  const maxY = H - GROUND_H - PIPE_GAP - 80;
  const topH = Math.random() * (maxY - minY) + minY;
  pipes.push({ x: W + 10, topH, scored: false });
}

// ── Drawing helpers ───────────────────────────────────────────────────────────
function drawBackground() {
  const grad = ctx.createLinearGradient(0, 0, 0, H - GROUND_H);
  grad.addColorStop(0, SKY_TOP);
  grad.addColorStop(1, SKY_BOT);
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H - GROUND_H);

  // clouds
  ctx.fillStyle = 'rgba(255,255,255,0.55)';
  [[60,80,40],[160,50,30],[280,90,50],[340,60,35]].forEach(([cx,cy,r]) => {
    ctx.beginPath();
    ctx.arc(cx, cy, r,      0, Math.PI*2);
    ctx.arc(cx+r*0.6, cy-5, r*0.7, 0, Math.PI*2);
    ctx.arc(cx+r*1.2, cy,   r*0.8, 0, Math.PI*2);
    ctx.fill();
  });
}

function drawGround() {
  ctx.fillStyle = GROUND_COL;
  ctx.fillRect(0, H - GROUND_H, W, 18);
  ctx.fillStyle = DIRT_COL;
  ctx.fillRect(0, H - GROUND_H + 18, W, GROUND_H - 18);
  // grass tufts
  ctx.fillStyle = '#5a9a3c';
  for (let i = 0; i < W; i += 16) {
    ctx.fillRect(i, H - GROUND_H, 8, 6);
  }
}

function drawPipe(pipe) {
  const botY  = pipe.topH + PIPE_GAP;
  const botH  = H - GROUND_H - botY;
  const capH  = 24;
  const capW  = PIPE_W + 10;
  const capX  = pipe.x - 5;

  // helper to draw one section
  function section(x, y, w, h) {
    ctx.fillStyle = PIPE_FILL;
    ctx.fillRect(x, y, w, h);
    // highlight
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.fillRect(x + 6, y, 10, h);
    // edge
    ctx.strokeStyle = PIPE_EDGE;
    ctx.lineWidth = 2.5;
    ctx.strokeRect(x, y, w, h);
  }
  function cap(x, y, w, h) {
    ctx.fillStyle = PIPE_CAP;
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = PIPE_EDGE;
    ctx.lineWidth = 2.5;
    ctx.strokeRect(x, y, w, h);
  }

  // top pipe
  section(pipe.x, 0, PIPE_W, pipe.topH - capH);
  cap(capX, pipe.topH - capH, capW, capH);

  // bottom pipe
  cap(capX, botY, capW, capH);
  section(pipe.x, botY + capH, PIPE_W, botH - capH);
}

function drawBird() {
  ctx.save();
  ctx.translate(bird.x, bird.y);
  ctx.rotate(bird.angle);

  // Body
  ctx.fillStyle = '#f9ca24';
  ctx.beginPath();
  ctx.ellipse(0, 0, BIRD_R + 2, BIRD_R, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = '#e55039';
  ctx.lineWidth = 2;
  ctx.stroke();

  // Wing
  const wingFlap = Math.sin(bird.frame * 0.3) * 5;
  ctx.fillStyle = '#f0932b';
  ctx.beginPath();
  ctx.ellipse(-4, 4 + wingFlap, 9, 5, -0.4, 0, Math.PI * 2);
  ctx.fill();

  // Eye
  ctx.fillStyle = '#fff';
  ctx.beginPath();
  ctx.arc(8, -4, 6, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#2d3436';
  ctx.beginPath();
  ctx.arc(9, -4, 3, 0, Math.PI * 2);
  ctx.fill();
  // gleam
  ctx.fillStyle = '#fff';
  ctx.beginPath();
  ctx.arc(10, -5, 1.2, 0, Math.PI * 2);
  ctx.fill();

  // Beak
  ctx.fillStyle = '#e17055';
  ctx.beginPath();
  ctx.moveTo(14, -1);
  ctx.lineTo(22, 1);
  ctx.lineTo(14, 4);
  ctx.closePath();
  ctx.fill();

  ctx.restore();
}

function drawParticles() {
  particles.forEach(p => {
    ctx.globalAlpha = p.life;
    ctx.fillStyle   = p.color;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
    ctx.fill();
  });
  ctx.globalAlpha = 1;
}

function drawOverlay() {
  if (state === 'idle') {
    ctx.fillStyle = 'rgba(0,0,0,0.35)';
    ctx.fillRect(0, 0, W, H);

    // Title card
    ctx.save();
    ctx.fillStyle = 'rgba(255,255,255,0.9)';
    roundRect(ctx, W/2 - 110, H/2 - 95, 220, 170, 16);
    ctx.fill();
    ctx.fillStyle = '#2d3436';
    ctx.font = 'bold 32px Segoe UI';
    ctx.textAlign = 'center';
    ctx.fillText('🐦 Flappy Bird', W/2, H/2 - 50);
    ctx.font = '17px Segoe UI';
    ctx.fillStyle = '#636e72';
    ctx.fillText('Tap / Space / ↑ to flap', W/2, H/2 - 14);
    ctx.fillStyle = '#0984e3';
    ctx.font = 'bold 16px Segoe UI';
    ctx.fillText('▶  Click to start', W/2, H/2 + 30);
    if (hiScore > 0) {
      ctx.font = '14px Segoe UI';
      ctx.fillStyle = '#b2bec3';
      ctx.fillText(`Best: ${hiScore}`, W/2, H/2 + 58);
    }
    ctx.restore();
  }

  if (state === 'dead') {
    ctx.fillStyle = 'rgba(0,0,0,0.45)';
    ctx.fillRect(0, 0, W, H);

    ctx.save();
    ctx.fillStyle = 'rgba(255,255,255,0.93)';
    roundRect(ctx, W/2 - 120, H/2 - 110, 240, 200, 18);
    ctx.fill();

    ctx.textAlign = 'center';
    ctx.fillStyle = '#e55039';
    ctx.font = 'bold 30px Segoe UI';
    ctx.fillText('Game Over', W/2, H/2 - 65);

    ctx.fillStyle = '#2d3436';
    ctx.font = 'bold 20px Segoe UI';
    ctx.fillText(`Score: ${score}`, W/2, H/2 - 28);

    ctx.fillStyle = '#0984e3';
    ctx.font = 'bold 18px Segoe UI';
    ctx.fillText(`Best: ${hiScore}`, W/2, H/2 + 6);

    if (score >= hiScore && score > 0) {
      ctx.fillStyle = '#f9ca24';
      ctx.font = 'bold 15px Segoe UI';
      ctx.fillText('🏆 New High Score!', W/2, H/2 + 34);
    }

    ctx.fillStyle = '#27ae60';
    roundRect(ctx, W/2 - 70, H/2 + 52, 140, 38, 10);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.font = 'bold 17px Segoe UI';
    ctx.fillText('▶  Play Again', W/2, H/2 + 77);

    ctx.restore();
  }
}

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y,     x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x,     y + h, x,     y + h - r);
  ctx.lineTo(x,     y + r);
  ctx.quadraticCurveTo(x,     y,     x + r, y);
  ctx.closePath();
}

// ── Collision check ───────────────────────────────────────────────────────────
function circleRect(cx, cy, cr, rx, ry, rw, rh) {
  const nearX = Math.max(rx, Math.min(cx, rx + rw));
  const nearY = Math.max(ry, Math.min(cy, ry + rh));
  const dx = cx - nearX, dy = cy - nearY;
  return dx * dx + dy * dy <= (cr - 3) * (cr - 3);   // -3 = forgiveness pixels
}

function checkCollisions() {
  // ground / ceiling
  if (bird.y + BIRD_R >= H - GROUND_H || bird.y - BIRD_R <= 0) return true;

  for (const p of pipes) {
    // top pipe body
    if (circleRect(bird.x, bird.y, BIRD_R, p.x, 0, PIPE_W, p.topH)) return true;
    // top pipe cap
    if (circleRect(bird.x, bird.y, BIRD_R, p.x - 5, p.topH - 24, PIPE_W + 10, 24)) return true;
    // bottom pipe cap
    const botY = p.topH + PIPE_GAP;
    if (circleRect(bird.x, bird.y, BIRD_R, p.x - 5, botY, PIPE_W + 10, 24)) return true;
    // bottom pipe body
    if (circleRect(bird.x, bird.y, BIRD_R, p.x, botY + 24, PIPE_W, H - GROUND_H - botY - 24)) return true;
  }
  return false;
}

// ── Main loop ─────────────────────────────────────────────────────────────────
function update() {
  if (state !== 'playing') return;

  frameCount++;
  bird.frame++;

  // physics
  bird.vy    += GRAVITY;
  bird.y     += bird.vy;
  bird.angle  = Math.min(Math.max(bird.vy * 0.045, -0.4), 1.2);

  // spawn pipes
  if (frameCount % PIPE_INTERVAL === 0) addPipe();

  // move pipes & score
  for (const p of pipes) {
    p.x -= PIPE_SPEED;
    if (!p.scored && p.x + PIPE_W < bird.x) {
      p.scored = true;
      score++;
      badge.textContent = score;
      spawnParticles(bird.x, bird.y - 30, '#f9ca24', 10);
      if (score > hiScore) {
        hiScore = score;
        try { localStorage.setItem('fbird_hi', hiScore); } catch(e) {}
      }
    }
  }

  // cull off-screen pipes
  pipes = pipes.filter(p => p.x > -PIPE_W - 20);

  // particles
  particles.forEach(p => {
    p.x    += p.vx;
    p.y    += p.vy;
    p.vy   += 0.15;
    p.life -= 0.06;
  });
  particles = particles.filter(p => p.life > 0);

  // collision
  if (checkCollisions()) {
    state = 'dead';
    spawnParticles(bird.x, bird.y, '#e55039', 20);
  }
}

function draw() {
  drawBackground();
  pipes.forEach(drawPipe);
  drawGround();
  drawParticles();
  drawBird();
  drawOverlay();
}

function loop() {
  update();
  draw();
  requestAnimationFrame(loop);
}

loop();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=640, scrolling=False)
