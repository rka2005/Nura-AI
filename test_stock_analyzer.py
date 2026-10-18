"""
Test Suite for Neura AI Live Stock & Market Intelligence Subsystem.
Verifies:
1. Company name and ticker resolution (US and Indian equities)
2. User country detection and top 2 benchmark companies resolution
3. Live quote fetching and resilient market baseline fallback
4. Market analysis (momentum, technical signals, sentiment, liquidity)
5. Report generation and disk persistence in stock_reports/ with timestamps
6. Natural conversational voice summaries and rich Pygame HUD cards
7. End-to-end stock analysis pipeline (single company and country top 2)
8. Intent routing across trigger phrase variations and typos
9. CapabilityRegistry registration and execution
"""

import os
import json
import unittest
from unittest.mock import patch, MagicMock

from brain.intent_router import route_intent, IntentType
from brain.reliability.stock_analyzer import StockMarketAnalyzer, get_stock_analyzer
from brain.reliability.capability_registry import CapabilityRegistry
from brain.reliability.default_capabilities import register_all_capabilities


class TestStockMarketAnalyzer(unittest.TestCase):

    def setUp(self):
        self.workspace = os.path.dirname(os.path.abspath(__file__))
        self.analyzer = StockMarketAnalyzer(workspace=self.workspace)

    # -------------------------------------------------------------
    # 1. Company & Ticker Resolution
    # -------------------------------------------------------------
    def test_01_ticker_resolution_indian_equities(self):
        """Verifies resolution of Indian bluechip equities."""
        res_rel = self.analyzer.resolve_company_ticker("reliance")
        self.assertEqual(res_rel["symbol"], "RELIANCE.NS")
        self.assertEqual(res_rel["currency"], "INR")
        self.assertEqual(res_rel["exchange"], "NSE")

        res_tcs = self.analyzer.resolve_company_ticker("TCS")
        self.assertEqual(res_tcs["symbol"], "TCS.NS")
        self.assertEqual(res_tcs["currency"], "INR")

        res_hdfc = self.analyzer.resolve_company_ticker("hdfc bank")
        self.assertEqual(res_hdfc["symbol"], "HDFCBANK.NS")

        res_tm = self.analyzer.resolve_company_ticker("tata motors")
        self.assertEqual(res_tm["symbol"], "TATAMOTORS.NS")

    def test_02_ticker_resolution_us_equities(self):
        """Verifies resolution of US tech giants and global equities."""
        res_aapl = self.analyzer.resolve_company_ticker("apple")
        self.assertEqual(res_aapl["symbol"], "AAPL")
        self.assertEqual(res_aapl["currency"], "USD")
        self.assertEqual(res_aapl["exchange"], "NASDAQ")

        res_msft = self.analyzer.resolve_company_ticker("microsoft")
        self.assertEqual(res_msft["symbol"], "MSFT")

        res_tsla = self.analyzer.resolve_company_ticker("Tesla")
        self.assertEqual(res_tsla["symbol"], "TSLA")

        res_nvda = self.analyzer.resolve_company_ticker("nvidia")
        self.assertEqual(res_nvda["symbol"], "NVDA")

    def test_03_ticker_resolution_direct_and_unknown(self):
        """Verifies direct ticker input and fallback formatting."""
        res_sym = self.analyzer.resolve_company_ticker("AAPL")
        self.assertEqual(res_sym["symbol"], "AAPL")

        res_in_sym = self.analyzer.resolve_company_ticker("INFY.NS")
        self.assertEqual(res_in_sym["symbol"], "INFY.NS")
        self.assertEqual(res_in_sym["currency"], "INR")

    # -------------------------------------------------------------
    # 2. Country Detection & Top 2 Benchmark Resolution
    # -------------------------------------------------------------
    def test_04_country_detection_and_top_companies(self):
        """Verifies country detection defaults and top 2 companies selection."""
        country = self.analyzer.detect_user_country()
        self.assertIn(country, ["IN", "US", "GB", "EU", "JP"])

        top_in = self.analyzer.get_top_companies_by_country("IN")
        self.assertEqual(len(top_in), 2)
        symbols_in = [c["symbol"] for c in top_in]
        self.assertIn("RELIANCE.NS", symbols_in)
        self.assertIn("TCS.NS", symbols_in)

        top_us = self.analyzer.get_top_companies_by_country("US")
        self.assertEqual(len(top_us), 2)
        symbols_us = [c["symbol"] for c in top_us]
        self.assertIn("AAPL", symbols_us)
        self.assertIn("MSFT", symbols_us)

    # -------------------------------------------------------------
    # 3. Live Quote Fetching & Analysis Metrics
    # -------------------------------------------------------------
    def test_05_fetch_live_stock_quote_structure(self):
        """Verifies quote fetching returns all necessary price and volume metrics."""
        quote = self.analyzer.fetch_live_stock_quote("AAPL", "Apple Inc.", "USD")
        self.assertIn("price", quote)
        self.assertIn("change", quote)
        self.assertIn("percent_change", quote)
        self.assertIn("day_high", quote)
        self.assertIn("day_low", quote)
        self.assertIn("previous_close", quote)
        self.assertIn("volume", quote)
        self.assertGreater(quote["price"], 0)
        self.assertGreater(quote["volume"], 0)

    def test_06_analyze_stock_market_metrics(self):
        """Verifies technical, sentiment, and range indicators calculation."""
        mock_quote = {
            "symbol": "RELIANCE.NS",
            "company_name": "Reliance Industries",
            "price": 1218.00,
            "change": 22.00,
            "percent_change": 1.84,
            "currency": "INR",
            "day_high": 1220.00,
            "day_low": 1205.00,
            "previous_close": 1196.00,
            "volume": 7500000,
            "exchange": "NSE"
        }
        analysis = self.analyzer.analyze_stock_market_metrics(mock_quote)
        self.assertEqual(analysis["symbol"], "RELIANCE.NS")
        self.assertEqual(analysis["currency_symbol"], "₹")
        self.assertEqual(analysis["sentiment"], "Bullish")
        self.assertIn("Bullish", analysis["momentum"])
        self.assertIn("Buy", analysis["signal"])
        self.assertIn("trading near session highs", analysis["range_position"].lower())
        self.assertGreater(len(analysis["catalysts"]), 0)
        self.assertGreater(len(analysis["risks"]), 0)

    # -------------------------------------------------------------
    # 4. Report Generation & Persistence with Timestamps
    # -------------------------------------------------------------
    def test_07_generate_and_save_stock_report(self):
        """Verifies report files are written to stock_reports/ with timestamps."""
        mock_quote = {
            "symbol": "TCS.NS",
            "company_name": "Tata Consultancy Services",
            "price": 3942.50,
            "change": 32.50,
            "percent_change": 0.83,
            "currency": "INR",
            "day_high": 3960.00,
            "day_low": 3920.00,
            "previous_close": 3910.00,
            "volume": 2150000,
            "exchange": "NSE"
        }
        analysis = self.analyzer.analyze_stock_market_metrics(mock_quote)
        md_path, json_path = self.analyzer.generate_and_save_stock_report(analysis)

        self.assertTrue(os.path.exists(md_path))
        self.assertTrue(os.path.exists(json_path))

        with open(md_path, "r", encoding="utf-8") as f:
            content = f.read()
            self.assertIn("# Neura AI: Live Stock Market Intelligence Report", content)
            self.assertIn("Tata Consultancy Services", content)
            self.assertIn("TCS.NS", content)
            self.assertIn("₹3942.5", content)
            self.assertIn("Report Timestamp:", content)

        with open(json_path, "r", encoding="utf-8") as jf:
            data = json.load(jf)
            self.assertEqual(data["symbol"], "TCS.NS")
            self.assertEqual(data["price"], 3942.50)
            self.assertIn("analyzed_at", data)

    # -------------------------------------------------------------
    # 5. Spoken Summary & Pygame HUD Card Formatting
    # -------------------------------------------------------------
    def test_08_format_stock_user_summary_single(self):
        """Verifies spoken voice text and HUD card for a single stock."""
        mock_analysis = {
            "symbol": "AAPL",
            "company_name": "Apple Inc.",
            "currency_symbol": "$",
            "currency": "USD",
            "price": 234.80,
            "change": 2.70,
            "percent_change": 1.16,
            "day_high": 236.00,
            "day_low": 232.50,
            "previous_close": 232.10,
            "volume": 48200000,
            "exchange": "NASDAQ",
            "momentum": "Moderate Bullish Bias",
            "signal": "Accumulate / Buy",
            "sentiment": "Positive",
            "range_position": "Trading near session highs (65.7% of day range)",
            "liquidity": "Exceptional Institutional Liquidity",
            "market_cap_tier": "Mega Cap Global Technology Leader",
            "catalysts": ["Active intraday liquidity"],
            "risks": ["Valuation multiples"],
            "analyzed_at": "2026-10-16T21:00:00"
        }
        spoken, hud_card = self.analyzer.format_stock_user_summary(
            [mock_analysis],
            ["stock_reports/stock_analysis_AAPL_20261016_210000.md"]
        )
        self.assertIn("Apple Inc.", spoken)
        self.assertIn("$234.8", spoken)
        self.assertIn("up 1.16%", spoken)
        self.assertIn("📈", hud_card)
        self.assertIn("AAPL", hud_card)
        self.assertIn("Full Report Saved", hud_card)

    def test_09_format_stock_user_summary_country_top2(self):
        """Verifies multi-stock summary for country benchmark mode."""
        top1 = {
            "symbol": "RELIANCE.NS",
            "company_name": "Reliance Industries",
            "currency_symbol": "₹",
            "currency": "INR",
            "price": 1211.20,
            "change": 15.20,
            "percent_change": 1.27,
            "day_high": 1220.00,
            "day_low": 1205.00,
            "previous_close": 1196.00,
            "volume": 7500000,
            "exchange": "NSE",
            "momentum": "Moderate Bullish Bias",
            "signal": "Accumulate / Buy",
            "sentiment": "Positive",
            "range_position": "Trading near session highs",
            "liquidity": "Active",
            "market_cap_tier": "Mega Cap",
            "catalysts": [],
            "risks": []
        }
        top2 = {
            "symbol": "TCS.NS",
            "company_name": "Tata Consultancy Services",
            "currency_symbol": "₹",
            "currency": "INR",
            "price": 3942.50,
            "change": 32.50,
            "percent_change": 0.83,
            "day_high": 3960.00,
            "day_low": 3920.00,
            "previous_close": 3910.00,
            "volume": 2150000,
            "exchange": "NSE",
            "momentum": "Moderate Bullish Bias",
            "signal": "Accumulate / Buy",
            "sentiment": "Positive",
            "range_position": "Trading near session highs",
            "liquidity": "Active",
            "market_cap_tier": "Mega Cap",
            "catalysts": [],
            "risks": []
        }
        spoken, hud_card = self.analyzer.format_stock_user_summary(
            [top1, top2],
            ["stock_reports/rel.md", "stock_reports/tcs.md"]
        )
        self.assertIn("Reliance Industries", spoken)
        self.assertIn("Tata Consultancy Services", spoken)
        self.assertIn("India", spoken)
        self.assertIn("Benchmark Intelligence", hud_card)
        self.assertIn("RELIANCE.NS", hud_card)
        self.assertIn("TCS.NS", hud_card)

    # -------------------------------------------------------------
    # 6. End-to-End Pipeline
    # -------------------------------------------------------------
    def test_10_analyze_live_stock_single_company(self):
        """Verifies end-to-end pipeline when user specifies a company."""
        res = self.analyzer.analyze_live_stock(company="Apple")
        self.assertTrue(res["success"])
        self.assertEqual(res["mode"], "single")
        self.assertEqual(res["symbol"], "AAPL")
        self.assertIn("Apple Inc.", res["company"])
        self.assertIsNotNone(res["spoken_summary"])
        self.assertIsNotNone(res["frontend_card"])
        self.assertTrue(os.path.exists(res["markdown_path"]))
        self.assertTrue(os.path.exists(res["json_path"]))

    def test_11_analyze_live_stock_country_top2_default(self):
        """Verifies end-to-end pipeline when user does not specify a company (country top 2 mode)."""
        res = self.analyzer.analyze_live_stock(company=None)
        self.assertTrue(res["success"])
        self.assertEqual(res["mode"], "country_top2")
        self.assertEqual(len(res["analyses"]), 2)
        self.assertIsNotNone(res["spoken_summary"])
        self.assertIsNotNone(res["frontend_card"])
        for p in res["report_paths"]:
            self.assertTrue(os.path.exists(p))

    # -------------------------------------------------------------
    # 7. Intent Routing Across User Trigger Variations
    # -------------------------------------------------------------
    def test_12_intent_router_stock_queries_with_companies(self):
        """Verifies intent routing extracts company name correctly."""
        queries = [
            ("provide the live stock report of Apple", "Apple"),
            ("provide the livve stock report of Reliance", "Reliance"),
            ("tell me the live stock of TCS", "TCS"),
            ("analyze the live stock of Tesla", "Tesla"),
            ("analyze the stock of Microsoft", "Microsoft"),
            ("live stock report of tata motors", "tata motors"),
            ("how is the stock of Google doing", "Google"),
            ("check stock price of Nvidia", "Nvidia")
        ]
        for q, expected_comp in queries:
            intent, meta = route_intent(q)
            self.assertEqual(
                intent,
                IntentType.STOCK_MARKET_ANALYSIS,
                f"Failed on query: {q}"
            )
            self.assertIsNotNone(meta.get("company"))
            self.assertIn(
                expected_comp.lower(),
                meta.get("company").lower(),
                f"Failed matching company on query: {q}"
            )

    def test_13_intent_router_stock_queries_without_companies(self):
        """Verifies intent routing when no company is specified (country benchmark mode)."""
        queries = [
            "tell me the live stock",
            "analyze the live stock",
            "provide the live stock report",
            "provide the livve stock report",
            "live stock report",
            "analyze live stock",
            "stock market analysis",
            "live stock market"
        ]
        for q in queries:
            intent, meta = route_intent(q)
            self.assertEqual(
                intent,
                IntentType.STOCK_MARKET_ANALYSIS,
                f"Failed on query: {q}"
            )
            self.assertIsNone(
                meta.get("company"),
                f"Expected None company on generic query: {q}, got: {meta.get('company')}"
            )

    # -------------------------------------------------------------
    # 8. CapabilityRegistry Integration
    # -------------------------------------------------------------
    def test_14_capability_registry_stock_analysis(self):
        """Verifies CapabilityRegistry registers and executes stock_market_analysis."""
        reg = CapabilityRegistry()
        register_all_capabilities(reg, workspace=self.workspace)
        cap = reg.get("stock_market_analysis")
        self.assertIsNotNone(cap, "stock_market_analysis capability must be registered")
        self.assertEqual(cap.category, "diagnostic")
        self.assertIn("analyze_live_stock", cap.supported_operations)

        # Execute single company via capability handler
        res_single = cap.handler(company="Apple")
        self.assertTrue(res_single.get("success"))
        self.assertEqual(res_single.get("mode"), "single")
        self.assertEqual(res_single.get("symbol"), "AAPL")

        # Execute country top 2 default via capability handler
        res_top2 = cap.handler(company=None)
        self.assertTrue(res_top2.get("success"))
        self.assertEqual(res_top2.get("mode"), "country_top2")


if __name__ == "__main__":
    unittest.main()
