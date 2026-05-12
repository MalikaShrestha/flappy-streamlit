# 🐦 Flappy Bird — Streamlit Edition

A pixel-perfect Flappy Bird clone embedded inside a Streamlit app.  
The game runs in **pure vanilla JavaScript / Canvas** inside an `<iframe>` — no external libraries, no lag.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://flappy-streamlit.streamlit.app)

---

## 🎮 Controls

| Action | Input |
|--------|-------|
| Flap   | `Space` / `↑` / Click / Tap |
| Restart after death | Any of the above |

---

## 🚀 Run locally

```bash
# 1. Clone
git clone https://github.com/<your-username>/flappy-streamlit.git
cd flappy-streamlit

# 2. Install deps (Python 3.9+)
pip install -r requirements.txt

# 3. Launch
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 🏗️ Project structure

```
flappy-streamlit/
├── app.py            # Streamlit app — entire game lives here
├── requirements.txt  # streamlit only
├── .gitignore
└── README.md
```

---

## ⚙️ How it works

`app.py` uses `streamlit.components.v1.html()` to inject a self-contained HTML page that includes:

- A `<canvas>` element for rendering
- A 60 fps `requestAnimationFrame` game loop
- Physics (gravity + impulse jump)
- Procedurally generated pipes
- Particle effects on flap and score
- Persistent high-score via `localStorage`

Everything runs natively in the browser — Streamlit is only used as the host/deployment wrapper.

---

## ☁️ Deploy to Streamlit Cloud

1. Push this repo to GitHub (public).  
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.  
3. Select repo · branch `main` · main file `app.py`.  
4. Click **Deploy** — live in ~60 seconds.

---

## 📝 License

MIT
