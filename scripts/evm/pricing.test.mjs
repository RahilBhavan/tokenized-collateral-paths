import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { zeroAddress } from 'viem';
import { evidenceDir, historicalInputOptions } from './historical-inputs.mjs';
import { borrowMark, priceRatio, v2Price, v2Scale, wholeTokenQuote } from './pricing.mjs';

const privateInputs = historicalInputOptions();
const snapshot = () => JSON.parse(readFileSync(`${evidenceDir}/evm-pricing-rpc.json`, 'utf8'));

test('a missing fixture directory skips in public mode and fails in strict mode', () => {
  const cwd = mkdtempSync(join(tmpdir(), 'pricing-fixtures-'));
  try {
    const helper = new URL('./historical-inputs.mjs', import.meta.url).href;
    const script = `import { historicalInputOptions } from ${JSON.stringify(helper)};
console.log(historicalInputOptions().skip);`;
    for (const [mode, status] of [['0', 0], ['1', 1]]) {
      const result = spawnSync(process.execPath, ['--input-type=module', '--eval', script], {
        cwd,
        env: { ...process.env, REQUIRE_HISTORICAL_INPUTS: mode },
        encoding: 'utf8',
      });
      assert.ifError(result.error);
      assert.equal(result.status, status, result.stdout + result.stderr);
      assert.match(mode === '1' ? result.stderr : result.stdout, /Missing ignored historical inputs directory/);
    }
  } finally {
    rmSync(cwd, { recursive: true });
  }
});

test('Morpho uses loan base units per collateral base unit, scaled by 1e36', () => {
  assert.equal(wholeTokenQuote(381825n * 10n ** 21n, 18, 6), '381.825');
  assert.equal(wholeTokenQuote(35508359116n * 10n ** 26n, 8, 6), '355.08359116');
});

test('V2 multiplies collateral feeds and conversion and divides by the quote equivalents', () => {
  const base = { sample: 100n, feeds: [{ decimals: 2 }, { decimals: 1 }] };
  const quote = { sample: 10n, feeds: [{ decimals: 2 }, null] };
  const scale = v2Scale(8, 6, base, quote);
  assert.equal(scale, 10n ** 32n);
  const value = v2Price(scale, 120n, 20n, [250n, 12n], [125n, 1n]);
  assert.equal(wholeTokenQuote(value, 8, 6), '1.44');
});

test('session mark uses a downward haircut and a lower usable pool quote', () => {
  const wad = 10n ** 18n;
  assert.equal(wholeTokenQuote(borrowMark(150n * wad, 145n * wad, 200n, 8, 6), 8, 6), '142.1');
  assert.equal(wholeTokenQuote(borrowMark(150n * wad, 0n, 200n, 8, 6), 8, 6), '147');
});

test('reserve ratio divides by the debt USD quote', () => {
  assert.equal(priceRatio(15153047041n, 8, 99987619n, 8), '151.54923372');
});

test('offline replay covers every EVM market and reserve at its pinned block', privateInputs, async () => {
  const { run } = await import('./read.mjs');
  const { report } = await run(snapshot());
  const { morpho, aave, regularSession } = report;
  assert.equal(new Set(morpho.map(row => row.marketId)).size, 15);
  assert.equal(aave.reserves.length, 9);
  assert.equal(new Set(aave.reserves.map(reserve => reserve.feed.address)).size, 9);
  assert.equal(aave.sourceSelectorRole, 400n);
  const equities = aave.reserves.filter(reserve => reserve.label !== 'USDC');
  assert.equal(equities.length, 8);
  assert.ok(equities.every(reserve => reserve.issuer.oraclePaused === false));
  assert.ok(equities.every(reserve => reserve.decimals === 8));
  const usdc = aave.reserves.find(reserve => reserve.label === 'USDC');
  assert.equal(usdc.decimals, 6);
  assert.equal(usdc.feed.cap, 104000000n);
  assert.equal(usdc.price, 99987619n);

  const adapters = morpho.filter(row => row.pattern === 'v2');
  assert.equal(adapters.length, 9);
  for (const row of adapters) {
    const reserve = equities.find(item => item.label === row.pair.split('/')[0]);
    assert.equal(row.path.base.feeds[0].address, reserve.feed.address);
    assert.equal(row.loanPerCollateral, reserve.usdPerToken);
    assert.deepEqual(row.path.quote.feeds, [null, null]);
    assert.equal(row.path.base.vault, zeroAddress);
    assert.equal(row.path.quote.vault, zeroAddress);
  }

  const selectors = morpho.filter(row => row.pattern === 'selector');
  assert.equal(selectors.length, 4);
  assert.deepEqual([...new Set(selectors.map(row =>
    `${row.path.challengeSeconds}/${row.path.healingSeconds}`))].sort(),
  ['259200/86400', '7200/28800']);
  assert.ok(selectors.every(row => row.loanPerCollateral === '381.825'));
  assert.ok(selectors.every(row => row.path.deviationThreshold === 2n * 10n ** 16n));
  assert.ok(selectors.every(row => row.path.issuer.sValue === 10n ** 18n));

  const unresolved = morpho.filter(row => row.pattern === 'unresolved');
  assert.equal(unresolved.length, 1);
  const nvda = equities.find(reserve => reserve.label === 'NVDAc');
  assert.equal(unresolved[0].path.price, nvda.price * 10n ** 34n / usdc.price);

  const holiday = morpho.find(row => row.pattern === 'aftermarket');
  assert.equal(holiday.loanPerCollateral, null);
  assert.equal(holiday.path.priceRevert.errorName, 'PoolTooThin');
  assert.equal(holiday.path.quote.session, 5);
  assert.equal(holiday.path.quote.multiplier, nvda.issuer.multiplier);
  assert.equal(regularSession.marketId, holiday.marketId);
  assert.equal(regularSession.loanPerCollateral, '143.58419809');
  assert.equal(regularSession.path.quote.haircutBps, 0n);
});

test('replay fails closed on a missing response or changed block hash', privateInputs, async () => {
  const { run } = await import('./read.mjs');
  const altered = snapshot();
  const calls = altered.chains[1].calls;
  delete calls[Object.keys(calls)[0]];
  await assert.rejects(run(altered), /Missing pinned response/);
  altered.chains[1].anchor.hash = altered.chains[8453].anchor.hash;
  await assert.rejects(run(altered), { code: 'ERR_ASSERTION' });
});
