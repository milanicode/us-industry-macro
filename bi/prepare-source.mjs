import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const dataDir = resolve(dirname(fileURLToPath(import.meta.url)), "../data");
const study = resolve(dataDir, "study.duckdb");
const site = resolve(dataDir, "site.duckdb");

if (!existsSync(study)) {
  console.error(
    "The charts need data/study.duckdb. Run uv run refresh before building the site.",
  );
  process.exit(1);
}

mkdirSync(dataDir, { recursive: true });
copyFileSync(study, site);
console.log("Charts will use the study database.");
