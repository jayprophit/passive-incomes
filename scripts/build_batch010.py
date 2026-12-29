#!/usr/bin/env python3
"""Batch 010: blockchain, crypto, fiat, NFT, DeFi, staking, mining and paper-trading prototypes (OP-828..OP-835)."""
from __future__ import annotations
import hashlib, json, zipfile
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_batch008 import write_zip, readme, build_app

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / "products"
EVIDENCE = PRODUCTS / "evidence"
DATE = "2026-12-29"


def pack(op, artifact, files):
    path = PRODUCTS / op / artifact
    write_zip(path, files)
    return path, artifact


def main():
    out = []
    cfg = {
        "title": "Crypto and fiat portfolio ledger",
        "slug": "portfolio",
        "port": 8086,
        "db_file": "portfolio.db",
        "artifact": "OP-828_Crypto_Fiat_Portfolio_Ledger_App.zip",
        "tables": {
            "assets": ["symbol", "name", "asset_type", "quantity", "cost_basis_fiat", "manual_price_fiat", "currency", "notes"],
            "transactions": ["asset_id", "date", "tx_type", "quantity", "price_fiat", "fee_fiat", "source", "notes"],
        },
        "required": {"assets": ["symbol"], "transactions": ["asset_id", "date"]},
        "numeric": {"assets": {"quantity", "cost_basis_fiat", "manual_price_fiat"}, "transactions": {"asset_id", "quantity", "price_fiat", "fee_fiat"}},
        "float_fields": {"quantity", "cost_basis_fiat", "manual_price_fiat", "price_fiat", "fee_fiat"},
        "schema": "CREATE TABLE IF NOT EXISTS assets (id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT NOT NULL, name TEXT DEFAULT '', asset_type TEXT DEFAULT 'Crypto', quantity REAL DEFAULT 0, cost_basis_fiat REAL DEFAULT 0, manual_price_fiat REAL DEFAULT 0, currency TEXT DEFAULT 'GBP', notes TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, asset_id INTEGER NOT NULL, date TEXT NOT NULL, tx_type TEXT DEFAULT 'Buy', quantity REAL DEFAULT 0, price_fiat REAL DEFAULT 0, fee_fiat REAL DEFAULT 0, source TEXT DEFAULT '', notes TEXT DEFAULT '');",
        "summary_body": "            return {\n                'assets': scalar('SELECT COUNT(*) FROM assets'),\n                'transactions': scalar('SELECT COUNT(*) FROM transactions'),\n                'total_cost_basis': round(scalar('SELECT COALESCE(SUM(cost_basis_fiat),0) FROM assets'), 2),\n                'manual_market_value': round(scalar('SELECT COALESCE(SUM(quantity * manual_price_fiat),0) FROM assets'), 2),\n                'crypto_assets': scalar(\"SELECT COUNT(*) FROM assets WHERE asset_type='Crypto'\"),\n                'fiat_assets': scalar(\"SELECT COUNT(*) FROM assets WHERE asset_type='Fiat'\"),\n                'total_fees': round(scalar('SELECT COALESCE(SUM(fee_fiat),0) FROM transactions'), 2),\n                'income_events': scalar(\"SELECT COUNT(*) FROM transactions WHERE tx_type IN ('Staking','Mining','Income','Airdrop')\"),\n            }",
        "js_modules": """const MODULES = {
  assets: { title: 'Assets', fields: [['symbol','Symbol','text',true],['name','Name','text'],['asset_type','Asset type','select',false,['Crypto','Fiat','Stablecoin','NFT','Other']],['quantity','Quantity','number'],['cost_basis_fiat','Cost basis (fiat)','number'],['manual_price_fiat','Manual price (fiat)','number'],['currency','Currency','text'],['notes','Notes','textarea']], columns: ['symbol','name','asset_type','quantity','cost_basis_fiat','manual_price_fiat'], labels: {cost_basis_fiat:'Cost basis', manual_price_fiat:'Manual price'} },
  transactions: { title: 'Transactions', fields: [['asset_id','Asset ID','number',true],['date','Date','date',true],['tx_type','Type','select',false,['Buy','Sell','Transfer','Income','Staking','Mining','Fee','Airdrop','Other']],['quantity','Quantity','number'],['price_fiat','Price (fiat)','number'],['fee_fiat','Fee (fiat)','number'],['source','Source / venue','text'],['notes','Notes','textarea']], columns: ['asset_id','date','tx_type','quantity','price_fiat','fee_fiat'], labels: {asset_id:'Asset ID', tx_type:'Type', price_fiat:'Price', fee_fiat:'Fee'} }
};""",
        "js_summary": """const SUMMARY_CARDS = [['assets','Assets'],['transactions','Transactions'],['total_cost_basis','Cost basis total'],['manual_market_value','Manual market value'],['crypto_assets','Crypto assets'],['fiat_assets','Fiat assets'],['total_fees','Recorded fees'],['income_events','Income / staking / mining events']];""",
        "first_table": "assets",
        "test": """import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        a = self.db.create_record('assets', {'symbol': 'BTC', 'name': 'Bitcoin', 'asset_type': 'Crypto', 'quantity': '0.5', 'cost_basis_fiat': '10000', 'manual_price_fiat': '30000'})
        self.db.create_record('transactions', {'asset_id': a['id'], 'date': '2026-12-29', 'tx_type': 'Buy', 'quantity': '0.5', 'price_fiat': '20000', 'fee_fiat': '25'})
        s = self.db.summary(); self.assertEqual(s['assets'], 1); self.assertEqual(s['transactions'], 1); self.assertEqual(s['total_cost_basis'], 10000.0); self.assertEqual(s['manual_market_value'], 15000.0); self.assertEqual(s['total_fees'], 25.0)
        self.assertEqual(self.db.update_record('assets', a['id'], {'quantity': '1'})['quantity'], 1.0)
        self.assertTrue(self.db.delete_record('transactions', 1)); self.assertFalse(self.db.delete_record('transactions', 1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('assets', {})
        with self.assertRaises(ValueError): self.db.create_record('transactions', {'asset_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('assets', {'symbol': 'GBP', 'asset_type': 'Fiat', 'quantity': '100', 'manual_price_fiat': '1'})
        self.assertEqual(set(self.db.export_all()), {'assets', 'transactions'})
if __name__ == '__main__': unittest.main()
""",
        "first_use": "Extract the ZIP, run app/start.sh or app/start.bat (or python3 app/server.py), open http://127.0.0.1:8086 and record an asset and transaction with manual prices. Recordkeeping only — not financial or tax advice.",
        "check": "Database-layer tests pass (2). Recordkeeping prototype without live prices, exchange connectivity, tax filing, auth/TLS; financial/tax/legal review and customer gates outstanding.",
        "desc": "Local-first crypto and fiat recordkeeping portfolio ledger PWA prototype.",
    }
    out.append(build_app("OP-828", cfg))

    # OP-829 DeFi compounding scenario calculator
    folder = "op-829-defi-compounding"; files = {}
    files[f"{folder}/scenario-template.csv"] = "scenario,principal,annual_rate_pct,compounds_per_year,years,annual_fee_pct,notes\nConservative,1000,0,12,1,0,Simulation only — not a forecast\nIllustrative,1000,5,12,1,0.5,Assumed rate is not guaranteed\nStress,1000,0,12,1,2,Assumptions must be tested\n"
    files[f"{folder}/html/compounding.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Compounding scenario calculator</title><style>body{font-family:system-ui;max-width:720px;margin:24px auto;padding:0 16px}label{display:block;margin:10px 0 4px;font-weight:600}input{width:100%;padding:8px;box-sizing:border-box}button{margin-top:14px;padding:10px 16px;border:0;border-radius:10px;background:#2f6fed;color:#fff;font-weight:700}#out{margin-top:16px;font-weight:700}.warn{background:#fff4d6;padding:12px;border-radius:10px;margin:16px 0}</style></head><body><h1>Compounding scenario calculator</h1><div class="warn">Simulation only — not financial advice. Assumed returns are not guaranteed; fees, tax and volatility can reduce or erase results. DeFi protocols carry smart-contract and liquidation risk.</div><label for="p">Principal</label><input id="p" type="number" value="1000"><label for="r">Assumed annual rate (%)</label><input id="r" type="number" step="0.01" value="5"><label for="n">Compounds per year</label><input id="n" type="number" value="12"><label for="t">Years</label><input id="t" type="number" step="0.1" value="1"><label for="f">Annual fee (%)</label><input id="f" type="number" step="0.01" value="0.5"><button id="calc" type="button">Calculate scenario</button><div id="out" aria-live="polite"></div><script>document.getElementById("calc").onclick=function(){var v=function(id){return Number(document.getElementById(id).value)||0};var p=v("p"),r=v("r")/100,f=v("f")/100,n=Math.max(1,Math.round(v("n"))),t=v("t");var net=Math.max(-1,r-f);var total=p*Math.pow(1+net/n,n*t);document.getElementById("out").textContent="Simulated value: "+total.toFixed(2)+" (assumption-based; not a forecast).";};</script></body></html>'
    files[f"{folder}/assumptions-and-risks.md"] = "# Assumptions and risks\n\nThis calculator solves a compound-interest formula with editable assumptions. It does not fetch live rates, model token emissions, impermanent loss, gas, taxes, liquidation, smart-contract failure or volatility. DeFi yields can fall to zero and principal can be lost. Not financial advice.\n"
    files[f"{folder}/README.md"] = readme("OP-829 — DeFi compounding and yield scenario calculator", "Offline HTML/CSV calculator for exploring compound-growth assumptions with fees; simulation only.", "`html/compounding.html`, `scenario-template.csv`, `assumptions-and-risks.md`.", "Simulation only; not financial advice or a yield forecast. DeFi risk, tax and legal review outstanding.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-829", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-829", "OP-829_DeFi_Compounding_and_Yield_Scenario_Calculator.zip", files))

    # OP-830 staking tracker
    folder = "op-830-staking-tracker"; files = {}
    files[f"{folder}/staking-tracker.csv"] = "position_id,asset,validator_or_protocol,quantity_staked,assumed_rate_pct_manual,rewards_received,rewards_fiat_value,fees_fiat,lockup_end,slashing_event,evidence_source,notes\nSTK-001,EXAMPLE,Example validator,0,0,0,0,0,,No,Replace with verified data,Recordkeeping only; not a yield forecast\n"
    files[f"{folder}/validator-due-diligence.md"] = "# Validator / staking due-diligence checklist\n\n- [ ] Confirm network, validator identity and uptime history from primary sources\n- [ ] Check commission, slashing history and lockup/unbonding rules\n- [ ] Confirm custody model and withdrawal keys\n- [ ] Understand tax treatment in your jurisdiction (seek advice)\n- [ ] Record evidence dates and source URLs\n- [ ] Do not rely on advertised APR; rewards vary and token value can fall\n"
    files[f"{folder}/tax-record-template.csv"] = "date,asset,event_type,quantity,reward_or_fee,wallet_or_platform,evidence_reference,notes\n"
    files[f"{folder}/README.md"] = readme("OP-830 — Staking reward tracker and validator checklist", "CSV tracker and due-diligence checklists for manual staking records and evidence.", "`staking-tracker.csv`, `validator-due-diligence.md`, `tax-record-template.csv`.", "Recordkeeping template only; not financial/tax advice. No yield guarantee; slashing, lockup and regulatory risks apply.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-830", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-830", "OP-830_Staking_Reward_Tracker_and_Validator_Checklist.zip", files))

    # OP-831 NFT pack
    folder = "op-831-nft-launch"; files = {}
    files[f"{folder}/schema/nft-metadata.schema.json"] = json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "required": ["name", "description", "image"], "properties": {"name": {"type": "string"}, "description": {"type": "string"}, "image": {"type": "string"}, "external_url": {"type": "string"}, "attributes": {"type": "array", "items": {"type": "object", "required": ["trait_type", "value"], "properties": {"trait_type": {"type": "string"}, "value": {"type": ["string", "number"]}}}}, "provenance": {"type": "object", "properties": {"creator": {"type": "string"}, "rights_licence": {"type": "string"}, "source_files_sha256": {"type": "string"}}}}}, indent=2)
    files[f"{folder}/mint-planner.csv"] = "token_id,item_name,artist_or_creator,rights_status,source_file,sha256,metadata_file,mint_date,platform,royalty_pct,notes\n1,Example original artwork,Creator name,Original / cleared,art/1.png,,metadata/1.json,,,5,Replace with authorised artwork\n"
    files[f"{folder}/rights-checklist.md"] = "# NFT rights and provenance checklist\n\n- [ ] You created the artwork or have a written licence allowing minting/commercial use\n- [ ] No third-party trademarks, celebrity likeness, copyrighted characters or stolen art\n- [ ] Licence terms for buyers are clear (what ownership/usage rights they receive)\n- [ ] Royalty and marketplace terms are documented\n- [ ] No promises of financial return or investment framing (seek legal advice)\n- [ ] Metadata and artwork hashes recorded for provenance\n"
    files[f"{folder}/launch-checklist.md"] = "# NFT launch checklist\n\n- [ ] Verify smart-contract/marketplace details and fees\n- [ ] Test mint on a test network where available\n- [ ] Prepare collection page, FAQ and risk disclosure\n- [ ] Check tax, consumer and securities-law implications (qualified advice)\n- [ ] Plan accessibility, IP takedown and support process\n"
    files[f"{folder}/README.md"] = readme("OP-831 — NFT collection launch, provenance and rights pack", "Schema, planner and checklists for authorised NFT projects; no artwork included.", "`schema/nft-metadata.schema.json`, `mint-planner.csv`, `rights-checklist.md`, `launch-checklist.md`.", "Planning templates only; not legal advice. NFT markets are speculative; IP, tax, consumer, securities and regulatory review required.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-831", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-831", "OP-831_NFT_Collection_Launch_Provenance_and_Rights_Pack.zip", files))

    # OP-832 mining calculator
    folder = "op-832-mining-calculator"; files = {}
    files[f"{folder}/html/mining-calculator.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mining scenario calculator</title><style>body{font-family:system-ui;max-width:720px;margin:24px auto;padding:0 16px}label{display:block;margin:10px 0 4px;font-weight:600}input{width:100%;padding:8px;box-sizing:border-box}button{margin-top:14px;padding:10px 16px;border:0;border-radius:10px;background:#2f6fed;color:#fff;font-weight:700}#out{margin-top:16px;font-weight:700}.warn{background:#fff4d6;padding:12px;border-radius:10px;margin:16px 0}</style></head><body><h1>Mining profitability and energy calculator</h1><div class="warn">Scenario calculator only — not financial advice. Network difficulty, coin price, energy price and hardware performance change. Losses are possible; verify all assumptions.</div><label for="rev">Assumed gross coin revenue per day</label><input id="rev" type="number" step="0.01" value="0"><label for="kw">Power draw (kW)</label><input id="kw" type="number" step="0.01" value="3.5"><label for="hrs">Hours per day</label><input id="hrs" type="number" value="24"><label for="elec">Electricity cost per kWh</label><input id="elec" type="number" step="0.01" value="0.30"><label for="fee">Pool fee (%)</label><input id="fee" type="number" step="0.1" value="2"><label for="hw">Hardware cost</label><input id="hw" type="number" value="0"><button id="calc" type="button">Calculate scenario</button><div id="out" aria-live="polite"></div><script>document.getElementById("calc").onclick=function(){var v=function(id){return Number(document.getElementById(id).value)||0};var rev=v("rev"),energy=v("kw")*v("hrs")*v("elec"),fees=rev*v("fee")/100,net=rev-energy-fees;var pay=v("hw")>0&&net>0?(v("hw")/net).toFixed(1)+" days (assumption-based)":"not calculable / no positive scenario payback";document.getElementById("out").textContent="Simulated net per day: "+net.toFixed(2)+" | Estimated payback: "+pay;};</script></body></html>'
    files[f"{folder}/cost-model.csv"] = "item,quantity,unit_cost,monthly_cost,notes\nHardware,1,0,0,Use real quote\nPower draw (kW),0,0,0,Measure actual draw\nElectricity (kWh/month),0,0,0,Use local tariff\nPool fee (%),0,0,0,Check pool terms\nMaintenance/hosting,0,0,0,Include all costs\nAssumed gross revenue,0,0,0,Scenario assumption only — not a forecast\n"
    files[f"{folder}/risk-checklist.md"] = "# Mining risk checklist\n\n- [ ] Energy cost, heat, noise and electrical safety checked by qualified person\n- [ ] Hardware warranty, efficiency and resale assumption recorded\n- [ ] Pool and wallet security reviewed\n- [ ] Local planning/energy/regulatory obligations checked\n- [ ] Tax treatment checked (seek advice)\n- [ ] No profit guarantee; test with conservative assumptions\n"
    files[f"{folder}/README.md"] = readme("OP-832 — Mining profitability and energy cost calculator", "Offline scenario calculator, cost CSV and risk checklist for mining economics.", "`html/mining-calculator.html`, `cost-model.csv`, `risk-checklist.md`.", "Scenario only; no profit guarantee. No live difficulty/price data; energy, hardware, regulatory and tax review outstanding.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-832", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-832", "OP-832_Mining_Profitability_and_Energy_Cost_Calculator.zip", files))

    # OP-833 paper trading log
    folder = "op-833-paper-trading-log"; files = {}
    files[f"{folder}/paper-trades.csv"] = "trade_id,date,asset,strategy,paper_or_live,direction,entry_price,exit_price,position_size,risk_amount_pct,stop_loss,take_profit,fees,result_fiat,notes\nPT-001,2026-01-01,EXAMPLE,Paper only test,paper,long,0,0,0,0,0,0,0,0,Never place live trades based on a template\n"
    files[f"{folder}/risk-rules.json"] = json.dumps({"mode": "paper-only", "max_risk_per_trade_pct": 0.5, "daily_loss_limit_pct": 2, "max_open_positions": 1, "leverage_allowed": False, "notes": "Education/recordkeeping only. Adjust with qualified advice. Not financial advice, signals or trade execution."}, indent=2)
    files[f"{folder}/backtest-checklist.md"] = "# AI trading and scalping paper-backtest checklist\n\n- [ ] Hypothesis stated before testing\n- [ ] Out-of-sample period reserved; no look-ahead leakage\n- [ ] Fees, spread, slippage and funding included\n- [ ] Survivorship and data-quality checks done\n- [ ] Multiple-testing/overfitting considered\n- [ ] Paper-only forward log for minimum 30 trades before any real consideration\n- [ ] Regulatory, tax and risk advice taken before any live activity\n\n**Warning:** Most short-term trading strategies lose money after costs. This pack is not financial advice and provides no signals or automation.\n"
    files[f"{folder}/journal.md"] = "# Daily discipline log\n\nDate:  Prepared plan:  Max risk:  Trades taken (paper):  Rule breaches:  Lessons:  Decision: continue paper / stop.\n"
    files[f"{folder}/README.md"] = readme("OP-833 — AI trading and scalping paper-backtest log", "Paper-only trade journal, risk-rule JSON and backtest checklist. No signals, live advice or execution.", "`paper-trades.csv`, `risk-rules.json`, `backtest-checklist.md`, `journal.md`.", "Not financial advice. High risk of loss; regulatory, tax and licensing review required before any live activity.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-833", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-833", "OP-833_AI_Trading_and_Scalping_Paper_Backtest_Log.zip", files))

    # OP-834 audit checklist
    folder = "op-834-contract-audit"; files = {}
    files[f"{folder}/audit-checklist.md"] = "# Smart-contract and blockchain security review checklist\n\nThis checklist prepares information for a professional review; it does not perform an audit or guarantee safety.\n\n- [ ] Scope, commit hashes and deployed addresses recorded\n- [ ] Access control, admin keys and upgradeability reviewed\n- [ ] Reentrancy, integer, signature and replay issues considered\n- [ ] Oracles, price manipulation and slippage limits reviewed\n- [ ] Flash-loan and MEV assumptions documented\n- [ ] External calls, token standards and decimals checked\n- [ ] Fuzzing/invariant/unit tests and coverage evidence recorded\n- [ ] Independent audit firm engaged for anything holding value\n- [ ] Incident response, pauses and monitoring plan documented\n"
    files[f"{folder}/evidence-template.json"] = json.dumps({"project": "", "scope": {"contracts": [], "commit": "", "addresses": {}, "chain": ""}, "reviewers": [], "tools": [], "test_results": {"unit": "", "fuzz": "", "coverage": ""}, "findings": [{"id": "F-001", "severity": "info", "status": "open", "description": ""}], "known_limitations": "", "date": ""}, indent=2)
    files[f"{folder}/threat-model.md"] = "# Threat model worksheet\n\n1. Assets at risk (funds, governance, data).\n2. Actors (users, owner/admin, validators, attackers, oracle providers).\n3. Entry points and privileged functions.\n4. Failure modes: reentrancy, oracle manipulation, key compromise, upgrade abuse, denial of service, economic attacks.\n5. Mitigations and residual risk.\n6. Monitoring and incident response.\n"
    files[f"{folder}/test-evidence.csv"] = "test_id,type,description,expected_result,actual_result,status,evidence_file,date\nT-001,unit,Example test,Pass,Not run,open,, \n"
    files[f"{folder}/README.md"] = readme("OP-834 — Blockchain and smart-contract audit checklist pack", "Checklist, evidence schema, threat-model worksheet and test log for preparing a professional security review.", "`audit-checklist.md`, `evidence-template.json`, `threat-model.md`, `test-evidence.csv`.", "Checklist only; not an audit or guarantee. Smart contracts can be exploited; engage qualified auditors and never store private keys.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-834", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-834", "OP-834_Blockchain_and_Smart_Contract_Audit_Checklist_Pack.zip", files))

    # OP-835 CeFi vs DeFi comparison
    folder = "op-835-cefi-defi-compare"; files = {}
    files[f"{folder}/comparison.csv"] = "criterion,centralised,decentralised,questions_to_ask,risk_note\nCustody,Custodian holds assets,User keys hold assets,Who controls withdrawal keys?,Counterparty vs key-loss risk\nAccount recovery,Platform support,Usually none,Lost seed/keys plan?,Irreversible loss risk\nRegulatory,KYC/AML/licensing,Protocol/software rules,Is the service lawful here?,Seek legal advice\nCounterparty risk,Exchange/platform failure,Smart-contract/oracle/bridge failure,Audited? Insured? Limits?,Both can lose funds\nFees,Account/trading/withdrawal fees,Network gas + protocol fees,All-in cost modelled?,Fee variability\nTransparency,Company reporting,On-chain code/data,Code verified? Upgrades? Audits?,Not all risk visible on-chain\nSupport,Human support,Community/developers,Dispute route?,Limited recourse\nPassive income suitability,Platform products with counterparty risk,Staking/liquidity with technical risk,Is any return guaranteed?,No — returns can be zero; principal can be lost\n"
    files[f"{folder}/risk-disclosure.md"] = "# Crypto and DeFi risk disclosure (template — not legal advice)\n\nCrypto assets are highly volatile and can lose all value. Centralised platforms can fail, freeze accounts or be hacked. Decentralised protocols can contain bugs, be exploited or suffer oracle/bridge failures. Private-key loss is usually irreversible. Regulatory treatment and tax vary by country and can change. Nothing here is financial, investment, tax or legal advice; no returns are promised. Take qualified advice before acting.\n"
    files[f"{folder}/decision-checklist.md"] = "# Centralised vs decentralised decision checklist\n\n- [ ] What is the exact job (recordkeeping, payments, creator tips, learning)?\n- [ ] How much value is exposed and can it be lost entirely?\n- [ ] Who controls keys/accounts and what is the recovery plan?\n- [ ] Are legal, tax, KYC/AML and licensing obligations understood?\n- [ ] Has the counterparty/contract been independently reviewed?\n- [ ] Is this for education/paper only rather than live value?\n- [ ] Would a simpler fiat/bank solution meet the need?\n"
    files[f"{folder}/README.md"] = readme("OP-835 — Centralised vs decentralised finance comparison and risk disclosure pack", "Comparison CSV, risk disclosure template and decision checklist covering CeFi and DeFi trade-offs.", "`comparison.csv`, `risk-disclosure.md`, `decision-checklist.md`.", "Decision aid only; not financial/legal/tax advice. Crypto assets can lose all value; qualified review outstanding.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-835", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-835", "OP-835_Centralised_vs_Decentralised_Finance_Comparison_Pack.zip", files))

    meta = {}
    for path, name in out:
        data = path.read_bytes(); z = zipfile.ZipFile(path); bad = z.testzip(); names = z.namelist(); z.close()
        meta[str(path.relative_to(ROOT))] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "member_count": len(names), "zip_integrity": "PASS" if bad is None else "FAIL"}
    (EVIDENCE / "batch-010-manifest.json").write_text(json.dumps({"batch": "010", "date": DATE, "stage": "prototype", "scope": "Batch 010: blockchain/crypto/fiat/NFT/DeFi/compounding/staking/mining/paper-trading/audit/CeFi-DeFi prototypes. Structural/ZIP/DB checks only; financial, legal, tax, privacy, security and customer gates outstanding.", "files": meta}, indent=2), encoding="utf-8")
    print("Built Batch 010:", len(meta))
    for k, v in meta.items(): print(" ", k, v["bytes"], v["member_count"])


if __name__ == "__main__":
    main()
