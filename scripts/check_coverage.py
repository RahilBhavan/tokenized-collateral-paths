#!/usr/bin/env python3
"""Replay supplemental eligibility and deduplicate against the original inventory."""

import argparse
from collections import defaultdict
from decimal import Decimal
import json

from count_markets import (
    AAVE_BASE_USDC, EVIDENCE, KLEND, KAMINO_DEBT_MINTS,
    account, kamino_debt_is_active, public_key, uint,
    evidence_row,
    evm_address,
    inventory,
    kamino_rows,
    load,
    market_key,
    morpho_rows,
    solana_accounts,
    summarize,
    words,
)


def morpho_key(row):
    deployment = row["morphoBlue"]
    return deployment["chain"]["id"], deployment["address"].lower(), row["marketId"].lower()


def morpho_extension():
    capture = load("morpho-coverage", EVIDENCE)
    original = load("morpho-api", EVIDENCE)["issuerAddress"]["data"]["items"]
    known = {morpho_key(row) for row in original}
    identities = {
        (row["chain"], row["address"]): row["identities"] for row in capture["addresses"]
    }
    queried = set()
    matches = {}
    for batch in capture["batches"]:
        filters = batch["request"]["variables"]["filter"]
        addresses = set(filters["collateralAssetAddress_in"])
        assert filters["chainId_in"] == [1, 8453] and not (queried & addresses)
        queried.update(addresses)
        data = batch["data"]
        assert len(data["items"]) == data["pageInfo"]["countTotal"]
        for row in data["items"]:
            key = morpho_key(row)
            addr = row["collateralAsset"]["address"].lower()
            assert key not in matches and addr in addresses and (key[0], addr) in identities
            matches[key] = row
    assert queried == {address for _, address in identities}
    assert known <= matches.keys()
    extra = [matches[key] for key in sorted(matches.keys() - known)]
    candidate, = (row for row in extra if row["collateralAsset"]["symbol"] == "STRCon")
    chain, deployment, market_id = morpho_key(candidate)
    collateral = candidate["collateralAsset"]["address"].lower()
    assert ["Ondo", "STRCon", "direct"] in identities[chain, collateral]
    pin = capture["strconRead"]
    assert pin["anchor"] == load("morpho-rpc", EVIDENCE)["anchors"][str(chain)]
    for read in (pin["params"], pin["state"]):
        call, block = read["request"]["params"]
        assert block == pin["anchor"]["number"] and call["to"].lower() == deployment
        assert call["data"][10:] == market_id[2:]
    api = {
        "issuerAddress": {"data": {"pageInfo": {"countTotal": 1}, "items": [candidate]}},
        "teslaSymbol": {"data": {"items": []}},
    }
    rpc = {"markets": [{"chain": chain, "deployment": deployment, "id": market_id, **pin}]}
    row, = morpho_rows(api, rpc, {(chain, collateral): "STRCon"})
    discovery = {
        "queried_addresses": len(queried),
        "indexed_markets": len(matches),
        "additional_indexed_markets": [
            {"market_id": match["marketId"], "collateral": match["collateralAsset"]["symbol"]}
            for match in extra
        ],
    }
    return row, discovery


def midnight_observations():
    capture = load("midnight-coverage", EVIDENCE)
    identities = load("issuer-identities", EVIDENCE)["coinbase"]["baseRegistry"]["data"]
    symbols = {addr.lower(): symbol for symbol, addr in identities.items()}
    pin = capture["pin"]
    assert pin["anchor"] == load("morpho-rpc", EVIDENCE)["anchors"]["8453"]
    core = pin["core"].lower()
    assert capture["cursor"] is None

    def read(selector, arguments, size=None):
        calldata = f"{core}/{selector}{arguments}"
        result = pin["calls"][calldata]["result"]
        word_count = size if size is not None else (len(result) - 2) // 64
        return words({"result": result, "signature": selector}, word_count)

    for item in capture["exactMatches"]:
        market = item["market_id"]
        args = market[2:]
        params = read("0xfc20106c", args)
        # The first word locates the dynamic Market tuple. Its fourth word
        # is the collateral array offset, relative to the tuple start.
        start = params[0] // 32
        chain, deployment, loan, offset, maturity, _, enter, liquidator = params[start:start + 8]
        assert chain == item["chain_id"] == 8453
        assert evm_address(deployment) == core
        assert evm_address(loan) == item["loan_token"].lower() == AAVE_BASE_USDC
        assert maturity == item["maturity"] and maturity > int(pin["anchor"]["timestamp"], 16)
        assert not (enter or liquidator)
        array = start + offset // 32
        collateral = params[array + 1:]
        assert len(collateral) == 4 * params[array]
        indexed = item["collaterals"]
        assert params[array] == len(indexed)
        for j, slot in enumerate(indexed):
            token, lltv, cursor, oracle = collateral[j * 4:j * 4 + 4]
            assert (evm_address(token), str(lltv), str(cursor), evm_address(oracle)) == (
                slot["token"].lower(), slot["lltv"], slot["liquidation_cursor"], slot["oracle"].lower()
            )
        stock_index, = (j for j, slot in enumerate(indexed) if slot["token"].lower() in symbols)
        stock = indexed[stock_index]
        credit, _, withdrawable, *_ = read("0xead29b0b", args, 13)
        assert credit > 0 and int(stock["lltv"]) > 0 and int(stock["oracle"], 16) > 0
        active_stock_debt = []
        for position in item["debtPositions"]["data"]:
            borrower = position["user_address"].lower()[2:].zfill(64)
            debt = read("0x93c52062", args + borrower, 6)[4]
            balance, = read("0xecdcc72d", args + borrower + f"{stock_index:064x}", 1)
            if debt > 0 and balance > 0:
                active_stock_debt.append(debt)
        depth = int(item["lend_depth"] or 0)
        status = "verified" if depth and active_stock_debt else "no_verified_debt_route"
        debt_units = sum(active_stock_debt)
        row = evidence_row("Morpho Midnight", chain, market, symbols[stock["token"].lower()],
                           "USDC", status,
                           f"credit units {credit}, withdrawable {withdrawable}, "
                           f"pinned stock-backed debt units {debt_units}, indexed lend depth {depth}",
                           core)
        yield row, debt_units


def midnight_extension():
    return (row for row, _ in midnight_observations())


def kamino_identities(capture):
    tokens = {
        ("solana", link.rsplit("/", 1)[1]): symbol
        for symbol, identity in capture["identities"].items()
        for link in identity["explorerLinks"]
        if link.startswith("https://solscan.io/address/")
    }
    return tokens


def kamino_extension(name, directory=EVIDENCE):
    capture = load(name, directory)
    return list(kamino_rows(capture["api"], solana_accounts(capture["accounts"]), kamino_identities(capture)))


def supplemental_routes(morpho):
    return [
        morpho,
        *kamino_extension("superstate-coverage"),
        *kamino_extension("strcx-coverage"),
        *midnight_extension(),
    ]


BLUE_DEBT = "stored_total_borrow_assets"
MIDNIGHT_DEBT = "repayment_units_of_positions_with_stock"
AAVE_DEBT = "pooled_spoke_usdc_debt"
KAMINO_DEBT = "pooled_reserve_borrowed_amount_floored"
JUPITER_DEBT = "vault_api_total_borrow"

STABLECOINS = {
    (1, "USDC"): "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
    (1, "USDT"): "0xdac17f958d2ee523a2206206994597c13d831ec7",
    (8453, "USDC"): AAVE_BASE_USDC,
}


def evm_loan_decimals(chain, symbol, token, anchor, captures):
    if STABLECOINS.get((chain, symbol)) != token:
        raise ValueError(f"Unexpected Morpho loan token {chain}/{symbol}/{token}")
    key = token + "/0x313ce567"  # decimals()
    readings = [capture["calls"][key] for capture in captures if key in capture["calls"]]
    if not readings or any(capture["anchor"] != anchor for capture in captures):
        raise ValueError(f"Missing pinned decimals evidence for {chain}/{symbol}")
    if any(words({**call, "signature": "decimals()"}, 1) != [6] for call in readings):
        raise ValueError(f"Expected six loan-token decimals for {chain}/{symbol}")
    return 6


def morpho_debt_observations(baseline, strcon):
    blue = load("morpho-rpc", EVIDENCE)
    observations = {}
    for entry in [*blue["markets"], {
        **load("morpho-coverage", EVIDENCE)["strconRead"],
        "chain": strcon["chain"], "deployment": strcon["route_id"], "id": strcon["market_id"],
    }]:
        key = ("Morpho Blue", entry["chain"], entry["deployment"].lower(), entry["id"].lower())
        if key in observations:
            raise ValueError(f"Duplicate Blue capture {key}")
        observations[key] = entry
    captures = [load(name, EVIDENCE)["chains"] for name in
                ("evm-pricing-rpc", "supplemental-evm-rpc")]
    for row in [*baseline, strcon]:
        if row["venue"] != "Morpho Blue" or row["status"] != "verified":
            continue
        entry = observations[market_key(row)]
        chain = str(row["chain"])
        anchor = blue["anchors"][chain]
        loan = evm_address(words(entry["params"], 5)[0])
        decimals = evm_loan_decimals(row["chain"], row["debt"], loan, anchor,
                                     [capture[chain] for capture in captures])
        yield row, row["debt"], words(entry["state"], 6)[2], decimals, BLUE_DEBT, int(anchor["number"], 16)
    anchor = blue["anchors"]["8453"]
    for row, amount in midnight_observations():
        if row["status"] == "verified":
            decimals = evm_loan_decimals(8453, row["debt"], AAVE_BASE_USDC, anchor,
                                         [capture["8453"] for capture in captures])
            yield row, row["debt"], amount, decimals, MIDNIGHT_DEBT, int(anchor["number"], 16)


def aave_debt_observation(row):
    rpc = load("aave-rpc", EVIDENCE)
    reserve, = (r for r in rpc["reserves"] if words(r["reserve"], 7)[0] == int(AAVE_BASE_USDC, 16))
    decimals = words(reserve["reserve"], 7)[3]
    if rpc["spoke"].lower() != row["market_id"] or row["debt"] != "USDC" or decimals != 6:
        raise ValueError("Unexpected Aave Spoke or debt reserve")
    return row, "USDC", words(reserve["debt"], 1)[0], decimals, AAVE_DEBT, int(rpc["anchor"]["number"], 16)


def kamino_debt_observations(markets, directory):
    for api, saved in [
        (load("kamino-api", directory), load("solana-rpc", directory)),
        *((capture["api"], capture["accounts"]) for capture in
          (load(name, directory) for name in ("superstate-coverage", "strcx-coverage"))),
    ]:
        accounts = solana_accounts(saved)
        for response in api["reserves"]:
            market_id = response["url"].split("/")[-3]
            if market_id not in markets:
                continue
            row = markets[market_id]
            market = account(accounts, market_id, KLEND, "LendingMarket", 4664)
            found = []
            for reserve in response["data"]:
                mint = reserve["liquidityTokenMint"]
                if mint not in KAMINO_DEBT_MINTS:
                    continue
                data = account(accounts, reserve["reserve"], KLEND, "Reserve", 8624)
                if public_key(data[32:64]) != market_id or public_key(data[128:160]) != mint:
                    raise ValueError(f"Unexpected debt reserve wiring for {market_id}")
                if kamino_debt_is_active(market, data):
                    token = KAMINO_DEBT_MINTS[mint]
                    found.append(token)
                    yield (row, token, uint(data, 232, 16) >> 60, uint(data, 272, 8),
                           KAMINO_DEBT, saved["result"]["context"]["slot"])
            if sorted(found) != sorted(row["debt"].split("/")):
                raise ValueError(f"Missing or duplicate eligible Kamino debt reserve for {market_id}")


def jupiter_debt_observations(markets, directory):
    from solana_pricing import mint_info, pricing_accounts

    accounts, pin = pricing_accounts(load("solana-pricing", directory))
    capture = load("jupiter-api", directory)
    for vault in capture["data"]:
        if vault["address"] not in markets:
            continue
        row = markets[vault["address"]]
        token = vault["borrowToken"]
        if str(vault["id"]) != row["route_id"] or token["symbol"] != row["debt"]:
            raise ValueError(f"Unexpected Jupiter debt asset for vault {vault['id']}")
        decimals = mint_info(accounts, token["address"], pin["clock_time"])["decimals"]
        yield row, row["debt"], int(vault["totalBorrow"]), decimals, JUPITER_DEBT, capture["retrievedAt"]


def summarize_debt(observations):
    markets = {}
    for row, token, amount, decimals, basis, pin in observations:
        key = market_key(row)
        if (amount <= 0 or decimals != 6 or token not in row["debt"].split("/")
                or (basis in {BLUE_DEBT, MIDNIGHT_DEBT} and token not in {"USDC", "USDT"})):
            raise ValueError(f"Unexpected debt observation for {key}")
        market = markets.setdefault(key, {
            **dict(zip(("venue", "chain", "deployment", "market_id"), key)),
            "collateral": row["collateral"] if basis != KAMINO_DEBT and basis != AAVE_DEBT else "pooled",
            "amounts": {},
        })
        if token in market["amounts"]:
            raise ValueError(f"Duplicate debt observation for {key}/{token}")
        market["amounts"][token] = {
            "basis": basis, "pin": pin, "decimals": decimals, "raw": amount,
            "whole_loan_token_units": str(Decimal(amount).scaleb(-decimals)),
        }

    def breakdown(entries):
        maxima = [max(amount["raw"] for amount in market["amounts"].values()) for market in entries]
        return {
            "keys": len(entries),
            "below_1": sum(amount < 10**6 for amount in maxima),
            "below_100": sum(amount < 10**8 for amount in maxima),
            "at_least_100": sum(amount >= 10**8 for amount in maxima),
        }

    groups = defaultdict(list)
    asset_totals = defaultdict(int)
    for market in markets.values():
        groups[market["venue"], market["chain"]].append(market)
        for token, amount in market["amounts"].items():
            asset_totals[market["venue"], market["chain"], token, amount["basis"]] += amount["raw"]
    return {
        **breakdown(list(markets.values())),
        "groups": [
            {"venue": venue, "chain": chain, **breakdown(entries)}
            for (venue, chain), entries in sorted(groups.items())
        ],
        "asset_totals": [
            {"venue": venue, "chain": chain, "loan_token": token, "basis": basis,
             "whole_loan_token_units": str(Decimal(raw).scaleb(-6))}
            for (venue, chain, token, basis), raw in sorted(asset_totals.items())
        ],
        "markets": [markets[key] for key in sorted(markets)],
    }


def debt_size(baseline, strcon, additions):
    eligible = defaultdict(dict)
    for row in [*baseline, *additions]:
        if row["status"] == "verified":
            eligible[row["venue"]][row["market_id"]] = row
    aave, = eligible["Aave V4"].values()
    report = summarize_debt([
        *morpho_debt_observations(baseline, strcon),
        aave_debt_observation(aave),
        *kamino_debt_observations(eligible["Kamino"], EVIDENCE),
        *jupiter_debt_observations(eligible["Jupiter Lend"], EVIDENCE),
    ])
    expected = {market_key(row) for row in [*baseline, *additions] if row["status"] == "verified"}
    fields = ("venue", "chain", "deployment", "market_id")
    if {tuple(row[field] for field in fields) for row in report["markets"]} != expected:
        raise ValueError("Debt coverage differs from the confirmed market keys")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--debt-size", action="store_true", help="Show debt measures for every confirmed market")
    args = parser.parse_args()
    morpho, discovery = morpho_extension()
    baseline = inventory(EVIDENCE)
    additions = supplemental_routes(morpho)
    if args.debt_size:
        print(json.dumps(debt_size(baseline, morpho, additions), indent=2))
        return
    result = {
        "morpho_discovery": discovery,
        "supplemental_routes": additions,
        "original_inventory": summarize(baseline),
        "combined_observations": summarize(baseline + additions),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
