import { lstatSync } from 'node:fs';

export const evidenceDir = 'data/evidence/2026-11-26';

export function historicalInputOptions() {
  if (lstatSync(evidenceDir, { throwIfNoEntry: false })) return {};
  const message = 'Missing ignored historical inputs directory. Run from the repository root with authorized inputs.';
  if (process.env.REQUIRE_HISTORICAL_INPUTS === '1') throw new Error(message);
  return { skip: message };
}
