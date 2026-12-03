// Encurlink: envia o link para a API e mostra a lista na tela.

const form = document.getElementById("form");
const errorEl = document.getElementById("error");
const resultEl = document.getElementById("result");
const resultLink = document.getElementById("result-link");
const resultCopy = document.getElementById("result-copy");
const resultQr = document.getElementById("result-qr");
const resultDownload = document.getElementById("result-download");
const listEl = document.getElementById("list");

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

async function copy(text, button) {
  try {
    await navigator.clipboard.writeText(text);
    button.textContent = "Copiado!";
  } catch {
    button.textContent = "Copie manualmente";
  }
  setTimeout(() => (button.textContent = "Copiar"), 2000);
}

// Desenha o QR code no canvas, com a margem branca que os leitores precisam.
function drawQr(canvas, text) {
  const qr = new QR.QRCode(-1, QR.levels.M);
  qr.addData(text);
  qr.make();

  const count = qr.getModuleCount();
  const scale = 12;
  const margin = 4;
  canvas.width = canvas.height = (count + margin * 2) * scale;

  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#0a0a0a";
  for (let row = 0; row < count; row++) {
    for (let col = 0; col < count; col++) {
      if (qr.isDark(row, col)) {
        ctx.fillRect((col + margin) * scale, (row + margin) * scale, scale, scale);
      }
    }
  }
}

function showResult(link) {
  resultLink.textContent = link.short_url.replace(/^https?:\/\//, "");
  resultLink.href = link.short_url;
  drawQr(resultQr, link.short_url);
  resultDownload.href = resultQr.toDataURL("image/png");
  resultDownload.download = "encurlink-" + link.code + ".png";
  resultCopy.textContent = "Copiar";
  resultEl.hidden = false;
}

function renderLink(link) {
  const row = el("div", "item");

  const info = el("div", "item__info");
  const short = el("a", "item__name", link.short_url.replace(/^https?:\/\//, ""));
  short.href = link.short_url;
  short.target = "_blank";
  short.rel = "noopener";
  info.append(short, el("span", "item__desc", link.url));

  const side = el("div", "item__side");
  const label = link.clicks === 1 ? " clique" : " cliques";
  const button = el("button", "pill", "Copiar");
  button.type = "button";
  button.addEventListener("click", () => copy(link.short_url, button));
  const qrButton = el("button", "pill", "QR code");
  qrButton.type = "button";
  qrButton.addEventListener("click", () => {
    showResult(link);
    resultEl.scrollIntoView({ block: "center" });
  });

  const actions = el("div", "item__actions");
  actions.append(qrButton, button);
  side.append(el("span", "item__clicks", link.clicks + label), actions);

  row.append(info, side);
  return row;
}

async function loadLinks() {
  try {
    const response = await fetch("/api/links");
    if (!response.ok) throw new Error("HTTP " + response.status);
    const links = await response.json();
    if (links.length) listEl.replaceChildren(...links.map(renderLink));
    else listEl.replaceChildren(el("p", "empty", "Nenhum link ainda. Encurte o primeiro!"));
  } catch (error) {
    listEl.replaceChildren(el("p", "empty", "Não foi possível carregar os links."));
    console.error(error);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = form.querySelector(".button");
  button.disabled = true;
  errorEl.textContent = "";
  resultEl.hidden = true;

  try {
    const response = await fetch("/api/links", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    const data = await response.json();
    if (!response.ok) {
      errorEl.textContent = data.error;
      return;
    }
    showResult(data);
    form.reset();
    loadLinks();
  } catch (error) {
    errorEl.textContent = "Falha de conexão. Tente novamente.";
    console.error(error);
  } finally {
    button.disabled = false;
  }
});

resultCopy.addEventListener("click", () => copy(resultLink.href, resultCopy));

// Atualiza a contagem de cliques ao voltar para a aba.
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) loadLinks();
});

loadLinks();
