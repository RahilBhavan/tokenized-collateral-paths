import assert from 'node:assert/strict';
import { lstatSync, readFileSync } from 'node:fs';
import test from 'node:test';

const evidenceDir = 'data/evidence/2026-11-26';
const privateInputs = { skip: lstatSync(evidenceDir, { throwIfNoEntry: false })
  ? false : `Missing ignored historical inputs directory ${evidenceDir}/` };
const snapshot = () => JSON.parse(readFileSync(`${evidenceDir}/supplemental-evm-rpc.json`, 'utf8'));

test('STRCon uses the whole-token calculated feed with a fixed USDC leg', privateInputs, async () => {
  const { run } = await import('./supplemental.mjs');
  const { report: { strcon } } = await run(snapshot());
  assert.equal(strcon.marketId, '0xd4143355064409f31e6ce4f2ca2355df6a9359f620d4db3e8d7131d3b98c3034');
  assert.equal(strcon.loanPerCollateral, '105.28525135');
  assert.equal(strcon.path.price, 10528525135n * 10n ** 16n);
  assert.equal(strcon.path.issuer.sValue, 1073295574329814516n);
  assert.equal(strcon.path.issuer.driftBps, 200);
  assert.equal(strcon.path.issuer.cooldownSeconds, 86400);
});

test('all three Midnight keys price their exact stock slot and the distinct USDC slot', privateInputs, async () => {
  const { run } = await import('./supplemental.mjs');
  const { report: { midnight } } = await run(snapshot());
  assert.deepEqual(midnight.map(market => [
    market.marketId.slice(0, 12), market.maturity, market.collateralParams[1].symbol,
    market.collateralParams[1].loanPerCollateral,
  ]), [
    ['0x0309374bf4', 1798210800n, 'METAc', '611.74189967'],
    ['0xc5a22d34eb', 1806073200n, 'METAc', '611.74189967'],
    ['0xd49ed98637', 1806073200n, 'SPCXc', '129.185'],
  ]);
  for (const { collateralParams: [usdc, stock] } of midnight) {
    assert.equal(usdc.symbol, 'USDC');
    assert.equal(usdc.lltv, 980000000000000000n);
    assert.equal(usdc.loanPerCollateral, '1');
    assert.equal(usdc.path.price, 10n ** 36n);
    assert.equal(stock.lltv, 625000000000000000n);
    assert.equal(stock.path.price, stock.path.base.feeds[0].answer * 10n ** 26n);
  }
  assert.equal(midnight[0].collateralParams[1].oracle, midnight[1].collateralParams[1].oracle);
});

test('supplemental replay rejects a missing price response', privateInputs, async () => {
  const { run } = await import('./supplemental.mjs');
  const altered = snapshot();
  delete altered.chains[8453].calls['0x9079857a2b5fffc3d87052b11b866a185b4a6483/0xa035b1fe'];
  await assert.rejects(run(altered), /Missing pinned response/);
});
