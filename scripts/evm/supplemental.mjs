import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { encodeFunctionResult, encodePacked, keccak256, parseAbi, toFunctionSelector, zeroAddress } from 'viem';
import { morphoMarket, ondoMultiplier } from './read.mjs';
import { v2, wholeTokenQuote } from './pricing.mjs';
import { endpoints, pinnedReader } from './rpc.mjs';

const folder = 'data/evidence/2026-11-26';
const json = name => JSON.parse(readFileSync(`${folder}/${name}.json`, 'utf8'));
const { contracts } = json('supplemental-evm-sources');
const profiles = json('evm-pricing-sources');
const { strconRead } = json('morpho-coverage');
const midnight = json('midnight-coverage');
const anchors = json('morpho-rpc').anchors;
const symbols = new Map(Object.entries(json('issuer-identities').coinbase.baseRegistry.data)
  .map(([symbol, token]) => [token.toLowerCase(), symbol]));
const marketCall = 'toMarket(bytes32)';
const marketAbi = `${marketCall} view returns ((uint256 chainId, address midnight, address loanToken, (address token, uint256 lltv, uint256 liquidationCursor, address oracle)[] collateralParams, uint256 maturity, uint256 rcfThreshold, address enterGate, address liquidatorGate))`;
const oraclePriceScale = 10n ** 36n;

function v2Source(address, chain) {
  const source = contracts[address.toLowerCase()];
  assert.equal(source?.chain, chain);
  assert.equal(source.contract, 'MorphoChainlinkOracleV2');
  assert.equal(source.runtimeMatch, 'exact_match');
}

function assertFixedLoan(path) {
  assert.equal(path.base.vault, zeroAddress);
  assert.equal(path.quote.vault, zeroAddress);
  assert.deepEqual(path.quote.feeds, [null, null]);
  assert.equal(path.base.feeds[1], null);
}

async function strcon(read) {
  const [target] = strconRead.params.request.params;
  const [id] = strconRead.params.arguments;
  const route = { chain: 1, market_id: id, route_id: target.to.toLowerCase(),
    collateral: 'STRCon', debt: 'USDC' };
  const oracleProfiles = Object.fromEntries(Object.entries(contracts)
    .filter(([, source]) => source.chain === 1)
    .map(([address, source]) => [address, { chain: source.chain, pattern: 'v2' }]));
  const report = await morphoMarket(route, read, strconRead, oracleProfiles);
  v2Source(report.oracle, route.chain);
  assertFixedLoan(report.path);
  assert.ok(report.path.base.feeds[0]);
  report.path.issuer = await ondoMultiplier(read, report.collateral);
  return report;
}

async function midnightMarkets(read) {
  const core = midnight.pin.core.toLowerCase();
  assert.equal(contracts[core].contract, 'Midnight');
  const markets = [];
  // Eligibility is replayed independently by check_coverage.py. Indexed depth
  // narrows the candidate set here, and keyed coverage checks the final join.
  for (const item of midnight.exactMatches.filter(row => BigInt(row.lend_depth ?? 0) > 0n)) {
    const marketId = item.market_id;
    const key = `${core}/${toFunctionSelector(marketCall)}${marketId.slice(2)}`;
    const { result } = midnight.pin.calls[key];
    const initHash = keccak256(`0x600b380380600b5f395ff3${result.slice(2)}`);
    assert.equal(keccak256(encodePacked(['uint8', 'address', 'uint256', 'bytes32'],
      [255, core, 0n, initHash])), marketId);
    const market = await read(core, marketAbi, [marketId]);
    assert.equal(encodeFunctionResult({ abi: parseAbi([`function ${marketAbi}`]), result: market }), result);
    assert.equal(market.chainId, 8453n);
    assert.equal(market.midnight.toLowerCase(), core);
    assert.equal(market.loanToken.toLowerCase(), item.loan_token.toLowerCase());
    assert.equal(market.maturity, BigInt(item.maturity));
    assert.equal(market.enterGate, zeroAddress);
    assert.equal(market.liquidatorGate, zeroAddress);
    assert.equal(market.maturity > BigInt(anchors[8453].timestamp), true);
    assert.deepEqual(market.collateralParams.map(slot => ({
      token: slot.token.toLowerCase(), lltv: slot.lltv.toString(),
      liquidation_cursor: slot.liquidationCursor.toString(), oracle: slot.oracle.toLowerCase(),
    })), item.collaterals.map(slot => ({ ...slot, token: slot.token.toLowerCase(),
      oracle: slot.oracle.toLowerCase() })));
    const loanDecimals = await read(market.loanToken, 'decimals() view returns (uint8)');
    const slots = [];
    for (const slot of market.collateralParams) {
      const isLoanToken = slot.token === market.loanToken;
      const symbol = isLoanToken ? 'USDC' : symbols.get(slot.token.toLowerCase());
      assert.ok(symbol, `Unknown collateral token ${slot.token}`);
      const decimals = await read(slot.token, 'decimals() view returns (uint8)');
      v2Source(slot.oracle, 8453);
      const path = await v2(read, slot.oracle, decimals, loanDecimals);
      assertFixedLoan(path);
      if (isLoanToken) {
        assert.deepEqual(path.base.feeds, [null, null]);
        assert.equal(path.price, oraclePriceScale);
      } else {
        assert.equal(path.base.feeds[0].address.toLowerCase(), profiles.aave.feeds[symbol]);
        const [multiplier, oraclePaused] = await read(profiles.b20Registry,
          'getOracleParams(address) view returns (uint256,bool)', [slot.token]);
        path.issuer = { multiplier, oraclePaused };
      }
      slots.push({ ...slot, symbol, decimals, path,
        loanPerCollateral: wholeTokenQuote(path.price, decimals, loanDecimals) });
    }
    assert.equal(slots.filter(slot => slot.token !== market.loanToken).length, 1);
    markets.push({ ...market, marketId, core, loanDecimals, oraclePriceScale,
      collateralParams: slots });
  }
  return markets;
}

export async function run(recorded) {
  assert.deepEqual(strconRead.anchor, anchors[1]);
  assert.deepEqual(midnight.pin.anchor, anchors[8453]);
  const report = {};
  const chains = {};
  for (const [chain, label, collect] of [[1, 'strcon', strcon], [8453, 'midnight', midnightMarkets]]) {
    const anchor = anchors[chain];
    if (recorded) assert.deepEqual(recorded.chains[chain].anchor, anchor);
    const { read, finish } = await pinnedReader(chain, anchor, recorded?.chains[chain].calls);
    report[label] = await collect(read);
    chains[chain] = { endpoint: endpoints[chain], anchor, calls: finish() };
  }
  report.anchors = anchors;
  return { report, snapshot: { asOf: '2026-11-26', chains } };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [mode, ...rest] = process.argv.slice(2);
  if (rest.length || (mode !== '--capture' && mode !== '--replay')) {
    throw new Error('Run node <path>/supplemental.mjs --capture or --replay from the repository root');
  }
  const { report, snapshot } = await run(mode === '--replay' ? json('supplemental-evm-rpc') : undefined);
  console.log(JSON.stringify(mode === '--capture' ? snapshot : report, (_, field) =>
    typeof field === 'bigint' ? field.toString() : field, 2));
}
