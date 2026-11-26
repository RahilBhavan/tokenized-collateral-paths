import assert from 'node:assert/strict';
import { formatUnits, zeroAddress } from 'viem';

const WAD = 10n ** 18n;
const BPS = 10_000n;

export function wholeTokenQuote(price, collateralDecimals, loanDecimals) {
  return formatUnits(price, 36 + loanDecimals - collateralDecimals);
}

export function v2Price(scale, baseConversion, quoteConversion, baseFeeds, quoteFeeds) {
  const numerator = baseFeeds.reduce((value, answer) => value * answer, baseConversion);
  const denominator = quoteFeeds.reduce((value, answer) => value * answer, quoteConversion);
  return scale * numerator / denominator;
}

export function v2Scale(collateralDecimals, loanDecimals, base, quote) {
  const totalDecimals = side => side.feeds.reduce((sum, feed) => sum + (feed?.decimals ?? 0), 0);
  const exponent = 36 + loanDecimals - collateralDecimals + totalDecimals(quote) - totalDecimals(base);
  return (10n ** BigInt(exponent)) * quote.sample / base.sample;
}

export async function round(read, address) {
  const [roundId, answer, , updatedAt] = await read(address,
    'latestRoundData() view returns (uint80, int256, uint256, uint256, uint80)');
  return { address, roundId, answer, updatedAt,
    decimals: await read(address, 'decimals() view returns (uint8)'),
    description: await read(address, 'description() view returns (string)'),
  };
}

async function side(read, oracle, prefix) {
  const vault = await read(oracle, `${prefix}_VAULT() view returns (address)`);
  const sample = await read(oracle, `${prefix}_VAULT_CONVERSION_SAMPLE() view returns (uint256)`);
  const feeds = [];
  for (const index of [1, 2]) {
    const address = await read(oracle, `${prefix}_FEED_${index}() view returns (address)`);
    feeds.push(address === zeroAddress ? null : await round(read, address));
  }
  if (vault === zeroAddress) assert.equal(sample, 1n);
  const conversion = vault === zeroAddress ? 1n :
    await read(vault, 'convertToAssets(uint256) view returns (uint256)', [sample]);
  return { vault, sample, conversion, feeds };
}

export async function v2(read, oracle, collateralDecimals, loanDecimals) {
  const base = await side(read, oracle, 'BASE');
  const quote = await side(read, oracle, 'QUOTE');
  const scale = await read(oracle, 'SCALE_FACTOR() view returns (uint256)');
  assert.equal(scale, v2Scale(collateralDecimals, loanDecimals, base, quote));
  const answers = part => part.feeds.map(feed => feed?.answer ?? 1n);
  const price = await read(oracle, 'price() view returns (uint256)');
  assert.equal(price, v2Price(scale, base.conversion, quote.conversion, answers(base), answers(quote)));
  return { oracle, base, quote, scale, price };
}

export async function meta(read, oracle, collateralDecimals, loanDecimals, children) {
  const primary = await read(oracle, 'primaryOracle() view returns (address)');
  const backup = await read(oracle, 'backupOracle() view returns (address)');
  const current = await read(oracle, 'currentOracle() view returns (address)');
  assert.deepEqual([primary, backup].map(address => address.toLowerCase()), children);
  assert.ok(current === primary || current === backup);
  const primaryRoute = await v2(read, primary, collateralDecimals, loanDecimals);
  const backupRoute = await v2(read, backup, collateralDecimals, loanDecimals);
  const deviation = await read(oracle, 'getDeviation() view returns (uint256)');
  const difference = primaryRoute.price - backupRoute.price;
  assert.equal(deviation, (difference < 0n ? -difference : difference) * WAD / backupRoute.price);
  const price = await read(oracle, 'price() view returns (uint256)');
  assert.equal(price, (current === primary ? primaryRoute : backupRoute).price);
  return {
    primary: primaryRoute, backup: backupRoute, current, price, deviation,
    deviationThreshold: await read(oracle, 'deviationThreshold() view returns (uint256)'),
    challengeSeconds: await read(oracle, 'challengeTimelockDuration() view returns (uint256)'),
    healingSeconds: await read(oracle, 'healingTimelockDuration() view returns (uint256)'),
    challengeExpiresAt: await read(oracle, 'challengeExpiresAt() view returns (uint256)'),
    healingExpiresAt: await read(oracle, 'healingExpiresAt() view returns (uint256)'),
  };
}

const aftermarketErrors = [
  'error StaleFeed(uint8 session, uint256 age, uint256 budget)',
  'error SourcesDiverged(uint8 session, uint256 divergenceBps, uint256 band)',
  'error PoolTooThin(uint256 liquidityUsd, uint256 minLiquidityUsd)',
  'error MarketHalted(uint256 multiplier)',
  'error InvalidFeedAnswer(int256 answer)',
];
const aftermarketFields = [
  'verdict', 'session', 'anchorPrice', 'poolPrice', 'markBorrow', 'markLiquidate', 'feedAge',
  'stalenessBudget', 'divergenceBps', 'divergenceBand', 'haircutBps', 'multiplier',
  'poolLiquidityUsd', 'nextOpen', 'lastClose',
];

export function borrowMark(anchor, usablePoolPrice, haircutBps, collateralDecimals, loanDecimals) {
  const low = usablePoolPrice > 0n && usablePoolPrice < anchor ? usablePoolPrice : anchor;
  const quoteWad = low * (BPS - haircutBps) / BPS;
  return quoteWad * 10n ** BigInt(18 + loanDecimals - collateralDecimals);
}

export async function aftermarket(read, oracle, collateralDecimals, loanDecimals, tokens) {
  const types = aftermarketFields.map((name, index) =>
    `${index < 2 ? 'uint8' : index >= 13 ? 'uint64' : 'uint256'} ${name}`).join(', ');
  const quote = await read(oracle, `peek() view returns ((${types}))`);
  const config = {};
  for (const [name, type] of Object.entries({
    collateralToken: 'address', loanToken: 'address', feed: 'address', pool: 'address',
    calendar: 'address', multiplierRegistry: 'address', twapWindow: 'uint32',
    baseHaircutBps: 'uint16', haircutSlopeBpsPerHour: 'uint16', maxHaircutBps: 'uint16',
    minPoolLiquidityUsd: 'uint128', minMultiplier: 'uint128', maxMultiplier: 'uint128',
    tracksMultiplier: 'bool',
  })) config[name] = await read(oracle, `${name}() view returns (${type})`);

  assert.deepEqual([config.collateralToken, config.loanToken], tokens);
  const anchor = await round(read, config.feed);
  assert.equal(quote.anchorPrice, anchor.answer * 10n ** BigInt(18 - anchor.decimals));
  // For the captured PoolTooThin observation the pool is excluded from the diagnostic mark.
  // For a trusted observation the contract can omit a pool with no usable TWAP.
  const usablePool = quote.poolLiquidityUsd >= config.minPoolLiquidityUsd ? quote.poolPrice : 0n;
  assert.equal(quote.markBorrow, borrowMark(quote.anchorPrice, usablePool, quote.haircutBps,
    collateralDecimals, loanDecimals));

  const output = await read(oracle, 'price() view returns (uint256)', [], aftermarketErrors);
  if (typeof output === 'bigint') {
    assert.ok(quote.verdict === 0 || quote.verdict === 1);
    assert.equal(output, quote.markBorrow);
    return { config, quote, anchor, price: output };
  }
  assert.ok(quote.verdict > 1);
  if (output.errorName === 'PoolTooThin') {
    assert.equal(quote.verdict, 4);
    assert.deepEqual(output.args, [quote.poolLiquidityUsd, config.minPoolLiquidityUsd]);
  }
  return { config, quote, anchor, price: null, priceRevert: output };
}

export function priceRatio(numerator, numeratorDecimals, denominator, denominatorDecimals, digits = 8) {
  const scale = 10n ** BigInt(digits);
  const normalized = numerator * 10n ** BigInt(denominatorDecimals) * scale /
    (denominator * 10n ** BigInt(numeratorDecimals));
  return formatUnits(normalized, digits);
}
