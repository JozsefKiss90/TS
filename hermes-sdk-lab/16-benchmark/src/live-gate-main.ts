import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { parseArgs } from "node:util";
import { AdrRefSchema } from "./benchmark.js";
import { gate, LiveBaselineSchema, LiveSeriesSchema, promoteLive } from "./live-baseline.js";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    promote: { type: "boolean" }, adr: { type: "string" },
    "new-failure-frequency": { type: "string" }, output: { type: "string" },
  },
});
const read = (file: string): unknown => JSON.parse(readFileSync(file, "utf8"));
if (!values.promote) {
  if (positionals.length !== 2) throw new Error("usage: pnpm live-gate <live-baseline.json> <series.json>");
  const verdict = gate(LiveBaselineSchema.parse(read(positionals[0]!)), LiveSeriesSchema.parse(read(positionals[1]!)));
  console.log(verdict.ok ? "PASSED live gate" : `REFUSED: ${verdict.reasons.join(", ")}`);
  process.exitCode = verdict.ok ? 0 : 1;
} else {
  if (positionals.length !== 3 || !values.adr || !values.output ||
      values["new-failure-frequency"] === undefined || !values["new-failure-frequency"].trim()) {
    throw new Error("usage: pnpm live-gate --promote --adr docs/adr/NNNN-name.md --new-failure-frequency <0..1> --output <new-live-baseline.json> <series1.json> <series2.json> <series3.json>");
  }
  const files = positionals.map((file) => resolve(file));
  if (new Set(files).size !== 3) throw new Error("promotion requires three distinct series files");
  const adr = AdrRefSchema.parse(values.adr);
  const result = promoteLive({
    series: files.map((file) => LiveSeriesSchema.parse(read(file))),
    adr,
    adrText: readFileSync(resolve(import.meta.dirname, "../../../", adr), "utf8"),
    newFailureFrequency: Number(values["new-failure-frequency"]),
  });
  if (!result.ok) {
    console.log(`REFUSED promotion: ${result.reason}`);
    process.exitCode = 1;
  } else {
    // Exclusive create: never overwrite the fake baseline or any existing evidence.
    writeFileSync(values.output, `${JSON.stringify(result.baseline, null, 2)}\n`, { flag: "wx" });
    console.log(`PROMOTED live baseline: ${values.output}`);
  }
}
