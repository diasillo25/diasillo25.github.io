// Local-only voting board. Run: node server.js   then open http://localhost:8787
const http = require("http"), fs = require("fs"), path = require("path");
const REF = process.env.REF_DIR || path.join(__dirname, "..", "references");
const PORT = process.env.PORT || 8787;
const FRAMES = path.join(REF, "frames"), VOTES = path.join(REF, "votes.json");

const readVotes = () => fs.existsSync(VOTES) ? JSON.parse(fs.readFileSync(VOTES, "utf8")) : {};
const list = () => !fs.existsSync(FRAMES) ? [] : fs.readdirSync(FRAMES, { withFileTypes: true })
  .filter(d => d.isDirectory()).map(d => ({ name: d.name, frames: fs.readdirSync(path.join(FRAMES, d.name)).filter(f => f.endsWith(".jpg")).sort() }))
  .sort((a, b) => b.name.startsWith("good") - a.name.startsWith("good") || a.name.localeCompare(b.name));
const send = (res, code, type, body) => { res.writeHead(code, { "Content-Type": type, "Cache-Control": "no-store" }); res.end(body); };

http.createServer((req, res) => {
  if (!/^(localhost|127\.0\.0\.1):\d+$/.test(req.headers.host || "")) return send(res, 403, "text/plain", "forbidden");
  const url = decodeURIComponent(req.url.split("?")[0]);
  if (req.method === "GET" && url === "/") return send(res, 200, "text/html; charset=utf-8", fs.readFileSync(path.join(__dirname, "board.html")));
  if (req.method === "GET" && url === "/data") return send(res, 200, "application/json", JSON.stringify({ videos: list(), votes: readVotes() }));
  const m = url.match(/^\/frames\/([\w-]+)\/(\d+\.jpg)$/);
  if (req.method === "GET" && m) {
    const f = path.join(FRAMES, m[1], m[2]);
    return fs.existsSync(f) ? send(res, 200, "image/jpeg", fs.readFileSync(f)) : send(res, 404, "text/plain", "not found");
  }
  if (req.method === "POST" && url === "/vote" && req.headers["content-type"] === "application/json") {
    let body = "";
    req.on("data", c => { body += c; if (body.length > 1e5) req.destroy(); });
    req.on("end", () => {
      try {
        const { key, vote, note } = JSON.parse(body);
        if (!/^[\w-]+\/\d+\.jpg$/.test(key) || ![null, "up", "down"].includes(vote)) throw 0;
        const v = readVotes(), text = String(note || "");
        if (vote || text.trim()) v[key] = { vote, note: text }; else delete v[key];
        fs.writeFileSync(VOTES, JSON.stringify(v, null, 2));
        send(res, 200, "application/json", "{}");
      } catch (e) { send(res, 400, "text/plain", "bad request"); }
    });
    return;
  }
  send(res, 404, "text/plain", "not found");
}).listen(PORT, "127.0.0.1", () => console.log(`Reference board: http://localhost:${PORT}`));
