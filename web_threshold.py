import base64
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import cv2
import numpy as np

PORT = int(os.environ.get("PORT", "8000"))
DEFAULT_IMAGE_PATH = "cartao.jpg"

THRESH_TYPES = {
    "THRESH_BINARY": cv2.THRESH_BINARY,
    "THRESH_BINARY_INV": cv2.THRESH_BINARY_INV,
    "THRESH_TRUNC": cv2.THRESH_TRUNC,
    "THRESH_TOZERO": cv2.THRESH_TOZERO,
    "THRESH_TOZERO_INV": cv2.THRESH_TOZERO_INV,
}

ADAPTIVE_METHODS = {
    "ADAPTIVE_THRESH_MEAN_C": cv2.ADAPTIVE_THRESH_MEAN_C,
    "ADAPTIVE_THRESH_GAUSSIAN_C": cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
}

MORPH_SHAPES = {
    "MORPH_ELLIPSE": cv2.MORPH_ELLIPSE,
    "MORPH_RECT": cv2.MORPH_RECT,
    "MORPH_CROSS": cv2.MORPH_CROSS,
}

MORPH_OPS = {
    "NONE": None,
    "MORPH_OPEN": cv2.MORPH_OPEN,
    "MORPH_CLOSE": cv2.MORPH_CLOSE,
    "OPEN_CLOSE": "OPEN_CLOSE",
    "ERODE": "ERODE",
    "DILATE": "DILATE",
}

HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>OpenCV Threshold Playground — OMR Study</title>
  <style>
    :root {
      --bg: #0f172a;
      --panel: #1e293b;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #38bdf8;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 24px;
    }
    header {
      max-width: 1200px;
      margin: 0 auto 20px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    h1 { margin: 0; font-size: 1.4rem; }
    .subtitle { color: var(--muted); font-size: 0.9rem; margin-top: 4px; }
    .layout {
      max-width: 1200px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 340px 1fr;
      gap: 20px;
      align-items: start;
    }
    @media (max-width: 900px) {
      .layout { grid-template-columns: 1fr; }
    }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }
    .control-group {
      margin-bottom: 16px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }
    .control-group:last-child { border-bottom: none; margin-bottom: 0; padding-bottom: 0; }
    label.row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.9rem;
      margin-bottom: 6px;
    }
    .badge {
      background: #0f172a;
      border: 1px solid var(--border);
      color: var(--accent);
      padding: 2px 8px;
      border-radius: 6px;
      font-family: ui-monospace, monospace;
      font-size: 0.85rem;
    }
    input[type="range"] {
      width: 100%;
      accent-color: var(--accent);
      cursor: pointer;
    }
    select, input[type="file"] {
      width: 100%;
      padding: 8px 10px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: #0f172a;
      color: var(--text);
      font-size: 0.9rem;
    }
    .tabs {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-bottom: 16px;
    }
    .tab-btn {
      padding: 9px 12px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: #0f172a;
      color: var(--muted);
      cursor: pointer;
      font-weight: 600;
    }
    .tab-btn.active {
      background: var(--accent);
      color: #0f172a;
      border-color: var(--accent);
    }
    .checkbox-row {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.9rem;
      margin-top: 8px;
      cursor: pointer;
    }
    .images-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }
    @media (max-width: 700px) {
      .images-grid { grid-template-columns: 1fr; }
    }
    .img-box {
      background: #0f172a;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px;
      text-align: center;
    }
    .img-box h3 {
      margin: 0 0 10px;
      font-size: 0.95rem;
      color: var(--muted);
    }
    .img-box img {
      max-width: 100%;
      max-height: 520px;
      border-radius: 6px;
      object-fit: contain;
    }
    pre {
      margin: 16px 0 0;
      background: #0f172a;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      overflow-x: auto;
      font-size: 0.85rem;
      color: #e2e8f0;
    }
    .hidden { display: none; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>OpenCV Threshold Playground</h1>
      <div class="subtitle">Etapa 2 — Pré-processamento (Global vs Adaptativo + Gaussian Blur)</div>
    </div>
    <div>
      <input type="file" id="imageInput" accept="image/*" title="Testar com outra imagem" />
    </div>
  </header>

  <main class="layout">
    <section class="card">
      <div class="tabs">
        <button class="tab-btn active" id="tabGlobal" type="button">Global</button>
        <button class="tab-btn" id="tabAdaptive" type="button">Adaptativo</button>
      </div>

      <div class="control-group">
        <label class="row" for="blurSize">
          <span>Gaussian Blur (kernel)</span>
          <span class="badge" id="blurSizeVal">1 (desligado)</span>
        </label>
        <input type="range" id="blurSize" min="1" max="21" step="2" value="1" />
      </div>

      <div id="globalControls">
        <div class="control-group">
          <label class="row" for="thresh">
            <span>Limiar (thresh)</span>
            <span class="badge" id="threshVal">127</span>
          </label>
          <input type="range" id="thresh" min="0" max="255" step="1" value="127" />
          <label class="checkbox-row">
            <input type="checkbox" id="useOtsu" />
            <span>Usar Otsu automático (THRESH_OTSU)</span>
          </label>
        </div>

        <div class="control-group">
          <label class="row" for="maxval">
            <span>Valor máximo (maxval)</span>
            <span class="badge" id="maxvalVal">255</span>
          </label>
          <input type="range" id="maxval" min="0" max="255" step="1" value="255" />
        </div>

        <div class="control-group">
          <label class="row" for="threshType"><span>Tipo de Threshold</span></label>
          <select id="threshType">
            <option value="THRESH_BINARY">THRESH_BINARY</option>
            <option value="THRESH_BINARY_INV">THRESH_BINARY_INV</option>
            <option value="THRESH_TRUNC">THRESH_TRUNC</option>
            <option value="THRESH_TOZERO">THRESH_TOZERO</option>
            <option value="THRESH_TOZERO_INV">THRESH_TOZERO_INV</option>
          </select>
        </div>
      </div>

      <div id="adaptiveControls" class="hidden">
        <div class="control-group">
          <label class="row" for="adaptiveMethod"><span>Método Adaptativo</span></label>
          <select id="adaptiveMethod">
            <option value="ADAPTIVE_THRESH_GAUSSIAN_C">ADAPTIVE_THRESH_GAUSSIAN_C</option>
            <option value="ADAPTIVE_THRESH_MEAN_C">ADAPTIVE_THRESH_MEAN_C</option>
          </select>
        </div>

        <div class="control-group">
          <label class="row" for="adaptiveType"><span>Tipo</span></label>
          <select id="adaptiveType">
            <option value="THRESH_BINARY_INV">THRESH_BINARY_INV</option>
            <option value="THRESH_BINARY">THRESH_BINARY</option>
          </select>
        </div>

        <div class="control-group">
          <label class="row" for="blockSize">
            <span>blockSize (vizinhança ímpar)</span>
            <span class="badge" id="blockSizeVal">11</span>
          </label>
          <input type="range" id="blockSize" min="3" max="99" step="2" value="11" />
        </div>

        <div class="control-group">
          <label class="row" for="cVal">
            <span>Constante C</span>
            <span class="badge" id="cValBadge">2</span>
          </label>
          <input type="range" id="cVal" min="-30" max="50" step="1" value="2" />
        </div>
      </div>

      <div class="control-group">
        <label class="row" for="morphOp"><span>Morfologia (pós-threshold)</span></label>
        <select id="morphOp">
          <option value="NONE">Desligado</option>
          <option value="MORPH_OPEN">MORPH_OPEN (remove ruído)</option>
          <option value="MORPH_CLOSE">MORPH_CLOSE (fecha buracos)</option>
          <option value="OPEN_CLOSE">OPEN + CLOSE (padrão OMR)</option>
          <option value="ERODE">Erode (erosão)</option>
          <option value="DILATE">Dilate (dilatação)</option>
        </select>
      </div>

      <div id="morphControls" class="hidden">
        <div class="control-group">
          <label class="row" for="morphShape"><span>Formato do Kernel</span></label>
          <select id="morphShape">
            <option value="MORPH_ELLIPSE">MORPH_ELLIPSE (recomendado)</option>
            <option value="MORPH_RECT">MORPH_RECT</option>
            <option value="MORPH_CROSS">MORPH_CROSS</option>
          </select>
        </div>

        <div class="control-group">
          <label class="row" for="morphSize">
            <span>Tamanho do Kernel</span>
            <span class="badge" id="morphSizeVal">3x3</span>
          </label>
          <input type="range" id="morphSize" min="3" max="15" step="2" value="3" />
        </div>

        <div class="control-group">
          <label class="row" for="morphIter">
            <span>Iterações</span>
            <span class="badge" id="morphIterVal">1</span>
          </label>
          <input type="range" id="morphIter" min="1" max="5" step="1" value="1" />
        </div>
      </div>
    </section>

    <section class="card">
      <div class="images-grid">
        <div class="img-box">
          <h3>Original (Grayscale)</h3>
          <img id="originalImg" src="/original" alt="Imagem original" />
        </div>
        <div class="img-box">
          <h3 id="resultTitle">Resultado (Threshold)</h3>
          <img id="resultImg" alt="Resultado do threshold" />
        </div>
      </div>
      <pre id="codePreview"></pre>
    </section>
  </main>

  <script>
    const state = {
      mode: "global",
      imageBase64: null,
    };

    const els = {
      tabGlobal: document.getElementById("tabGlobal"),
      tabAdaptive: document.getElementById("tabAdaptive"),
      globalControls: document.getElementById("globalControls"),
      adaptiveControls: document.getElementById("adaptiveControls"),
      blurSize: document.getElementById("blurSize"),
      blurSizeVal: document.getElementById("blurSizeVal"),
      thresh: document.getElementById("thresh"),
      threshVal: document.getElementById("threshVal"),
      useOtsu: document.getElementById("useOtsu"),
      maxval: document.getElementById("maxval"),
      maxvalVal: document.getElementById("maxvalVal"),
      threshType: document.getElementById("threshType"),
      adaptiveMethod: document.getElementById("adaptiveMethod"),
      adaptiveType: document.getElementById("adaptiveType"),
      blockSize: document.getElementById("blockSize"),
      blockSizeVal: document.getElementById("blockSizeVal"),
      cVal: document.getElementById("cVal"),
      cValBadge: document.getElementById("cValBadge"),
      morphOp: document.getElementById("morphOp"),
      morphControls: document.getElementById("morphControls"),
      morphShape: document.getElementById("morphShape"),
      morphSize: document.getElementById("morphSize"),
      morphSizeVal: document.getElementById("morphSizeVal"),
      morphIter: document.getElementById("morphIter"),
      morphIterVal: document.getElementById("morphIterVal"),
      imageInput: document.getElementById("imageInput"),
      originalImg: document.getElementById("originalImg"),
      resultImg: document.getElementById("resultImg"),
      resultTitle: document.getElementById("resultTitle"),
      codePreview: document.getElementById("codePreview"),
    };

    let inFlight = false;
    let pending = false;

    function syncLabels() {
      const b = Number(els.blurSize.value);
      els.blurSizeVal.textContent = b === 1 ? "1 (desligado)" : `${b}x${b}`;
      els.threshVal.textContent = els.useOtsu.checked ? "auto (Otsu)" : els.thresh.value;
      els.thresh.disabled = els.useOtsu.checked;
      els.maxvalVal.textContent = els.maxval.value;
      els.blockSizeVal.textContent = els.blockSize.value;
      els.cValBadge.textContent = els.cVal.value;
      const morphActive = els.morphOp.value !== "NONE";
      els.morphControls.classList.toggle("hidden", !morphActive);
      els.morphSizeVal.textContent = `${els.morphSize.value}x${els.morphSize.value}`;
      els.morphIterVal.textContent = els.morphIter.value;
    }

    async function updatePreview() {
      syncLabels();
      if (inFlight) {
        pending = true;
        return;
      }
      inFlight = true;
      try {
        const payload = {
          mode: state.mode,
          blurSize: Number(els.blurSize.value),
          thresh: Number(els.thresh.value),
          maxval: Number(els.maxval.value),
          threshType: els.threshType.value,
          useOtsu: els.useOtsu.checked,
          adaptiveMethod: els.adaptiveMethod.value,
          adaptiveType: els.adaptiveType.value,
          blockSize: Number(els.blockSize.value),
          C: Number(els.cVal.value),
          morphOp: els.morphOp.value,
          morphShape: els.morphShape.value,
          morphSize: Number(els.morphSize.value),
          morphIter: Number(els.morphIter.value),
          imageBase64: state.imageBase64,
        };

        const res = await fetch("/process", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (data.error) {
          els.codePreview.textContent = `Erro: ${data.error}`;
          return;
        }
        els.resultImg.src = `data:image/png;base64,${data.processedImage}`;
        if (data.otsuValue !== null && els.useOtsu.checked && state.mode === "global") {
          els.threshVal.textContent = `${Math.round(data.otsuValue)} (Otsu)`;
        }
        els.codePreview.textContent = data.codeSnippet;
      } finally {
        inFlight = false;
        if (pending) {
          pending = false;
          updatePreview();
        }
      }
    }

    function setMode(mode) {
      state.mode = mode;
      const isGlobal = mode === "global";
      els.tabGlobal.classList.toggle("active", isGlobal);
      els.tabAdaptive.classList.toggle("active", !isGlobal);
      els.globalControls.classList.toggle("hidden", !isGlobal);
      els.adaptiveControls.classList.toggle("hidden", isGlobal);
      els.resultTitle.textContent = isGlobal ? "Resultado (Threshold Global)" : "Resultado (Threshold Adaptativo)";
      updatePreview();
    }

    els.tabGlobal.addEventListener("click", () => setMode("global"));
    els.tabAdaptive.addEventListener("click", () => setMode("adaptive"));

    [
      els.blurSize,
      els.thresh,
      els.useOtsu,
      els.maxval,
      els.threshType,
      els.adaptiveMethod,
      els.adaptiveType,
      els.blockSize,
      els.cVal,
      els.morphOp,
      els.morphShape,
      els.morphSize,
      els.morphIter,
    ].forEach((el) => el.addEventListener("input", updatePreview));

    els.imageInput.addEventListener("change", (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        state.imageBase64 = reader.result;
        els.originalImg.src = reader.result;
        updatePreview();
      };
      reader.readAsDataURL(file);
    });

    updatePreview();
  </script>
</body>
</html>
"""


def encode_png_base64(img: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", img)
    if not ok:
        raise ValueError("Falha ao codificar imagem em PNG.")
    return base64.b64encode(buf.tobytes()).decode("ascii")


def load_image(image_base64: str | None) -> np.ndarray:
    if image_base64:
        _, encoded = image_base64.split(",", 1) if "," in image_base64 else ("", image_base64)
        raw = np.frombuffer(base64.b64decode(encoded), dtype=np.uint8)
        img = cv2.imdecode(raw, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError("Imagem enviada inválida.")
        return img

    img = cv2.imread(DEFAULT_IMAGE_PATH, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Não foi possível abrir '{DEFAULT_IMAGE_PATH}'.")
    return img


class ThresholdHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/original":
            try:
                img = load_image(None)
                ok, buf = cv2.imencode(".png", img)
                if not ok:
                    raise ValueError("Falha ao codificar imagem original.")
                data = buf.tobytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})
            return

        self.send_response(404)
        self.end_headers()

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/process":
            self.send_response(404)
            self.end_headers()
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))

            img = load_image(payload.get("imageBase64"))
            blur_size = max(1, int(payload.get("blurSize", 1)))
            if blur_size % 2 == 0:
                blur_size += 1

            lines = ['img = cv2.imread("cartao.jpg", cv2.IMREAD_GRAYSCALE)']
            working = img
            if blur_size > 1:
                working = cv2.GaussianBlur(working, (blur_size, blur_size), 0)
                lines.append(f"img = cv2.GaussianBlur(img, ({blur_size}, {blur_size}), 0)")

            mode = payload.get("mode", "global")
            otsu_value = None

            if mode == "adaptive":
                method_name = payload.get("adaptiveMethod", "ADAPTIVE_THRESH_GAUSSIAN_C")
                type_name = payload.get("adaptiveType", "THRESH_BINARY_INV")
                block_size = max(3, int(payload.get("blockSize", 11)))
                if block_size % 2 == 0:
                    block_size += 1
                c_val = int(payload.get("C", 2))

                method = ADAPTIVE_METHODS.get(method_name, cv2.ADAPTIVE_THRESH_GAUSSIAN_C)
                t_type = THRESH_TYPES.get(type_name, cv2.THRESH_BINARY_INV)
                result = cv2.adaptiveThreshold(working, 255, method, t_type, block_size, c_val)
                lines.append(
                    f"thresh = cv2.adaptiveThreshold(img, 255, cv2.{method_name}, "
                    f"cv2.{type_name}, {block_size}, {c_val})"
                )
            else:
                thresh_val = int(payload.get("thresh", 127))
                max_val = int(payload.get("maxval", 255))
                type_name = payload.get("threshType", "THRESH_BINARY")
                use_otsu = bool(payload.get("useOtsu", False))

                flags = THRESH_TYPES.get(type_name, cv2.THRESH_BINARY)
                flag_expr = f"cv2.{type_name}"
                if use_otsu:
                    flags |= cv2.THRESH_OTSU
                    flag_expr += " + cv2.THRESH_OTSU"
                    thresh_val = 0

                otsu_value, result = cv2.threshold(working, thresh_val, max_val, flags)
                lines.append(f"_, thresh = cv2.threshold(img, {thresh_val}, {max_val}, {flag_expr})")

            morph_op = payload.get("morphOp", "NONE")
            if morph_op in MORPH_OPS and morph_op != "NONE":
                shape_name = payload.get("morphShape", "MORPH_ELLIPSE")
                shape = MORPH_SHAPES.get(shape_name, cv2.MORPH_ELLIPSE)
                morph_size = max(3, int(payload.get("morphSize", 3)))
                if morph_size % 2 == 0:
                    morph_size += 1
                morph_iter = max(1, min(5, int(payload.get("morphIter", 1))))

                kernel = cv2.getStructuringElement(shape, (morph_size, morph_size))
                lines.append(
                    f"kernel = cv2.getStructuringElement(cv2.{shape_name}, ({morph_size}, {morph_size}))"
                )

                if morph_op == "OPEN_CLOSE":
                    result = cv2.morphologyEx(result, cv2.MORPH_OPEN, kernel, iterations=morph_iter)
                    result = cv2.morphologyEx(result, cv2.MORPH_CLOSE, kernel, iterations=morph_iter)
                    lines.append(
                        f"thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations={morph_iter})"
                    )
                    lines.append(
                        f"thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations={morph_iter})"
                    )
                elif morph_op == "ERODE":
                    result = cv2.erode(result, kernel, iterations=morph_iter)
                    lines.append(f"thresh = cv2.erode(thresh, kernel, iterations={morph_iter})")
                elif morph_op == "DILATE":
                    result = cv2.dilate(result, kernel, iterations=morph_iter)
                    lines.append(f"thresh = cv2.dilate(thresh, kernel, iterations={morph_iter})")
                else:
                    op_flag = MORPH_OPS[morph_op]
                    result = cv2.morphologyEx(result, op_flag, kernel, iterations=morph_iter)
                    lines.append(
                        f"thresh = cv2.morphologyEx(thresh, cv2.{morph_op}, kernel, iterations={morph_iter})"
                    )

            self._send_json(
                200,
                {
                    "processedImage": encode_png_base64(result),
                    "codeSnippet": "\n".join(lines),
                    "otsuValue": otsu_value,
                },
            )
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), ThresholdHandler)
    print(f"Threshold Playground rodando em: http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando servidor...")
        server.server_close()
