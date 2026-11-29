import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { certRungs } from "../src/lib/academy/certgraph/pages";

writeFileSync(join(__dirname, "../src/lib/academy/certgraph/cert-rungs.json"), JSON.stringify(certRungs(), null, 1) + "\n");
