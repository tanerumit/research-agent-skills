import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

function usage() {
  console.error(
    "Usage: node skills/excalidraw/scripts/wrap-obsidian-excalidraw.mjs <scene.excalidraw> [output.excalidraw.md]"
  );
}

const input = process.argv[2];
const output = process.argv[3] || input?.replace(/\.excalidraw$/i, ".excalidraw.md");

if (!input || !output) {
  usage();
  process.exit(2);
}

if (path.relative(input, output) === "") {
  console.error(`Name another output file: writing ${output} would replace the source drawing.`);
  process.exit(2);
}

const scene = JSON.parse(fs.readFileSync(input, "utf8"));
if (scene.type !== "excalidraw") {
  throw new Error(`Expected scene.type === "excalidraw", got ${scene.type}`);
}
if (!Array.isArray(scene.elements) || scene.elements.length === 0) {
  throw new Error("Expected a non-empty scene.elements array");
}

// The plugin is installed in the vault, which need not be the current folder.
const pluginDirs = [".", process.env.BRAIN_ROOT || "."].map((root) =>
  path.join(root, ".obsidian/plugins/obsidian-excalidraw-plugin")
);
const pluginDir = pluginDirs.find((dir) => fs.existsSync(path.join(dir, "main.js")));
if (!pluginDir) {
  console.error("Excalidraw plugin not found: run this from the vault, or set BRAIN_ROOT to it.");
  process.exit(1);
}
const pluginMain = path.join(pluginDir, "main.js");
const pluginManifest = path.join(pluginDir, "manifest.json");
const pluginVersion = fs.existsSync(pluginManifest)
  ? JSON.parse(fs.readFileSync(pluginManifest, "utf8")).version
  : null;

if (pluginVersion) {
  scene.source = `https://github.com/zsviczian/obsidian-excalidraw-plugin/releases/tag/${pluginVersion}`;
}

const main = fs.readFileSync(pluginMain, "utf8");
// Extract the self-contained LZString IIFE. We slice the IIFE itself
// (`var LZString=function(){…return i}();`) and re-export it, rather than
// relying on the plugin's UMD tail or a neighbouring declaration as the end
// boundary — that boundary drifts between plugin releases (e.g. `const
// unpackExcalidraw` moved ahead of the compressor in 2.25.2, breaking the
// prior `indexOf("const unpackExcalidraw", start)` lookup). The IIFE close
// `return i}();` is stable across releases.
const start = main.indexOf("var LZString=function(){");
const endMarker = "return i}();";
const endAt = main.indexOf(endMarker, start);
if (start < 0 || endAt < 0) {
  throw new Error("Could not locate LZString compressor in Obsidian Excalidraw plugin main.js");
}
const compressorSrc =
  main.slice(start, endAt + endMarker.length) + "\nmodule.exports = LZString;";

const sandbox = { module: { exports: {} }, exports: {} };
vm.runInNewContext(compressorSrc, sandbox);
const LZString = sandbox.module.exports;
if (typeof LZString.compressToBase64 !== "function") {
  throw new Error("LZString compressor did not expose compressToBase64");
}

const compressed = LZString.compressToBase64(JSON.stringify(scene));
// The plugin stores the payload chunked at 256 chars, one chunk per line,
// separated by blank lines (see references/file-format.md).
const chunked = compressed.match(/.{1,256}/g).join("\n\n");
const fence = "`".repeat(3);
const wrapped = [
  "---",
  "",
  "excalidraw-plugin: parsed",
  "tags: [excalidraw]",
  "",
  "---",
  "==Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document.==",
  "",
  "# Excalidraw Data",
  "",
  "## Text Elements",
  "",
  "## Element Links",
  "",
  "## Embedded Files",
  "%%",
  "## Drawing",
  `${fence}compressed-json`,
  chunked,
  fence,
  "%%",
  "",
].join("\n");

fs.mkdirSync(path.dirname(output), { recursive: true });
fs.writeFileSync(output, wrapped, "utf8");
console.log(output);
