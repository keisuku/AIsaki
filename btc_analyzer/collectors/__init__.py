"""Data collector registry."""
from btc_analyzer.collectors.btc_price import BtcPriceCollector
from btc_analyzer.collectors.fear_greed import FearGreedCollector
from btc_analyzer.collectors.funding_rates import FundingRatesCollector
from btc_analyzer.collectors.dxy import DxyCollector
from btc_analyzer.collectors.oil_prices import OilPricesCollector
from btc_analyzer.collectors.options_expiry import OptionsExpiryCollector
from btc_analyzer.collectors.whale_txns import WhaleTxnsCollector
from btc_analyzer.collectors.news import NewsCollector
from btc_analyzer.collectors.etf_flows import EtfFlowsCollector
from btc_analyzer.collectors.econ_calendar import EconCalendarCollector
from btc_analyzer.collectors.geopolitics import GeopoliticsCollector
from btc_analyzer.collectors.regulatory import RegulatoryCollector
from btc_analyzer.collectors.fed_rates import FedRatesCollector

ALL_COLLECTORS = [
    BtcPriceCollector,
    FearGreedCollector,
    FundingRatesCollector,
    DxyCollector,
    OilPricesCollector,
    OptionsExpiryCollector,
    WhaleTxnsCollector,
    NewsCollector,
    EtfFlowsCollector,
    EconCalendarCollector,
    GeopoliticsCollector,
    RegulatoryCollector,
    FedRatesCollector,
]

QUICK_COLLECTORS = [
    BtcPriceCollector,
    FearGreedCollector,
    FundingRatesCollector,
    DxyCollector,
    OilPricesCollector,
    OptionsExpiryCollector,
    WhaleTxnsCollector,
    FedRatesCollector,
]
