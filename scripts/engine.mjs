// Runs engine commands inside its virtual environment on Windows, macOS and Linux.
// Usage: node scripts/engine.mjs setup | node scripts/engine.mjs <python module> [args]
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const engineDir = join(dirname(fileURLToPath(import.meta.url)), "..", "services", "engine");
const isWindows = process.platform === "win32";
const venvPython = join(engineDir, ".venv", isWindows ? "Scripts/python.exe" : "bin/python");

function run(command, args) {
  const result = spawnSync(command, args, { cwd: engineDir, stdio: "inherit" });
  if (result.error) console.error(result.error.message);
  if (result.status !== 0) process.exit(result.status ?? 1);
}

const args = process.argv.slice(2);

if (args[0] === "setup") {
  if (!existsSync(venvPython)) run(isWindows ? "python" : "python3", ["-m", "venv", ".venv"]);
  run(venvPython, ["-m", "pip", "install", "--quiet", "--editable", ".[dev]"]);
} else if (!existsSync(venvPython)) {
  console.error("Engine is not set up. Run: npm run setup");
  process.exit(1);
} else {
  run(venvPython, ["-m", ...args]);
}
