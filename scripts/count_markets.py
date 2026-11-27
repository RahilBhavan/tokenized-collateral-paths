#!/usr/bin/env python3
"""Rebuild the 2026-11-26 collateral inventory from saved public reads."""

import argparse
import base64
from collections import Counter
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path


EVIDENCE = Path(__file__).resolve().parents[1] / "data" / "evidence" / "2026-11-26"
THRESHOLD = 5
KLEND = "KLend2g3cP87fffoy8q1mQqGKjrxjC8boSyAYavgmjD"
JUPITER = "jupr81YtYssSyPt8jbnGuiWon5f6x9TcDEFxYe3Bdzi"
AAVE_BASE_USDC = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"
ETHEREUM_PYUSD = "0x6c3ea9036406852006290770bedfcaba0e23a0e8"
KAMINO_DEBT_MINTS = {
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": "USDC",
    "2b1kV6DkPAnxd5ixfnxCpjxmKwqjjaYmCZfHsFu24GXo": "PYUSD",
}
FUNDS = {"SPYx", "QQQx", "SPYon", "QQQon"}
ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def load(name, directory):
    try:
        directory.lstat()
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Missing ignored historical inputs directory: {directory}. "
            "Use authorized inputs as described in evidence/README.md."
        ) from None
    path = directory / f"{name}.json"
    if path.exists():
        return json.loads(path.read_text())
    with gzip.open(path.with_suffix(".json.gz"), "rt") as stream:
        return json.load(stream)


def words(call, size):
    response = call["result"]
    if not response.startswith("0x") or len(response) != 2 + 64 * size:
        raise ValueError(f"Unexpected ABI response for {call['signature']}")
    return [int(response[i:i + 64], 16) for i in range(2, len(response), 64)]


def evm_address(value):
    return f"0x{value:040x}"


def public_key(value):
    number = int.from_bytes(value, "big")
    digits = ""
    while number:
        number, digit = divmod(number, 58)
        digits = ALPHABET[digit] + digits
    return "1" * (len(value) - len(value.lstrip(b"\0"))) + digits


def uint(data, offset, size=1):
    return int.from_bytes(data[offset:offset + size], "little")


def account(accounts, key, owner, name, size):
    entry = accounts.get(key)
    if entry is None or entry["owner"] != owner:
        raise ValueError(f"Missing account or unexpected program owner for {key}")
    data = base64.b64decode(entry["data"][0], validate=True)
    discriminator = hashlib.sha256(f"account:{name}".encode()).digest()[:8]
    if len(data) != size or data[:8] != discriminator:
        raise ValueError(f"Unexpected {name} layout for {key}")
    return data


def identities(doc):
    tokens = {
        (8453, addr): ticker for ticker, addr in doc["coinbase"]["baseRegistry"]["data"].items()
    }
    tokens.update({
        (1, row["data"]["address"]): row["data"]["symbol"] for row in doc["ondo"]
    })
    for row in doc["backpack"]["data"]:
        tokens["solana", row["address"]] = row["symbol"]
    for entry in doc["xstocks"]:
        row = entry["data"]
        for deployment in row["deployments"]:
            chain = {"Ethereum": 1, "Base": 8453, "Solana": "solana"}[deployment["network"]]
            tokens[chain, deployment["address"]] = row["symbol"]
            for field in ("wrapperAddress", "wrapperAddressV2"):
                if deployment[field]:
                    tokens[chain, deployment[field]] = row["symbol"]
    return tokens


def evidence_row(venue, chain, market_id, collateral, debt, status, detail, route_id=""):
    return {
        "venue": venue, "chain": chain, "market_id": market_id, "route_id": route_id,
        "collateral": collateral, "debt": debt, "status": status, "detail": detail,
    }


def morpho_rows(api, rpc, tokens):
    def key(row):
        core = row["morphoBlue"]
        return core["chain"]["id"], core["address"].lower(), row["marketId"].lower()

    discovery = api["issuerAddress"]["data"]
    indexed = {key(row): row for row in discovery["items"]}
    if len(indexed) != discovery["pageInfo"]["countTotal"]:
        raise ValueError("Incomplete or duplicate Morpho discovery set")
    observed = set()
    for entry in rpc["markets"]:
        chain, core, market_id = entry["chain"], entry["deployment"].lower(), entry["id"]
        key_ = chain, core, market_id
        index = indexed[key_]
        observed.add(key_)
        loan, collateral, oracle, irm, lltv = words(entry["params"], 5)
        supply, _, borrow, borrow_shares, updated, _ = words(entry["state"], 6)
        loan_asset = index["loanAsset"]
        collateral_address = evm_address(collateral)
        if (collateral_address != index["collateralAsset"]["address"].lower()
                or evm_address(loan) != loan_asset["address"].lower()
                or evm_address(oracle) != index["oracle"]["address"].lower()
                or evm_address(irm) != index["irmAddress"].lower()
                or lltv != int(index["lltv"])):
            raise ValueError(f"Morpho parameters differ from discovery for {market_id}")
        ticker = tokens.get((chain, collateral_address))
        if not ticker:
            status = "identity_unknown"
        elif ticker in FUNDS:
            status = "fund_excluded"
        elif not (updated and lltv and oracle):
            status = "collateral_disabled"
        elif not supply:
            status = "unfunded"
        elif supply <= borrow:
            status = "no_headroom"
        elif not (borrow and borrow_shares):
            status = "no_outstanding_debt"
        else:
            status = "verified"
        yield evidence_row("Morpho Blue", chain, market_id, ticker or collateral_address,
                           loan_asset["symbol"], status,
                           f"LLTV wad {lltv}, supply {supply}, debt {borrow}, debt shares {borrow_shares}",
                           core)
    if observed != indexed.keys():
        raise ValueError("Some address-matched Morpho candidates lack pinned reads")
    for entry in api["teslaSymbol"]["data"]["items"]:
        chain, core, market_id = key(entry)
        if (chain, core, market_id) in observed:
            continue
        collateral = entry["collateralAsset"]
        loan = entry["loanAsset"]
        status = "loan_only" if (chain, loan["address"].lower()) in tokens else "identity_unknown"
        yield evidence_row("Morpho Blue", chain, market_id, collateral["symbol"], loan["symbol"],
                           status, f"Symbol-search discovery, collateral {collateral['address']}", core)


def aave_rows(rpc, tokens, proposal):
    spoke = rpc["spoke"].lower()
    hub = rpc["hub"].lower()
    reserves = {}
    count = words(rpc["count"], 1)[0]
    if sorted(r["id"] for r in rpc["reserves"]) != list(range(count)):
        raise ValueError("Incomplete MAG7 reserve list")
    for row in rpc["reserves"]:
        token, reserve_hub, _, _, _, _, _ = words(row["reserve"], 7)
        if evm_address(reserve_hub) != hub:
            raise ValueError("Unexpected MAG7 reserve hub")
        _, paused, frozen, borrowable, _ = words(row["config"], 5)
        factor, _, _ = words(row["dynamic"], 3)
        add_cap, draw_cap, _, active, halted = words(row["hubConfig"], 5)
        debt = words(row["debt"], 1)[0]
        supplied = words(row["supplied"], 1)[0]
        reserves[evm_address(token)] = {
            "id": row["id"], "enabled": active and not (paused or frozen or halted),
            "add_cap": add_cap, "draw_cap": draw_cap, "factor": factor,
            "borrowable": borrowable, "debt": debt, "supplied": supplied,
        }
    usdc = reserves[AAVE_BASE_USDC]
    debt_enabled = usdc["enabled"] and usdc["borrowable"] and usdc["draw_cap"] and usdc["debt"]
    for token, config in reserves.items():
        if token == AAVE_BASE_USDC:
            continue
        ticker = tokens.get((8453, token))
        eligible = (
            config["enabled"] and config["factor"] and config["add_cap"]
            and config["supplied"] and debt_enabled
        )
        status = "identity_unknown" if ticker is None else "verified" if eligible else "collateral_disabled"
        yield evidence_row("Aave V4", 8453, spoke, ticker or token, "USDC", status,
                           f"factor {config['factor']} bps, supplied {config['supplied']}, "
                           f"add cap {config['add_cap']}, USDC debt {usdc['debt']}",
                           str(config["id"]))

    for ticker, token in proposal["data"].items():
        if token not in reserves:
            yield evidence_row("Aave V4", 8453, spoke, ticker, "USDC", "not_listed",
                               f"Proposed token {token} absent from pinned MAG7 reserve list")

    count_word = words(rpc["v3Reserves"], len(rpc["v3Reserves"]["result"][2:]) // 64)
    if count_word[:2] != [32, len(count_word) - 2]:
        raise ValueError("Malformed Aave V3 reserves array")
    listed = {evm_address(word) for word in count_word[2:]}
    for (chain, token), ticker in tokens.items():
        if chain == 8453 and ticker.endswith("c"):
            yield evidence_row("Aave V3", 8453, rpc["v3Pool"].lower(), ticker, "",
                               "eligibility_unknown" if token in listed else "not_listed",
                               "Pinned Base V3 pool reserve list")


def euler_row(rpc, tokens):
    asset = evm_address(words(rpc["collateralAsset"], 1)[0])
    if evm_address(words(rpc["debtAsset"], 1)[0]) != ETHEREUM_PYUSD:
        raise ValueError("Unexpected Euler lender-vault asset")
    ticker = tokens.get((1, asset))
    ltv = words(rpc["ltvBorrow"], 1)[0]
    debt = words(rpc["existingDebt"], 1)[0]
    status = "identity_unknown" if ticker is None else "collateral_disabled" if ltv == 0 else "eligibility_unknown"
    return evidence_row("Euler", 1, rpc["vault"].lower(), ticker or asset, "PYUSD", status,
                        f"Borrow LTV {ltv} bps, debt vault total borrows {debt}",
                        rpc["collateralVault"].lower())


def solana_accounts(rpc):
    return dict(zip(rpc["request"]["params"][0], rpc["result"]["value"], strict=True))


def kamino_debt_is_active(market, reserve):
    current_debt = uint(reserve, 232, 16) >> 60
    return (not (uint(market, 122) or uint(market, 124) or uint(reserve, 4856)
                 or uint(reserve, 4864))
            and uint(reserve, 5024, 8) > current_debt > 0 and uint(reserve, 224, 8) > 0)


def kamino_rows(api, accounts, tokens):
    markets = {row["lendingMarket"]: row["name"] for row in api["markets"]["data"]}
    for response in api["reserves"]:
        market_id = response["url"].split("/")[-3]
        market = account(accounts, market_id, KLEND, "LendingMarket", 4664)
        reserves = []
        for row in response["data"]:
            data = account(accounts, row["reserve"], KLEND, "Reserve", 8624)
            mint = public_key(data[128:160])
            ltv = uint(data, 4872)
            if public_key(data[32:64]) != market_id or mint != row["liquidityTokenMint"]:
                raise ValueError(f"Market or mint mismatch for {row['reserve']}")
            if Decimal(row["maxLtv"]) * 100 != ltv:
                raise ValueError(f"LTV mismatch for {row['reserve']}")
            reserves.append((row, data, mint, ltv))

        debt = []
        for _, data, mint, _ in reserves:
            if mint in KAMINO_DEBT_MINTS and kamino_debt_is_active(market, data):
                debt.append(KAMINO_DEBT_MINTS[mint])

        for row, data, mint, ltv in reserves:
            ticker = tokens.get(("solana", mint))
            if ticker is None:
                continue
            status, emergency = uint(data, 4856), uint(data, 4864)
            deposit_limit = uint(data, 5016, 8)
            outside_disabled = uint(data, 5500)
            outside_borrow_limit = uint(data, 5504, 8)
            if ticker in FUNDS:
                outcome = "fund_excluded"
            elif status or emergency or not (ltv and deposit_limit):
                outcome = "collateral_disabled"
            elif outside_disabled or not outside_borrow_limit:
                outcome = "elevation_route_unverified"
            elif not debt:
                outcome = "no_verified_debt_route"
            else:
                outcome = "verified"
            yield evidence_row("Kamino", "solana", market_id, ticker, "/".join(debt), outcome,
                               f"{markets[market_id]}, LTV {ltv}%, reserve status {status}, "
                               f"outside-group borrow limit {outside_borrow_limit}",
                               row["reserve"])


def jupiter_rows(api, accounts, tokens):
    for row in api["data"]:
        key = row["address"]
        data = account(accounts, key, JUPITER, "VaultConfig", 219)
        collateral = public_key(data[154:186])
        debt = public_key(data[186:218])
        factor = uint(data, 14, 2)
        if (uint(data, 8, 2) != row["id"] or collateral != row["supplyToken"]["address"]
                or debt != row["borrowToken"]["address"] or factor != int(row["collateralFactor"])):
            raise ValueError(f"Jupiter API and pinned account differ for {key}")
        ticker = tokens.get(("solana", collateral))
        if not ticker:
            status = "identity_unknown"
        elif ticker in FUNDS:
            status = "fund_excluded"
        elif row["hidden"] or not factor:
            status = "collateral_disabled"
        elif not (int(row["borrowable"]) and int(row["totalBorrow"])):
            status = "no_verified_debt_route"
        else:
            status = "verified"
        yield evidence_row("Jupiter Lend", "solana", key, ticker or collateral,
                           row["borrowToken"]["symbol"], status, f"factor {factor} raw, "
                           f"borrowable {row['borrowable']}, debt {row['totalBorrow']}", str(row["id"]))


def market_key(row):
    market_id = row["market_id"]
    if row["chain"] != "solana":
        market_id = market_id.lower()
    deployment = row["route_id"].lower() if row["venue"] in ("Morpho Blue", "Morpho Midnight") else ""
    return row["venue"], row["chain"], deployment, market_id


def summarize(rows):
    verified = {market_key(row) for row in rows if row["status"] == "verified"}
    by_chain = Counter(f"{chain} {venue}" for venue, chain, _, _ in verified)
    return {
        "as_of": "2026-11-26",
        "verified_lower_bound": len(verified),
        "by_chain_and_venue": dict(sorted(by_chain.items())),
        "threshold": THRESHOLD,
        "decision": "continue_broader_coverage" if len(verified) >= THRESHOLD else "inconclusive",
    }


def inventory(directory):
    tokens = identities(load("issuer-identities", directory))
    accounts = solana_accounts(load("solana-rpc", directory))
    rows = [
        *morpho_rows(load("morpho-api", directory), load("morpho-rpc", directory), tokens),
        *aave_rows(load("aave-rpc", directory), tokens, load("aave-proposal", directory)),
        euler_row(load("euler-rpc", directory), tokens),
        *kamino_rows(load("kamino-api", directory), accounts, tokens),
        *jupiter_rows(load("jupiter-api", directory), accounts, tokens),
    ]
    return sorted(rows, key=lambda row: (row["venue"], str(row["chain"]), row["market_id"], row["collateral"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", action="store_true", help="Include all evaluated routes in JSON")
    args = parser.parse_args()
    rows = inventory(EVIDENCE)
    result = summarize(rows)
    if args.inventory:
        result["routes"] = rows
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
