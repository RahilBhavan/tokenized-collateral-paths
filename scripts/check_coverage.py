#!/usr/bin/env python3
"""Replay supplemental eligibility and deduplicate against the original inventory."""

import json

from count_markets import (
    EVIDENCE,
    evidence_row,
    evm_address,
    inventory,
    kamino_rows,
    load,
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


def midnight_extension():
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
        assert evm_address(loan) == item["loan_token"].lower()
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
        yield evidence_row("Morpho Midnight", chain, market, symbols[stock["token"].lower()],
                           "USDC", status,
                           f"credit units {credit}, withdrawable {withdrawable}, "
                           f"pinned stock-backed debt units {sum(active_stock_debt)}, indexed lend depth {depth}",
                           core)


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


def main():
    morpho, discovery = morpho_extension()
    additions = supplemental_routes(morpho)
    baseline = inventory(EVIDENCE)
    result = {
        "morpho_discovery": discovery,
        "supplemental_routes": additions,
        "original_inventory": summarize(baseline),
        "combined_observations": summarize(baseline + additions),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
