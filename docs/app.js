"use strict";

const MESSAGE = "Hola, quisiera pedir un costillar.";
const TEMPLATE_URL = "../plantilla.png";
const QR_BOX = { x: 2225, y: 4457, width: 450, height: 450 };

const form = document.querySelector("#qr-form");
const phoneInput = document.querySelector("#phone");
const phoneError = document.querySelector("#phone-error");
const generateButton = document.querySelector("#generate-button");
const resultEmpty = document.querySelector("#result-empty");
const resultReady = document.querySelector("#result-ready");
const resultImage = document.querySelector("#result-image");
const downloadLink = document.querySelector("#download-link");
const qrRenderer = document.querySelector("#qr-renderer");
let currentImageUrl;

function normalizeArgentinePhone(input) {
  let digits = input.replace(/\D/g, "");

  if (digits.startsWith("00")) {
    digits = digits.slice(2);
  }

  if (digits.startsWith("54")) {
    digits = digits.slice(2);
    if (digits.startsWith("9")) {
      digits = digits.slice(1);
    }
  }

  if (digits.startsWith("0")) {
    digits = digits.slice(1);
  }

  if (digits.length === 12) {
    digits = digits.replace(/^(\d{2,4})15(?=\d{6,8}$)/, "$1");
  }

  if (!/^(?:11\d{8}|[2-4]\d{9})$/.test(digits)) {
    throw new Error("Ingresá un teléfono argentino válido con código de área y 10 dígitos.");
  }

  return `549${digits}`;
}

function makeWhatsAppUrl(phone) {
  return `https://wa.me/${phone}?text=${encodeURIComponent(MESSAGE).replace(/%20/g, "+")}`;
}

function createQrCanvas(data) {
  if (typeof QRCode === "undefined") {
    throw new Error("No se pudo cargar el generador de QR. Revisá tu conexión e intentá de nuevo.");
  }

  qrRenderer.replaceChildren();
  new QRCode(qrRenderer, {
    text: data,
    width: QR_BOX.width,
    height: QR_BOX.height,
    colorDark: "#000000",
    colorLight: "#ffffff",
    correctLevel: QRCode.CorrectLevel.M,
  });

  const qrCanvas = qrRenderer.querySelector("canvas");
  if (!qrCanvas) {
    throw new Error("No se pudo generar el código QR.");
  }

  return qrCanvas;
}

function loadTemplate() {
  return new Promise((resolve, reject) => {
    const template = new Image();
    template.onload = () => resolve(template);
    template.onerror = () => reject(new Error("No se pudo cargar la plantilla del afiche."));
    template.src = TEMPLATE_URL;
  });
}

async function composePoster(phone) {
  const [template, qrCanvas] = await Promise.all([
    loadTemplate(),
    Promise.resolve(createQrCanvas(makeWhatsAppUrl(phone))),
  ]);
  const canvas = document.createElement("canvas");
  canvas.width = template.naturalWidth;
  canvas.height = template.naturalHeight;

  const context = canvas.getContext("2d");
  if (!context) {
    throw new Error("Este navegador no permite componer la imagen.");
  }

  context.drawImage(template, 0, 0);
  context.drawImage(qrCanvas, QR_BOX.x, QR_BOX.y, QR_BOX.width, QR_BOX.height);

  return new Promise((resolve, reject) => {
    canvas.toBlob((blob) => {
      if (blob) {
        resolve(blob);
      } else {
        reject(new Error("No se pudo preparar la imagen para descargar."));
      }
    }, "image/png");
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  phoneError.hidden = true;
  phoneError.textContent = "";

  let phone;
  try {
    phone = normalizeArgentinePhone(phoneInput.value);
  } catch (error) {
    phoneError.textContent = error.message;
    phoneError.hidden = false;
    phoneInput.focus();
    return;
  }

  generateButton.disabled = true;
  generateButton.firstElementChild.textContent = "Generando…";

  try {
    const blob = await composePoster(phone);
    if (currentImageUrl) {
      URL.revokeObjectURL(currentImageUrl);
    }
    currentImageUrl = URL.createObjectURL(blob);
    resultImage.src = currentImageUrl;
    downloadLink.href = currentImageUrl;
    resultEmpty.hidden = true;
    resultReady.hidden = false;
  } catch (error) {
    phoneError.textContent = error.message;
    phoneError.hidden = false;
  } finally {
    generateButton.disabled = false;
    generateButton.firstElementChild.textContent = "Generar imagen";
  }
});
