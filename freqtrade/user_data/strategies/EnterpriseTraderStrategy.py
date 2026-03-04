from pandas import DataFrame

try:
    from freqtrade.strategy import IStrategy
    import talib.abstract as ta
except Exception:  # pragma: no cover
    IStrategy = object
    ta = None


class EnterpriseTraderStrategy(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "1h"
    can_short = False
    minimal_roi = {"0": 0.02}
    stoploss = -0.10

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        if ta is None:
            return dataframe
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        if "rsi" in dataframe:
            dataframe.loc[dataframe["rsi"] < 30, "enter_long"] = 1
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        if "rsi" in dataframe:
            dataframe.loc[dataframe["rsi"] > 65, "exit_long"] = 1
        return dataframe
