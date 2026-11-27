import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { formatUnits, keccak256, toFunctionSelector } from 'viem';
import { endpoints, pinnedReader } from './rpc.mjs';
import { aftermarket, meta, priceRatio, round, v2, wholeTokenQuote } from './pricing.mjs';

const date = '2026-11-26';
const folder = `data/evidence/${date}`;
const json = name => JSON.parse(readFileSync(`${folder}/${name}.json`, 'utf8'));
const stringify = value => JSON.stringify(value, (_, field) =>
  typeof field === 'bigint' ? field.toString() : field, 2);

const inventory = json('inventory');
const morpho = json('morpho-rpc');
const aave = json('aave-rpc');
const profiles = json('evm-pricing-sources');
const reserveAbi = 'getReserve(uint256) view returns ((address token, address hub, uint16 assetId, uint8 decimals, uint24 collateralRisk, uint8 flags, uint32 dynamicConfigKey))';

export async function morphoMarket(route, read, seed, oracleProfiles = profiles.morpho) {
  const [loan, collateral, oracle, irm, lltv] = await read(route.route_id,
    'idToMarketParams(bytes32) view returns (address, address, address, address, uint256)',
    [route.market_id]);
  assert.equal(keccak256(seed.params.result), route.market_id);
  const [expectedLoan, expectedCollateral, expectedOracle, expectedIrm, expectedLltv] =
    seed.params.result.slice(2).match(/.{64}/g);
  assert.deepEqual([loan, collateral, oracle, irm].map(address => address.toLowerCase()),
    [expectedLoan, expectedCollateral, expectedOracle, expectedIrm].map(word => `0x${word.slice(-40)}`));
  assert.equal(lltv, BigInt(`0x${expectedLltv}`));

  const collateralDecimals = await read(collateral, 'decimals() view returns (uint8)');
  const loanDecimals = await read(loan, 'decimals() view returns (uint8)');
  const profile = oracleProfiles[oracle.toLowerCase()];
  assert.ok(profile?.chain === route.chain, `Unclassified oracle ${oracle}`);
  let path;
  switch (profile.pattern) {
    case 'v2':
      path = await v2(read, oracle, collateralDecimals, loanDecimals);
      break;
    case 'selector':
      path = await meta(read, oracle, collateralDecimals, loanDecimals, profile.children);
      path.issuer = await ondoMultiplier(read, collateral);
      break;
    case 'aftermarket':
      path = await aftermarket(read, oracle, collateralDecimals, loanDecimals, [collateral, loan]);
      break;
    case 'unresolved':
      path = { price: await read(oracle, 'price() view returns (uint256)') };
      break;
    default:
      throw new Error(`Unknown pricing pattern ${profile.pattern}`);
  }
  const loanPerCollateral = path.price === null ? null :
    wholeTokenQuote(path.price, collateralDecimals, loanDecimals);
  return {
    chain: route.chain, marketId: route.market_id, pair: `${route.collateral}/${route.debt}`,
    blue: route.route_id, loan, collateral, oracle, irm, lltv, collateralDecimals, loanDecimals,
    pattern: profile.pattern, loanPerCollateral, path,
  };
}

export async function ondoMultiplier(read, collateral) {
  const address = profiles.ondo.shareOracle;
  const args = [collateral];
  const [sValue, paused] = await read(address,
    'getSValue(address) view returns (uint128,bool)', args);
  const [storedSValue, pendingSValue, lastUpdate, pauseStart, driftBps, cooldownSeconds] =
    await read(address, 'assetData(address) view returns (uint128,uint128,uint256,uint256,uint16,uint48)', args);
  assert.equal(sValue, storedSValue);
  const minimumPauseSeconds = await read(address, 'minimumPauseDuration() view returns (uint256)');
  return { address, sValue, paused, pendingSValue, lastUpdate, pauseStart, driftBps,
    cooldownSeconds, minimumPauseSeconds };
}

async function aaveMarket(routes, read) {
  const { spoke, hub } = aave;
  assert.ok(routes.every(route => route.market_id === spoke.toLowerCase()));
  const oracle = await read(spoke, 'ORACLE() view returns (address)');
  assert.equal(oracle.toLowerCase(), profiles.aave.oracle);
  assert.equal(await read(oracle, 'spoke() view returns (address)'), spoke);
  const decimals = await read(oracle, 'decimals() view returns (uint8)');

  const reserves = [];
  const stockIds = new Map(routes.map(route => [Number(route.route_id), route.collateral]));
  for (const seed of aave.reserves) {
    const id = seed.id;
    const label = stockIds.get(id) ?? (id === profiles.aave.usdcReserve ? 'USDC' : undefined);
    if (!label) continue;
    const params = await read(spoke, reserveAbi, [BigInt(id)]);
    const [token, expectedHub, assetId, tokenDecimals, , , configKey] =
      seed.reserve.result.slice(2).match(/.{64}/g).map(word => `0x${word}`);
    assert.equal(params.token.toLowerCase(), `0x${token.slice(-40)}`);
    assert.equal(params.hub.toLowerCase(), `0x${expectedHub.slice(-40)}`);
    assert.equal(params.hub, hub);
    assert.equal(params.assetId, Number(assetId));
    assert.equal(params.decimals, Number(tokenDecimals));
    assert.equal(params.dynamicConfigKey, Number(configKey));

    const args = [BigInt(id)];
    const [factor, maximumBonus, liquidationFee] = await read(spoke,
      'getDynamicReserveConfig(uint256,uint32) view returns ((uint16,uint32,uint16))',
      [...args, params.dynamicConfigKey]);
    const [addCap, drawCap, , active, halted] = await read(hub,
      'getSpokeConfig(uint256,address) view returns ((uint40,uint40,uint24,bool,bool))',
      [BigInt(params.assetId), spoke]);
    const [, paused, frozen, borrowable] = await read(spoke,
      'getReserveConfig(uint256) view returns ((uint24,bool,bool,bool,bool))', args);
    const source = await read(oracle, 'getReserveSource(uint256) view returns (address)', args);
    assert.equal(source.toLowerCase(), profiles.aave.feeds[label]);
    const price = await read(oracle, 'getReservePrice(uint256) view returns (uint256)', args);
    const registry = label === 'USDC' ? null : await read(profiles.b20Registry,
      'getOracleParams(address) view returns (uint256, bool)', [params.token]);
    const feed = label === 'USDC' ? await stableCap(read, source) : await round(read, source);
    assert.equal(feed.decimals, decimals);
    assert.equal(price, feed.answer);
    reserves.push({
      id, label, ...params, factor, maximumBonus, liquidationFee, addCap, drawCap,
      active, halted, paused, frozen, borrowable, feed, price, usdPerToken: formatUnits(price, decimals),
      issuer: registry && { multiplier: registry[0], oraclePaused: registry[1] },
    });
  }
  const usdc = reserves.find(row => row.label === 'USDC');
  assert.equal(reserves.length, routes.length + 1);
  for (const reserve of reserves) {
    reserve.usdcPerToken = priceRatio(reserve.price, decimals, usdc.price, decimals);
  }

  const configurator = profiles.aave.configurator;
  const authority = await read(spoke, 'authority() view returns (address)');
  assert.equal(authority, await read(configurator, 'authority() view returns (address)'));
  const sourceSelectorRole = await read(authority,
    'getTargetFunctionRole(address,bytes4) view returns (uint64)',
    [configurator, toFunctionSelector('updateReservePriceSource(address,uint256,address)')]);
  return { spoke, hub, oracle, decimals, configurator, authority, sourceSelectorRole, reserves };
}

async function stableCap(read, source) {
  const aggregator = await read(source, 'ASSET_TO_USD_AGGREGATOR() view returns (address)');
  const underlying = await round(read, aggregator);
  const cap = await read(source, 'getPriceCap() view returns (int256)');
  const answer = await read(source, 'latestAnswer() view returns (int256)');
  const decimals = await read(source, 'decimals() view returns (uint8)');
  assert.equal(decimals, underlying.decimals);
  assert.equal(answer, underlying.answer > cap ? cap : underlying.answer > 0n ? underlying.answer : 0n);
  return {
    address: source, decimals, cap, answer, underlying,
    maximumAllowedCap: await read(source, 'MAX_STABLE_CAP_VALUE() view returns (int256)'),
  };
}

export async function run(recorded) {
  const routes = inventory.routes.filter(route => route.status === 'verified');
  const report = { morpho: [], aave: undefined };
  const chains = {};
  for (const chain of [1, 8453]) {
    const anchor = morpho.anchors[chain];
    if (recorded) assert.deepEqual(recorded.chains[chain].anchor, anchor);
    const { read, finish } = await pinnedReader(chain, anchor, recorded?.chains[chain].calls);
    for (const route of routes.filter(route => route.chain === chain && route.venue === 'Morpho Blue')) {
      const seed = morpho.markets.find(row => row.chain === chain && row.id === route.market_id);
      report.morpho.push(await morphoMarket(route, read, seed));
    }
    if (chain === 8453) {
      assert.deepEqual(anchor, aave.anchor);
      report.aave = await aaveMarket(routes.filter(route => route.venue === 'Aave V4'), read);
    }
    chains[chain] = { endpoint: endpoints[chain], anchor, calls: finish() };
  }

  const { chain, anchor, marketId } = profiles.regularSession;
  const market = report.morpho.find(row => row.chain === chain && row.marketId === marketId);
  assert.equal(market.pattern, 'aftermarket');
  if (recorded) assert.deepEqual(recorded.regularSession.anchor, anchor);
  const { read, finish } = await pinnedReader(chain, anchor, recorded?.regularSession.calls);
  const path = await aftermarket(read, market.oracle, market.collateralDecimals, market.loanDecimals,
    [market.collateral, market.loan]);
  assert.equal(path.quote.session, 0);
  assert.equal(path.quote.verdict, 0);
  report.regularSession = { chain, marketId, anchor, path,
    loanPerCollateral: wholeTokenQuote(path.price, market.collateralDecimals, market.loanDecimals) };
  const regularSession = { chain, endpoint: endpoints[chain], anchor, calls: finish() };
  return { report, snapshot: { asOf: date, chains, regularSession } };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [mode, ...rest] = process.argv.slice(2);
  if (rest.length || (mode !== '--capture' && mode !== '--replay')) {
    throw new Error('Run node <path>/read.mjs --capture or --replay from the repository root');
  }
  const { report, snapshot } = await run(mode === '--replay' ? json('evm-pricing-rpc') : undefined);
  console.log(stringify(mode === '--capture' ? snapshot : report));
}
