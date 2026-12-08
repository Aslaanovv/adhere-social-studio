import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const STUDIO_ROOT = path.resolve(__dirname, "..");
const PORT = Number(process.env.PORT || 5173);

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".mp4": "video/mp4",
  ".pdf": "application/pdf",
  ".zip": "application/zip",
  ".md": "text/markdown; charset=utf-8",
};

const server = http.createServer((req, res) => {
  try {
    const method = (req.method || "GET").toUpperCase();
    const urlObj = new URL(req.url || "/", "http://0.0.0.0");
    let reqPath = decodeURIComponent(urlObj.pathname);

    // Explicit iframe & proxy-friendly headers for *.e2b.app
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS");
    res.setHeader("Access-Control-Allow-Headers", "Range, Content-Type");
    res.setHeader("Content-Security-Policy", "frame-ancestors *");
    res.setHeader("Cache-Control", "no-cache");

    if (method === "OPTIONS") {
      res.writeHead(204);
      res.end();
      return;
    }

    if (reqPath === "/favicon.ico") {
      res.writeHead(204);
      res.end();
      return;
    }

    let filePath;
    if (reqPath === "/" || reqPath === "/index.html") {
      filePath = path.join(__dirname, "index.html");
    } else {
      const safeRel = path.normalize(reqPath).replace(/^(\.\.(\/|\\|$))+/, "").replace(/^\/+/, "");
      filePath = path.join(STUDIO_ROOT, safeRel);
    }

    if (!filePath.startsWith(STUDIO_ROOT) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
      // SPA fallback to index.html for any unknown navigation route
      if (!path.extname(reqPath)) {
        filePath = path.join(__dirname, "index.html");
      } else {
        res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
        res.end("Not found");
        return;
      }
    }

    const stat = fs.statSync(filePath);
    const ext = path.extname(filePath).toLowerCase();
    const contentType = MIME[ext] || "application/octet-stream";

    if (urlObj.searchParams.get("download") === "1" || ext === ".zip") {
      res.setHeader("Content-Disposition", `attachment; filename="${path.basename(filePath)}"`);
    }

    const range = req.headers.range;
    if (range && ext === ".mp4") {
      const parts = range.replace(/bytes=/, "").split("-");
      const start = parseInt(parts[0], 10) || 0;
      const end = parts[1] ? parseInt(parts[1], 10) : stat.size - 1;
      const chunkSize = end - start + 1;
      res.writeHead(206, {
        "Content-Range": `bytes ${start}-${end}/${stat.size}`,
        "Accept-Ranges": "bytes",
        "Content-Length": chunkSize,
        "Content-Type": contentType,
      });
      if (method === "HEAD") {
        res.end();
      } else {
        fs.createReadStream(filePath, { start, end }).pipe(res);
      }
      return;
    }

    res.writeHead(200, {
      "Content-Type": contentType,
      "Content-Length": stat.size,
      "Accept-Ranges": "bytes",
    });

    if (method === "HEAD") {
      res.end();
      return;
    }

    fs.createReadStream(filePath).pipe(res);
  } catch (err) {
    console.error("Server error:", err);
    res.writeHead(500, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Internal Server Error");
  }
});

server.listen(PORT, "0.0.0.0", () => {
  console.log(`Adhere Social Studio ready at http://0.0.0.0:${PORT}`);
});
