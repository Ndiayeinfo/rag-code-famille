/**
 * Charge le worker PDF.js dans le thread principal pour éviter
 * le fetch runtime de /assets/pdf.worker*.mjs (problématique avec nginx + module workers).
 */
import * as pdfjsWorker from "pdfjs-dist/build/pdf.worker.min.mjs";

if (typeof globalThis !== "undefined") {
  globalThis.pdfjsWorker = pdfjsWorker;
}
