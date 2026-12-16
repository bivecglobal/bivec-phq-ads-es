import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { scorePhqGad } from "./phq_gad_scorer.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const golden = JSON.parse(fs.readFileSync(path.join(__dirname, "golden_test_vectors.json"), "utf8"));

const keys = [
  "phq9_score", "phq9_band", "phq8_score", "phq8_band", "phq2_score",
  "gad7_score", "gad7_band", "gad2_score",
  "phq_ads_16_score", "phq_ads_16_band", "phq_ads_15_score", "phq_ads_15_band",
  "item9_crisis_alert"
];

let passed = 0;
const failures = [];
for (const vec of golden) {
  const got = scorePhqGad(vec.phq_items, vec.gad_items, vec.mode);
  const exp = vec.expected;
  let ok = true;
  for (const k of keys) {
    if (got[k] !== exp[k]) {
      ok = false;
      failures.push({ id: vec.id, key: k, expected: exp[k], got: got[k] });
    }
  }
  if (ok) passed++;
}

console.log(`[JS PARITY] ${passed}/${golden.length} Golden Vectors matched with 0.0000 tolerance.`);
if (failures.length) {
  console.error("FAILURES:", JSON.stringify(failures, null, 2));
  process.exit(1);
}
