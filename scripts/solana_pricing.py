#!/usr/bin/env python3
"""Capture finalized Solana pricing accounts or replay a saved capture."""

import argparse
import base64
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import json
from math import prod
from pathlib import Path
import struct
from urllib.request import Request, urlopen

from count_markets import (
    EVIDENCE, JUPITER, KLEND, KAMINO_DEBT_MINTS, account, load,
    public_key, solana_accounts, uint,
)

RPC = "https://api.mainnet-beta.solana.com"
JUPITER_API = "https://lite-api.jup.ag/lend/v1/borrow/vaults"
JUP_ORACLE = "jupnw4B6Eqs7ft6rxpzYLJZYSnrpRgPcr589n5Kv4oc"
SCOPE = "HFn8GnPADiny6XqUoWE8uRPPxb29ikn4yTuPa9MF2fWJ"
TOKEN = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
TOKEN_2022 = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"
ZERO_KEY = public_key(bytes(32))
UNSET_ORACLE = {ZERO_KEY, "nu11111111111111111111111111111111111111111"}
FILE = "solana-pricing"
Q60 = 1 << 60
JUP_SCALE = 10**15
CLOCK = "SysvarC1ock11111111111111111111111111111111"
SYSVAR = "Sysvar1111111111111111111111111111111111111"
# Vault program PDAs for seed [b"vault_state", vault ID as little-endian u16].
VAULT_STATES = {
    77: "Hs4oBSGMJqAEKnKrwmhcaznNJJMnuwsurgbYeCX25oZP",
    80: "8GmQKSaHvjuYpEDPNXsDJQGud8jWr6J19Rcro7Ve5SUB",
    81: "2Vin1uyqPGMthBg8HxvzVpm9iUPbHYfGYWxAZ2eQomQ2",
    84: "G776BHhz6i8eXasGRspkJqeexvpm6yHNDVU6muDMbec",
}
SCOPE_TYPES = {
    12: "ScopeTwap1h", 15: "RaydiumAmmV3AtoB", 16: "RaydiumAmmV3BtoA",
    23: "FixedPrice", 26: "Chainlink", 28: "MostRecentOf",
    29: "PythLazer", 33: "CappedFloored", 37: "ChainlinkX",
    43: "MultiplicationChain", 48: "PythLazerEMA", 50: "Token2022Multiplier",
}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(request):
    if isinstance(request, str):
        request = Request(request)
    request.add_header("User-Agent", "SolanaPricingReader/1.0")
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def rpc(url, method, params):
    query = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    response = read_json(Request(url, json.dumps(query).encode(), {
        "Content-Type": "application/json",
    }))
    if "result" not in response or response.get("id") != 1:
        raise ValueError(f"{method}: {response}")
    return {"request": query, "result": response["result"]}


def fetch_accounts(url, keys):
    if not 0 < len(keys) <= 100:
        raise ValueError("A single getMultipleAccounts batch requires 1–100 keys")
    return rpc(url, "getMultipleAccounts", [sorted(keys), {
        "encoding": "base64", "commitment": "finalized",
    }])


def key_at(data, offset):
    return public_key(data[offset:offset + 32])


def decimal(number, places=12):
    with localcontext() as context:
        context.prec = 70
        return format(Decimal(number.numerator) / Decimal(number.denominator), f".{places}f")


def routes(directory):
    rows = load("inventory", directory)["routes"]
    reserves = {
        (row["url"].split("/")[-3], KAMINO_DEBT_MINTS[entry["liquidityTokenMint"]]): entry["reserve"]
        for row in load("kamino-api", directory)["reserves"] for entry in row["data"]
        if entry["liquidityTokenMint"] in KAMINO_DEBT_MINTS
    }
    return [
        {**row, "debt_reserve": reserves[row["market_id"], row["debt"]]}
        if row["venue"] == "Kamino" else row
        for row in rows if row["chain"] == "solana" and row["status"] == "verified"
    ]


def direct_stock_mints(directory):
    issuer = load("issuer-identities", directory)
    mints = {row["address"]: row["symbol"] for row in issuer["backpack"]["data"]}
    mints.update({
        deployment["address"]: entry["data"]["symbol"]
        for entry in issuer["xstocks"] for deployment in entry["data"]["deployments"]
        if deployment["network"] == "Solana"
    })
    return mints


def reserve(accounts, address, market):
    data = account(accounts, address, KLEND, "Reserve", 8624)
    if key_at(data, 32) != market:
        raise ValueError(f"Unexpected reserve market for {address}")
    token = 5032
    scope = token + 80
    return {
        "address": address, "mint": key_at(data, 128), "decimals": uint(data, 272, 8),
        "stored_mark_sf": uint(data, 248, 16), "price_timestamp": uint(data, 264, 8),
        "last_update_slot": uint(data, 16, 8), "stale_flag": uint(data, 24),
        "price_status_bits": uint(data, 25), "scope": key_at(data, scope),
        "spot_chain": list(struct.unpack_from("<4H", data, scope + 32)),
        "twap_chain": list(struct.unpack_from("<4H", data, scope + 40)),
        "switchboard": key_at(data, scope + 48), "switchboard_twap": key_at(data, scope + 80),
        "pyth": key_at(data, scope + 112), "block_price_usage": uint(data, scope + 144),
        "heuristic": dict(zip(("lower", "upper", "exponent"), struct.unpack_from("<3Q", data, token + 32))),
        "twap_divergence_bps": uint(data, token + 56, 8),
        "max_spot_age_s": uint(data, token + 64, 8), "max_twap_age_s": uint(data, token + 72, 8),
        "ltv_pct": uint(data, 4872), "liquidation_threshold_pct": uint(data, 4873),
        "borrow_factor_pct": uint(data, 5008, 8),
        "deposit_limit_native": uint(data, 5016, 8), "borrow_limit_native": uint(data, 5024, 8),
        "outside_group_borrow_limit_native": uint(data, 5504, 8),
        "deposit_withdrawal_cap": withdrawal_cap(data, token + 384),
        "debt_withdrawal_cap": withdrawal_cap(data, token + 416),
        "ctoken_mint": key_at(data, 2560), "ctoken_supply_native": uint(data, 2592, 8),
        "net_liquidity_sf": (uint(data, 224, 8) * Q60 + uint(data, 232, 16)
                             - sum(uint(data, offset, 16) for offset in (344, 360, 376))),
    }


def withdrawal_cap(data, offset):
    return {
        "capacity_native": struct.unpack_from("<q", data, offset)[0],
        "interval_s": uint(data, offset + 24, 8),
    }


def vault(accounts, address, vault_id):
    data = account(accounts, address, JUPITER, "VaultConfig", 219)
    if uint(data, 8, 2) != vault_id or key_at(data, 122) != JUP_ORACLE:
        raise ValueError(f"Vault id or oracle program mismatch for {address}")
    return {
        "oracle": key_at(data, 26), "collateral_mint": key_at(data, 154),
        "debt_mint": key_at(data, 186), "factor_per_mille": uint(data, 14, 2),
        "liquidation_threshold_per_mille": uint(data, 16, 2),
        "liquidation_max_limit_per_mille": uint(data, 18, 2),
        "withdraw_gap_per_mille": uint(data, 20, 2),
        "liquidation_penalty_bps": uint(data, 22, 2),
        "rate_magnifiers": list(struct.unpack_from("<2h", data, 10)),
    }


def named_data(accounts, address, owner, name):
    entry = accounts[address]
    data = base64.b64decode(entry["data"][0], validate=True)
    if entry["owner"] != owner or data[:8] != hashlib.sha256(f"account:{name}".encode()).digest()[:8]:
        raise ValueError(f"Unexpected {name} account {address}")
    return data


def oracle_sources(accounts, address):
    data = named_data(accounts, address, JUP_ORACLE, "Oracle")
    count = uint(data, 10, 4)
    if not 0 < count <= (len(data) - 15) // 66:
        raise ValueError(f"Invalid source count for {address}")
    return [{
        "account": key_at(data, offset), "invert": bool(uint(data, offset + 32)),
        "multiplier_field": uint(data, offset + 33, 16), "divisor_field": uint(data, offset + 49, 16),
        "source_type": uint(data, offset + 65),
    } for offset in range(14, 14 + count * 66, 66)]


def mint_info(accounts, address, unix_time):
    entry = accounts[address]
    data = base64.b64decode(entry["data"][0], validate=True)
    if len(data) < 82 or entry["owner"] not in (TOKEN, TOKEN_2022) or data[45] != 1:
        raise ValueError(f"Invalid SPL mint {address}")
    result = {"address": address, "program": entry["owner"], "decimals": data[44], "extensions": []}
    if len(data) == 82:
        return result
    if entry["owner"] != TOKEN_2022 or len(data) < 166 or data[165] != 1:
        raise ValueError(f"Invalid Token-2022 mint {address}")
    offset = 166
    while offset + 4 <= len(data):
        kind, length = struct.unpack_from("<HH", data, offset)
        offset += 4
        if kind == 0:
            break
        if offset + length > len(data):
            raise ValueError(f"Invalid mint extension length for {address}")
        result["extensions"].append(kind)
        if kind == 25:
            if length != 56:
                raise ValueError(f"Invalid ScaledUiAmount extension for {address}")
            current, effective, next_value = struct.unpack_from("<dqd", data, offset + 32)
            result["scaled_ui"] = {
                "authority_configured": key_at(data, offset) != ZERO_KEY,
                "current": current, "next": next_value, "effective_timestamp": effective,
                "effective": next_value if unix_time >= effective else current,
            }
        offset += length
    return result


def scope_config(kind, generic, selector):
    if kind == 33:
        config = {"source": uint(generic, 0, 2)}
        offset = 2
        for label in ("cap", "floor"):
            flag = generic[offset]
            if flag not in (0, 1):
                raise ValueError("Invalid Scope bound option")
            config[label] = uint(generic, offset + 1, 2) if flag else None
            offset += 1 + 2 * flag
        config["max_source_age_s"] = uint(generic, offset, 8)
        return config, [config[label] for label in ("source", "cap", "floor") if config[label] is not None]
    if kind in (28, 43):
        count = 4 if kind == 28 else 6
        sources = [index for index in struct.unpack_from(f"<{count}H", generic) if index < 512]
        config = {"sources": sources, "max_source_age_s": uint(generic, 10 if kind == 28 else 12, 8)}
        if kind == 28:
            config["max_spread_bps"] = uint(generic, 8, 2)
        return config, sources
    if kind in (12, 48):
        source = selector if kind == 12 else uint(generic, 0, 2)
        return {"source": source}, [source]
    if kind == 29:
        values = struct.unpack_from("<HBI?II", generic)
        return dict(zip(("feed_id", "exponent", "bid_ask_factor", "ema_enabled",
                         "ema_confidence_factor", "price_confidence_factor"), values)), []
    if kind == 37:
        return {"session_policy": generic[0], "daily_auto_approval_bps": uint(generic, 1, 2)}, []
    if kind == 50:
        return {"daily_auto_approval_bps": uint(generic, 0, 2)}, []
    if kind == 23:
        return {"fixed_value": uint(generic, 0, 8), "fixed_exponent": uint(generic, 8, 8)}, []
    if kind in (15, 16, 26):
        return {}, []
    raise ValueError(f"Unsupported Scope price type {kind}")


def scope_entries(accounts, address, indices):
    prices = account(accounts, address, SCOPE, "OraclePrices", 28712)
    mapping_key = key_at(prices, 8)
    mappings = account(accounts, mapping_key, SCOPE, "OracleMappings", 29704)
    entries = {}

    def visit(index, parents):
        if not 0 <= index < 512 or index in parents:
            raise ValueError(f"Invalid Scope dependency {index} in {address}")
        if index in entries:
            return
        flags = mappings[16392 + index]
        kind = flags & 127
        selector = uint(mappings, 16904 + 2 * index, 2)
        reference = uint(mappings, 18440 + 2 * index, 2)
        offset = 19464 + 20 * index
        config, children = scope_config(kind, mappings[offset:offset + 20], selector)
        offset = 40 + 56 * index
        value, exponent, slot, timestamp = struct.unpack_from("<4Q", prices, offset)
        entry = {
            "type": SCOPE_TYPES[kind], "frozen": bool(flags & 128),
            "value": value, "exponent": exponent, "update_slot": slot, "timestamp": timestamp,
            **config,
        }
        mapping = key_at(mappings, 8 + 32 * index)
        if kind == 37:
            entry["feed_id_hex"] = "0x" + mappings[8 + 32 * index:40 + 32 * index].hex()
            state = prices[offset + 32:offset + 56]
            entry["report_state"] = {
                "suspended": bool(state[8]),
                "approval_reference": struct.unpack_from("<d", state, 14)[0] if state[13] == 1 else None,
            }
        elif mapping not in (ZERO_KEY, SCOPE):
            entry["account"] = mapping
        if reference < 512 and kind != 12:
            entry["reference"] = {"index": reference, "tolerance_bps": selector}
            children.append(reference)
        for child in children:
            visit(child, (*parents, index))
        entries[index] = entry

    for index in sorted(indices):
        visit(index, ())
    return {"account": address, "mapping_account": mapping_key, "entries": dict(sorted(entries.items()))}


def chain_indices(chain):
    used = [index for index in chain if index < 512]
    if not used or used != chain[:len(used)]:
        raise ValueError(f"Unsupported Scope chain {chain}")
    return used


def chain_price(chain, entries):
    legs = [entries[index] for index in chain_indices(chain)]
    price = prod(Fraction(leg["value"], 10**leg["exponent"]) for leg in legs)
    return price, min(leg["timestamp"] for leg in legs)


def cache_info(accounts, address):
    data = named_data(accounts, address, JUP_ORACLE, "ChainlinkDataStreamsCache")
    count = uint(data, 10, 4)
    end = 14 + count * 34
    if count == 0 or end + 113 > len(data):
        raise ValueError(f"Invalid Chainlink cache layout for {address}")
    fields = struct.unpack_from("<4Q?IQ", data, end + 16)
    return {
        "feeds": [{
            "id": "0x" + data[offset:offset + 32].hex(),
            "report_type": data[offset + 32], "v11_session_type": data[offset + 33],
        } for offset in range(14, end, 34)],
        "price_raw": uint(data, end, 16),
        **dict(zip(("price_update_s", "multiplier_update_s", "price_observation_ms",
                    "multiplier_activation_s", "suspended", "market_status",
                    "v11_transition_s"), fields)),
        "last_multiplier_raw": uint(data, end + 61, 16),
        "multiplier_observation_s": uint(data, end + 77, 8),
    }


def capture_api(directory):
    ids = {int(row["route_id"]) for row in routes(directory) if row["venue"] == "Jupiter Lend"}
    response = read_json(JUPITER_API)
    fields = ("id", "address", "oracle", "oraclePrice", "oraclePriceOperate", "oraclePriceLiquidate",
              "oracleTimestamp", "borrowLimit", "borrowable", "liquidityBorrowData")
    rows = []
    for row in response:
        if row["id"] not in ids:
            continue
        entry = {key: row[key] for key in fields}
        for side in ("supplyToken", "borrowToken"):
            entry[side] = {key: row[side][key] for key in ("address", "symbol", "decimals", "price", "updatedAt")}
        rows.append(entry)
    if {row["id"] for row in rows} != ids or len(rows) != len(ids):
        raise ValueError("Jupiter API vault subset is incomplete")
    return {"url": JUPITER_API, "retrievedAt": now(), "data": sorted(rows, key=lambda row: row["id"])}


def plan(rows, accounts=None):
    keys = {CLOCK, *(row["market_id"] for row in rows),
            *(VAULT_STATES[int(row["route_id"])] for row in rows if row["venue"] == "Jupiter Lend")}
    keys.update(row[key] for row in rows if row["venue"] == "Kamino" for key in ("route_id", "debt_reserve"))
    if accounts is None:
        return keys

    for row in rows:
        market = row["market_id"]
        if row["venue"] == "Kamino":
            for address in (row["route_id"], row["debt_reserve"]):
                info = reserve(accounts, address, market)
                keys.update(info[name] for name in ("mint", "scope", "switchboard", "switchboard_twap", "pyth"))
                if info["scope"] in accounts:
                    data = named_data(accounts, info["scope"], SCOPE, "OraclePrices")
                    keys.add(key_at(data, 8))
        else:
            info = vault(accounts, market, int(row["route_id"]))
            address = info["oracle"]
            keys.update((info["collateral_mint"], info["debt_mint"], address))
            if address in accounts:
                keys.update(source["account"] for source in oracle_sources(accounts, address))
    return keys - UNSET_ORACLE


def capture(directory, url):
    return capture_rows(routes(directory), url)


def capture_rows(rows, url, dependencies=plan):
    keys = dependencies(rows)
    # Discover pointers, then reread the entire converged address set atomically.
    for _ in range(5):
        batch = fetch_accounts(url, keys)
        retrieved_at = now()
        accounts = solana_accounts(batch)
        if any(value is None for value in accounts.values()):
            raise ValueError("RPC returned a missing pricing account")
        required = dependencies(rows, accounts)
        if required == keys:
            break
        keys = required
    else:
        raise ValueError("Account discovery did not converge")
    slot = batch["result"]["context"]["slot"]
    block_time = rpc(url, "getBlockTime", [slot])
    if not isinstance(block_time["result"], int):
        raise ValueError(f"No block time at Solana slot {slot}")
    return {"url": url, "retrievedAt": retrieved_at, **batch, "blockTime": block_time}


def kamino_market_report(accounts, info, book, unix_time):
    if any(info[name] not in UNSET_ORACLE for name in ("pyth", "switchboard", "switchboard_twap")):
        raise ValueError(f"Additional reserve oracle requires a decoder for {info['address']}")
    spot, spot_time = chain_price(info["spot_chain"], book["entries"])
    twap, twap_time = chain_price(info["twap_chain"], book["entries"])
    stored = Fraction(info["stored_mark_sf"], Q60)
    mint = mint_info(accounts, info["mint"], unix_time)
    if mint["decimals"] != info["decimals"]:
        raise ValueError(f"Reserve decimals disagree with {info['mint']}")
    if info["ctoken_supply_native"] and info["net_liquidity_sf"]:
        assets_per_ctoken = Fraction(info["net_liquidity_sf"], Q60 * info["ctoken_supply_native"])
    else:
        assets_per_ctoken = Fraction(1)
    return {
        **info, "mint_info": mint,
        "stored_usd_per_token": decimal(stored), "stored_mark_age_s": unix_time - info["price_timestamp"],
        "scope_usd_per_token": decimal(spot), "scope_spot_age_s": unix_time - spot_time,
        "scope_twap_usd_per_token": decimal(twap), "scope_twap_age_s": unix_time - twap_time,
        "native_assets_per_native_ctoken": decimal(assets_per_ctoken),
        "stored_usd_per_ctoken_equivalent": decimal(stored * assets_per_ctoken),
        "scope_spot_matches_stored_sf": int(spot * Q60) == info["stored_mark_sf"],
    }


def jupiter_market_report(accounts, config, row, api, unix_time):
    vault_id = int(row["route_id"])
    address = VAULT_STATES[vault_id]
    state = account(accounts, address, JUPITER, "VaultState", 127)
    if uint(state, 8, 2) != vault_id:
        raise ValueError(f"Vault state ID mismatch for {address}")
    sources = oracle_sources(accounts, config["oracle"])
    if len(sources) != 1 or sources[0]["source_type"] != 7 or sources[0]["invert"]:
        raise ValueError(f"Unsupported Jupiter pricing route for vault {vault_id}")
    cache = cache_info(accounts, sources[0]["account"])
    col_mint = mint_info(accounts, config["collateral_mint"], unix_time)
    debt_mint = mint_info(accounts, config["debt_mint"], unix_time)
    if (api["address"] != row["market_id"] or api["oracle"] != config["oracle"]
            or api["borrowToken"]["symbol"] != row["debt"]):
        raise ValueError(f"Jupiter API and account pointers differ for vault {vault_id}")
    for api_token, mint in ((api["supplyToken"], col_mint), (api["borrowToken"], debt_mint)):
        if (api_token["address"], api_token["decimals"]) != (mint["address"], mint["decimals"]):
            raise ValueError(f"Jupiter API and onchain token differ for vault {vault_id}")
    quote = cache["price_raw"] // 1000
    supply_exchange, debt_exchange, state_time = struct.unpack_from("<2Q4xQ", state, 99)
    return {
        **row, **config, "collateral_mint_info": col_mint, "debt_mint_info": debt_mint,
        "sources": sources, "cache": cache, "cache_quote_1e15": quote,
        "cache_quote_debt_per_collateral": decimal(Fraction(quote, JUP_SCALE)),
        "api_operate_matches_cache": int(api["oraclePriceOperate"]) == quote,
        "api_liquidate_matches_cache": int(api["oraclePriceLiquidate"]) == quote,
        "api": api, "vault_state": {
            "address": address, "timestamp": state_time, "supply_exchange_price_1e12": supply_exchange,
            "borrow_exchange_price_1e12": debt_exchange,
            "quote_using_cached_exchange_rates_1e15": min(quote * supply_exchange // debt_exchange, 10**26)
            if 10**6 <= quote <= 10**24 else None,
        },
    }


def pricing_accounts(saved):
    accounts = solana_accounts(saved)
    slot = saved["result"]["context"]["slot"]
    if saved["blockTime"]["request"]["params"] != [slot]:
        raise ValueError("Block time must refer to the pricing response slot")
    clock = accounts[CLOCK]
    data = base64.b64decode(clock["data"][0], validate=True)
    if clock["owner"] != SYSVAR or len(data) != 40 or uint(data, 0, 8) != slot:
        raise ValueError("Unexpected Clock sysvar layout or slot")
    unix_time = struct.unpack_from("<q", data, 32)[0]
    return accounts, {
        "slot": slot, "block_time": saved["blockTime"]["result"], "clock_time": unix_time,
        "retrieved_at": saved["retrievedAt"], "source": saved["url"],
    }


def replay(directory):
    accounts, snapshot = pricing_accounts(load(FILE, directory))
    rows = routes(directory)
    if set(accounts) != plan(rows, accounts) or any(value is None for value in accounts.values()):
        raise ValueError("Pricing capture does not contain the complete account set")
    mints = direct_stock_mints(directory)
    jup_api = load("jupiter-pricing-api", directory)
    jup_api_rows = {row["id"]: row for row in jup_api["data"]}
    jupiter = []
    for row in rows:
        if row["venue"] != "Jupiter Lend":
            continue
        market = row["market_id"]
        vault_id = int(row["route_id"])
        config = vault(accounts, market, vault_id)
        if mints[config["collateral_mint"]] != row["collateral"]:
            raise ValueError(f"Unexpected issuer mint for Jupiter vault {vault_id}")
        jupiter.append(jupiter_market_report(accounts, config, row, jup_api_rows[vault_id],
                                            snapshot["clock_time"]))
    return {
        "inventory_slot": load("solana-rpc", directory)["result"]["context"]["slot"],
        "pricing_account_snapshot": snapshot,
        "jupiter_api_snapshot": {"retrieved_at": jup_api["retrievedAt"],
                                 "source": jup_api["url"]},
        "kamino": kamino_report(accounts, [row for row in rows if row["venue"] == "Kamino"],
                               mints, snapshot["clock_time"]),
        "jupiter": sorted(jupiter, key=lambda row: int(row["route_id"])),
    }


def kamino_report(accounts, rows, mints, unix_time):
    indices, reserves, markets, kamino = {}, {}, {}, []
    for row in rows:
        market = row["market_id"]
        if market not in markets:
            data = account(accounts, market, KLEND, "LendingMarket", 4664)
            markets[market] = {
                "emergency_mode": bool(data[122]), "borrow_disabled": bool(data[124]),
                "price_refresh_trigger_pct_of_max_age": data[125],
                "global_allowed_borrow_value": uint(data, 152, 8),
            }
        collateral = reserve(accounts, row["route_id"], market)
        debt = reserve(accounts, row["debt_reserve"], market)
        if (mints[collateral["mint"]] != row["collateral"]
                or KAMINO_DEBT_MINTS[debt["mint"]] != row["debt"]):
            raise ValueError(f"Unexpected issuer or debt mint for {row['route_id']}")
        for info in (collateral, debt):
            reserves[info["address"]] = info
            entries = indices.setdefault(info["scope"], set())
            for chain in (info["spot_chain"], info["twap_chain"]):
                entries.update(chain_indices(chain))
        cross = Fraction(collateral["stored_mark_sf"], debt["stored_mark_sf"])
        kamino.append({**row, "stored_debt_per_collateral_before_factors": decimal(cross)})
    books = {key: scope_entries(accounts, key, entries) for key, entries in sorted(indices.items())}
    return {
        "routes": kamino, "markets": markets, "scope_feeds": books, "reserves": {
            key: kamino_market_report(accounts, info, books[info["scope"]], unix_time)
            for key, info in sorted(reserves.items())
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true", help="Write a new dated capture to stdout")
    mode.add_argument("--capture-api", action="store_true", help="Write the dated Jupiter API projection")
    mode.add_argument("--replay", action="store_true", help="Decode evidence offline")
    parser.add_argument("--rpc", default=RPC, help="Keyless Solana RPC for live capture")
    parser.add_argument("--evidence", type=Path, default=EVIDENCE, help="Inventory and pricing evidence directory")
    args = parser.parse_args()
    if args.capture:
        result = capture(args.evidence, args.rpc)
    elif args.capture_api:
        result = capture_api(args.evidence)
    else:
        result = replay(args.evidence)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
