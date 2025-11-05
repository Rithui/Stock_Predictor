import pandas as pd
import numpy as np
from typing import Tuple, Dict, Optional, List
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class TechnicalIndicators:
    """
    Comprehensive technical indicators calculator for stock analysis
    """
    
    @staticmethod
    def calculate_sma(data: pd.Series, window: int) -> pd.Series:
        """Simple Moving Average"""
        return data.rolling(window=window, min_periods=1).mean()
    
    @staticmethod
    def calculate_ema(data: pd.Series, window: int) -> pd.Series:
        """Exponential Moving Average"""
        return data.ewm(span=window, adjust=False).mean()
    
    @staticmethod
    def calculate_wma(data: pd.Series, window: int) -> pd.Series:
        """Weighted Moving Average"""
        weights = np.arange(1, window + 1)
        return data.rolling(window).apply(lambda x: np.dot(x, weights) / weights.sum(), raw=True)
    
    @staticmethod
    def calculate_rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """
        Relative Strength Index
        RSI = 100 - (100 / (1 + RS))
        RS = Average Gain / Average Loss
        """
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # Handle edge cases
        rsi = rsi.fillna(50)  # Neutral RSI for NaN values
        
        return rsi
    
    @staticmethod
    def calculate_macd(data: pd.Series, 
                      fast_period: int = 12, 
                      slow_period: int = 26, 
                      signal_period: int = 9) -> Dict[str, pd.Series]:
        """
        MACD (Moving Average Convergence Divergence)
        MACD Line = 12-day EMA - 26-day EMA
        Signal Line = 9-day EMA of MACD Line
        MACD Histogram = MACD Line - Signal Line
        """
        ema_fast = data.ewm(span=fast_period, adjust=False).mean()
        ema_slow = data.ewm(span=slow_period, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.Series, 
                                 window: int = 20, 
                                 num_std: float = 2) -> Dict[str, pd.Series]:
        """
        Bollinger Bands
        Middle Band = 20-day SMA
        Upper Band = Middle Band + (2 * 20-day standard deviation)
        Lower Band = Middle Band - (2 * 20-day standard deviation)
        """
        middle_band = data.rolling(window=window).mean()
        std = data.rolling(window=window).std()
        
        upper_band = middle_band + (std * num_std)
        lower_band = middle_band - (std * num_std)
        
        # Bollinger Band Width and %B
        band_width = upper_band - lower_band
        percent_b = (data - lower_band) / (upper_band - lower_band)
        
        return {
            'upper': upper_band,
            'middle': middle_band,
            'lower': lower_band,
            'width': band_width,
            'percent_b': percent_b
        }
    
    @staticmethod
    def calculate_stochastic(high: pd.Series, 
                           low: pd.Series, 
                           close: pd.Series, 
                           period: int = 14, 
                           smooth_k: int = 3, 
                           smooth_d: int = 3) -> Dict[str, pd.Series]:
        """
        Stochastic Oscillator
        %K = (Current Close - Lowest Low) / (Highest High - Lowest Low) * 100
        %D = 3-day SMA of %K
        """
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()
        
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        k_percent = k_percent.rolling(window=smooth_k).mean()
        
        d_percent = k_percent.rolling(window=smooth_d).mean()
        
        return {
            'k': k_percent,
            'd': d_percent
        }
    
    @staticmethod
    def calculate_atr(high: pd.Series, 
                     low: pd.Series, 
                     close: pd.Series, 
                     period: int = 14) -> pd.Series:
        """
        Average True Range (ATR)
        Measures volatility
        """
        high_low = high - low
        high_close = np.abs(high - close.shift())
        low_close = np.abs(low - close.shift())
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    @staticmethod
    def calculate_obv(close: pd.Series, volume: pd.Series) -> pd.Series:
        """
        On-Balance Volume (OBV)
        Measures buying and selling pressure
        """
        obv = (np.sign(close.diff()) * volume).fillna(0).cumsum()
        return obv
    
    @staticmethod
    def calculate_vwap(high: pd.Series, 
                      low: pd.Series, 
                      close: pd.Series, 
                      volume: pd.Series) -> pd.Series:
        """
        Volume Weighted Average Price (VWAP)
        """
        typical_price = (high + low + close) / 3
        vwap = (typical_price * volume).cumsum() / volume.cumsum()
        return vwap
    
    @staticmethod
    def calculate_fibonacci_retracements(high: float, low: float) -> Dict[str, float]:
        """
        Fibonacci Retracement Levels
        Key levels: 0%, 23.6%, 38.2%, 50%, 61.8%, 100%
        """
        diff = high - low
        
        return {
            'level_0': high,
            'level_236': high - (0.236 * diff),
            'level_382': high - (0.382 * diff),
            'level_500': high - (0.500 * diff),
            'level_618': high - (0.618 * diff),
            'level_786': high - (0.786 * diff),
            'level_100': low
        }
    
    @staticmethod
    def calculate_pivot_points(high: pd.Series, 
                              low: pd.Series, 
                              close: pd.Series) -> Dict[str, float]:
        """
        Pivot Points for Support and Resistance
        """
        # Use last values for calculation
        h = high.iloc[-1]
        l = low.iloc[-1]
        c = close.iloc[-1]
        
        pivot = (h + l + c) / 3
        
        return {
            'pivot': pivot,
            'r1': (2 * pivot) - l,  # Resistance 1
            'r2': pivot + (h - l),  # Resistance 2
            'r3': h + 2 * (pivot - l),  # Resistance 3
            's1': (2 * pivot) - h,  # Support 1
            's2': pivot - (h - l),  # Support 2
            's3': l - 2 * (h - pivot)  # Support 3
        }
    
    @staticmethod
    def calculate_cci(high: pd.Series, 
                     low: pd.Series, 
                     close: pd.Series, 
                     period: int = 20) -> pd.Series:
        """
        Commodity Channel Index (CCI)
        Identifies cyclical trends
        """
        typical_price = (high + low + close) / 3
        sma = typical_price.rolling(window=period).mean()
        mean_deviation = typical_price.rolling(window=period).apply(
            lambda x: np.mean(np.abs(x - x.mean()))
        )
        
        cci = (typical_price - sma) / (0.015 * mean_deviation)
        return cci
    
    @staticmethod
    def calculate_williams_r(high: pd.Series, 
                           low: pd.Series, 
                           close: pd.Series, 
                           period: int = 14) -> pd.Series:
        """
        Williams %R
        Momentum indicator measuring overbought and oversold levels
        """
        highest_high = high.rolling(window=period).max()
        lowest_low = low.rolling(window=period).min()
        
        williams_r = -100 * ((highest_high - close) / (highest_high - lowest_low))
        return williams_r
    
    @staticmethod
    def calculate_adx(high: pd.Series, 
                     low: pd.Series, 
                     close: pd.Series, 
                     period: int = 14) -> Dict[str, pd.Series]:
        """
        Average Directional Index (ADX)
        Measures trend strength
        """
        # Calculate True Range
        high_low = high - low
        high_close = np.abs(high - close.shift())
        low_close = np.abs(low - close.shift())
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        
        # Calculate Directional Movement
        up_move = high - high.shift()
        down_move = low.shift() - low
        
        pos_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
        neg_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
        
        # Smooth the values
        tr_smooth = pd.Series(true_range).rolling(window=period).sum()
        pos_dm_smooth = pd.Series(pos_dm).rolling(window=period).sum()
        neg_dm_smooth = pd.Series(neg_dm).rolling(window=period).sum()
        
        # Calculate DI+ and DI-
        pos_di = 100 * (pos_dm_smooth / tr_smooth)
        neg_di = 100 * (neg_dm_smooth / tr_smooth)
        
        # Calculate DX and ADX
        dx = 100 * (np.abs(pos_di - neg_di) / (pos_di + neg_di))
        adx = dx.rolling(window=period).mean()
        
        return {
            'adx': adx,
            'plus_di': pos_di,
            'minus_di': neg_di
        }
    
    @staticmethod
    def calculate_ichimoku(high: pd.Series, 
                          low: pd.Series, 
                          close: pd.Series) -> Dict[str, pd.Series]:
        """
        Ichimoku Cloud
        Japanese technical analysis system
        """
        # Tenkan-sen (Conversion Line): (9-period high + 9-period low) / 2
        nine_period_high = high.rolling(window=9).max()
        nine_period_low = low.rolling(window=9).min()
        tenkan_sen = (nine_period_high + nine_period_low) / 2
        
        # Kijun-sen (Base Line): (26-period high + 26-period low) / 2
        period26_high = high.rolling(window=26).max()
        period26_low = low.rolling(window=26).min()
        kijun_sen = (period26_high + period26_low) / 2
        
        # Senkou Span A (Leading Span A): (Tenkan-sen + Kijun-sen) / 2 (shifted 26 periods ahead)
        senkou_span_a = ((tenkan_sen + kijun_sen) / 2).shift(26)
        
        # Senkou Span B (Leading Span B): (52-period high + 52-period low) / 2 (shifted 26 periods ahead)
        period52_high = high.rolling(window=52).max()
        period52_low = low.rolling(window=52).min()
        senkou_span_b = ((period52_high + period52_low) / 2).shift(26)
        
        # Chikou Span (Lagging Span): Close price shifted 26 periods back
        chikou_span = close.shift(-26)
        
        return {
            'tenkan_sen': tenkan_sen,
            'kijun_sen': kijun_sen,
            'senkou_span_a': senkou_span_a,
            'senkou_span_b': senkou_span_b,
            'chikou_span': chikou_span
        }
    
    @staticmethod
    def calculate_money_flow_index(high: pd.Series, 
                                  low: pd.Series, 
                                  close: pd.Series, 
                                  volume: pd.Series, 
                                  period: int = 14) -> pd.Series:
        """
        Money Flow Index (MFI)
        Volume-weighted RSI
        """
        typical_price = (high + low + close) / 3
        raw_money_flow = typical_price * volume
        
        positive_flow = pd.Series(np.where(typical_price > typical_price.shift(), raw_money_flow, 0))
        negative_flow = pd.Series(np.where(typical_price < typical_price.shift(), raw_money_flow, 0))
        
        positive_flow_sum = positive_flow.rolling(window=period).sum()
        negative_flow_sum = negative_flow.rolling(window=period).sum()
        
        money_ratio = positive_flow_sum / negative_flow_sum
        mfi = 100 - (100 / (1 + money_ratio))
        
        return mfi
    
    @staticmethod
    def calculate_roc(data: pd.Series, period: int = 12) -> pd.Series:
        """
        Rate of Change (ROC)
        Momentum oscillator
        """
        roc = ((data - data.shift(period)) / data.shift(period)) * 100
        return roc
    
    @staticmethod
    def calculate_keltner_channels(high: pd.Series, 
                                  low: pd.Series, 
                                  close: pd.Series, 
                                  period: int = 20, 
                                  multiplier: float = 2) -> Dict[str, pd.Series]:
        """
        Keltner Channels
        Volatility-based envelope
        """
        typical_price = (high + low + close) / 3
        middle_line = typical_price.ewm(span=period, adjust=False).mean()
        
        atr = TechnicalIndicators.calculate_atr(high, low, close, period)
        
        upper_channel = middle_line + (multiplier * atr)
        lower_channel = middle_line - (multiplier * atr)
        
        return {
            'upper': upper_channel,
            'middle': middle_line,
            'lower': lower_channel
        }
    
    @staticmethod
    def calculate_donchian_channels(high: pd.Series, 
                                   low: pd.Series, 
                                   period: int = 20) -> Dict[str, pd.Series]:
        """
        Donchian Channels
        Trend-following indicator
        """
        upper_channel = high.rolling(window=period).max()
        lower_channel = low.rolling(window=period).min()
        middle_channel = (upper_channel + lower_channel) / 2
        
        return {
            'upper': upper_channel,
            'middle': middle_channel,
            'lower': lower_channel
        }
    
    @staticmethod
    def calculate_parabolic_sar(high: pd.Series, 
                               low: pd.Series, 
                               acceleration: float = 0.02, 
                               maximum: float = 0.2) -> pd.Series:
        """
        Parabolic SAR
        Stop and Reverse indicator
        """
        sar = close = low.iloc[0]
        long = True
        af = acceleration
        ep = high.iloc[0]
        
        sar_values = [sar]
        
        for i in range(1, len(high)):
            if long:
                sar = sar + af * (ep - sar)
                sar = min(sar, low.iloc[i-1], low.iloc[i-2] if i > 1 else low.iloc[i-1])
                
                if high.iloc[i] > ep:
                    ep = high.iloc[i]
                    af = min(af + acceleration, maximum)
                
                if low.iloc[i] <= sar:
                    long = False
                    sar = ep
                    ep = low.iloc[i]
                    af = acceleration
            else:
                sar = sar + af * (ep - sar)
                sar = max(sar, high.iloc[i-1], high.iloc[i-2] if i > 1 else high.iloc[i-1])
                
                if low.iloc[i] < ep:
                    ep = low.iloc[i]
                    af = min(af + acceleration, maximum)
                
                if high.iloc[i] >= sar:
                    long = True
                    sar = ep
                    ep = high.iloc[i]
                    af = acceleration
            
            sar_values.append(sar)
        
        return pd.Series(sar_values, index=high.index)
    
    @staticmethod
    def calculate_momentum(data: pd.Series, period: int = 10) -> pd.Series:
        """
        Momentum Indicator
        """
        momentum = data - data.shift(period)
        return momentum
    
    @staticmethod
    def calculate_trix(data: pd.Series, period: int = 14) -> pd.Series:
        """
        TRIX (Triple Exponential Average)
        Momentum oscillator
        """
        ema1 = data.ewm(span=period, adjust=False).mean()
        ema2 = ema1.ewm(span=period, adjust=False).mean()
        ema3 = ema2.ewm(span=period, adjust=False).mean()
        
        trix = (ema3 - ema3.shift()) / ema3.shift() * 10000
        return trix
    
    @staticmethod
    def calculate_awesome_oscillator(high: pd.Series, 
                                    low: pd.Series) -> pd.Series:
        """
        Awesome Oscillator
        Momentum indicator
        """
        midpoint = (high + low) / 2
        ao = midpoint.rolling(window=5).mean() - midpoint.rolling(window=34).mean()
        return ao
    
    @staticmethod
    def calculate_force_index(close: pd.Series, 
                             volume: pd.Series, 
                             period: int = 13) -> pd.Series:
        """
        Force Index
        Combines price and volume
        """
        force = close.diff() * volume
        force_index = force.ewm(span=period, adjust=False).mean()
        return force_index
    
    @staticmethod
    def calculate_ultimate_oscillator(high: pd.Series, 
                                     low: pd.Series, 
                                     close: pd.Series, 
                                     period1: int = 7, 
                                     period2: int = 14, 
                                     period3: int = 28) -> pd.Series:
        """
        Ultimate Oscillator
        Momentum oscillator using multiple timeframes
        """
        bp = close - pd.concat([low, close.shift()], axis=1).min(axis=1)
        tr = pd.concat([high - low, 
                       (high - close.shift()).abs(), 
                       (low - close.shift()).abs()], axis=1).max(axis=1)
        
        avg1 = bp.rolling(period1).sum() / tr.rolling(period1).sum()
        avg2 = bp.rolling(period2).sum() / tr.rolling(period2).sum()
        avg3 = bp.rolling(period3).sum() / tr.rolling(period3).sum()
        
        uo = 100 * ((4 * avg1) + (2 * avg2) + avg3) / 7
        return uo
    
    @staticmethod
    def calculate_support_resistance(high: pd.Series, 
                                    low: pd.Series, 
                                    close: pd.Series, 
                                    window: int = 20) -> Dict[str, List[float]]:
        """
        Calculate dynamic support and resistance levels
        """
        # Method 1: Using pivot points
        pivots = TechnicalIndicators.calculate_pivot_points(high, low, close)
        
        # Method 2: Using local maxima and minima
        local_max = high.rolling(window=window, center=True).max()
        local_min = low.rolling(window=window, center=True).min()
        
        # Identify significant levels
        resistance_levels = []
        support_levels = []
        
        # Add pivot-based levels
        resistance_levels.extend([pivots['r1'], pivots['r2'], pivots['r3']])
        support_levels.extend([pivots['s1'], pivots['s2'], pivots['s3']])
        
        # Add recent highs and lows
        recent_high = high.tail(window).max()
        recent_low = low.tail(window).min()
        resistance_levels.append(recent_high)
        support_levels.append(recent_low)
        
        # Sort levels
        resistance_levels.sort(reverse=True)
        support_levels.sort()
        
        return {
            'resistance': resistance_levels[:3],  # Top 3 resistance levels
            'support': support_levels[:3]  # Top 3 support levels
        }
    
    @staticmethod
    def calculate_trend_strength(close: pd.Series, period: int = 20) -> float:
        """
        Calculate trend strength (0-100)
        """
        returns = close.pct_change().dropna()
        
        # Linear regression slope
        x = np.arange(len(close))
        slope, _, r_value, _, _ = stats.linregress(x[-period:], close.tail(period))
        
        # Convert to percentage
        trend_strength = min(abs(r_value) * 100, 100)
        
        return trend_strength
    
    @staticmethod
    def calculate_volatility_metrics(close: pd.Series, 
                                    period: int = 20) -> Dict[str, float]:
        """
        Calculate various volatility metrics
        """
        returns = close.pct_change().dropna()
        
        # Standard deviation (volatility)
        volatility = returns.rolling(window=period).std()
        
        # Annualized volatility
        annualized_vol = volatility * np.sqrt(252)
        
        # Parkinson volatility (using high-low)
        # Note: This would need high and low data
        
        # Garman-Klass volatility
        # Note: This would need OHLC data
        
        return {
            'daily_volatility': volatility.iloc[-1],
            'annualized_volatility': annualized_vol.iloc[-1],
            'volatility_percentile': (volatility.iloc[-1] / volatility.max()) * 100
        }
    
    @staticmethod
    def get_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all indicators for a dataframe with OHLCV data
        """
        result = df.copy()
        
        # Moving Averages
        result['SMA_20'] = TechnicalIndicators.calculate_sma(df['Close'], 20)
        result['EMA_20'] = TechnicalIndicators.calculate_ema(df['Close'], 20)
        result['WMA_20'] = TechnicalIndicators.calculate_wma(df['Close'], 20)
        
        # Momentum Indicators
        result['RSI'] = TechnicalIndicators.calculate_rsi(df['Close'])
        
        macd_data = TechnicalIndicators.calculate_macd(df['Close'])
        result['MACD'] = macd_data['macd']
        result['MACD_Signal'] = macd_data['signal']
        result['MACD_Histogram'] = macd_data['histogram']
        
        stoch_data = TechnicalIndicators.calculate_stochastic(df['High'], df['Low'], df['Close'])
        result['Stoch_K'] = stoch_data['k']
        result['Stoch_D'] = stoch_data['d']
        
        # Volatility Indicators
        bb_data = TechnicalIndicators.calculate_bollinger_bands(df['Close'])
        result['BB_Upper'] = bb_data['upper']
        result['BB_Middle'] = bb_data['middle']
        result['BB_Lower'] = bb_data['lower']
        result['BB_Width'] = bb_data['width']
        result['BB_PercentB'] = bb_data['percent_b']
        
        result['ATR'] = TechnicalIndicators.calculate_atr(df['High'], df['Low'], df['Close'])
        
        kc_data = TechnicalIndicators.calculate_keltner_channels(df['High'], df['Low'], df['Close'])
        result['KC_Upper'] = kc_data['upper']
        result['KC_Middle'] = kc_data['middle']
        result['KC_Lower'] = kc_data['lower']
        
        dc_data = TechnicalIndicators.calculate_donchian_channels(df['High'], df['Low'])
        result['DC_Upper'] = dc_data['upper']
        result['DC_Middle'] = dc_data['middle']
        result['DC_Lower'] = dc_data['lower']
        
        # Volume Indicators
        result['OBV'] = TechnicalIndicators.calculate_obv(df['Close'], df['Volume'])
        result['VWAP'] = TechnicalIndicators.calculate_vwap(df['High'], df['Low'], df['Close'], df['Volume'])
        result['MFI'] = TechnicalIndicators.calculate_money_flow_index(df['High'], df['Low'], df['Close'], df['Volume'])
        result['Force_Index'] = TechnicalIndicators.calculate_force_index(df['Close'], df['Volume'])
        
        # Trend Indicators
        adx_data = TechnicalIndicators.calculate_adx(df['High'], df['Low'], df['Close'])
        result['ADX'] = adx_data['adx']
        result['DI_Plus'] = adx_data['plus_di']
        result['DI_Minus'] = adx_data['minus_di']
        
        result['SAR'] = TechnicalIndicators.calculate_parabolic_sar(df['High'], df['Low'])
        
        ichimoku_data = TechnicalIndicators.calculate_ichimoku(df['High'], df['Low'], df['Close'])
        result['Ichimoku_Tenkan'] = ichimoku_data['tenkan_sen']
        result['Ichimoku_Kijun'] = ichimoku_data['kijun_sen']
        result['Ichimoku_SpanA'] = ichimoku_data['senkou_span_a']
        result['Ichimoku_SpanB'] = ichimoku_data['senkou_span_b']
        
        # Other Indicators
        result['CCI'] = TechnicalIndicators.calculate_cci(df['High'], df['Low'], df['Close'])
        result['Williams_R'] = TechnicalIndicators.calculate_williams_r(df['High'], df['Low'], df['Close'])
        result['ROC'] = TechnicalIndicators.calculate_roc(df['Close'])
        result['Momentum'] = TechnicalIndicators.calculate_momentum(df['Close'])
        result['TRIX'] = TechnicalIndicators.calculate_trix(df['Close'])
        result['AO'] = TechnicalIndicators.calculate_awesome_oscillator(df['High'], df['Low'])
        result['UO'] = TechnicalIndicators.calculate_ultimate_oscillator(df['High'], df['Low'], df['Close'])
        
        return result
    
    @staticmethod
    def generate_signals(df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on technical indicators
        """
        signals = pd.DataFrame(index=df.index)
        
        # RSI Signals
        signals['RSI_Buy'] = (df['RSI'] < 30).astype(int)
        signals['RSI_Sell'] = (df['RSI'] > 70).astype(int)
        
        # MACD Signals
        signals['MACD_Buy'] = ((df['MACD'] > df['MACD_Signal']) & 
                               (df['MACD'].shift() <= df['MACD_Signal'].shift())).astype(int)
        signals['MACD_Sell'] = ((df['MACD'] < df['MACD_Signal']) & 
                                (df['MACD'].shift() >= df['MACD_Signal'].shift())).astype(int)
        
        # Bollinger Bands Signals
        signals['BB_Buy'] = (df['Close'] < df['BB_Lower']).astype(int)
        signals['BB_Sell'] = (df['Close'] > df['BB_Upper']).astype(int)
        
        # Moving Average Crossover
        signals['MA_Buy'] = ((df['SMA_20'] > df['SMA_50']) & 
                             (df['SMA_20'].shift() <= df['SMA_50'].shift())).astype(int)
        signals['MA_Sell'] = ((df['SMA_20'] < df['SMA_50']) & 
                              (df['SMA_20'].shift() >= df['SMA_50'].shift())).astype(int)
        
        # Stochastic Signals
        signals['Stoch_Buy'] = ((df['Stoch_K'] < 20) & (df['Stoch_D'] < 20)).astype(int)
        signals['Stoch_Sell'] = ((df['Stoch_K'] > 80) & (df['Stoch_D'] > 80)).astype(int)
        
        # Combine signals
        signals['Total_Buy'] = signals[[col for col in signals.columns if 'Buy' in col]].sum(axis=1)
        signals['Total_Sell'] = signals[[col for col in signals.columns if 'Sell' in col]].sum(axis=1)
        
        # Generate final signal
        signals['Signal'] = 'HOLD'
        signals.loc[signals['Total_Buy'] >= 3, 'Signal'] = 'BUY'
        signals.loc[signals['Total_Sell'] >= 3, 'Signal'] = 'SELL'
        
        return signals


# Utility functions for quick analysis
def quick_analysis(df: pd.DataFrame) -> Dict:
    """
    Perform quick technical analysis on stock data
    """
    ti = TechnicalIndicators()
    
    # Calculate key indicators
    current_price = df['Close'].iloc[-1]
    rsi = ti.calculate_rsi(df['Close']).iloc[-1]
    
    macd_data = ti.calculate_macd(df['Close'])
    macd_current = macd_data['macd'].iloc[-1]
    macd_signal = macd_data['signal'].iloc[-1]
    
    bb_data = ti.calculate_bollinger_bands(df['Close'])
    bb_position = bb_data['percent_b'].iloc[-1]
    
    # Calculate trend
    sma_20 = ti.calculate_sma(df['Close'], 20).iloc[-1]
    sma_50 = ti.calculate_sma(df['Close'], 50).iloc[-1]
    trend = "BULLISH" if sma_20 > sma_50 else "BEARISH"
    
    # Support and Resistance
    sr_levels = ti.calculate_support_resistance(df['High'], df['Low'], df['Close'])
    
    # Volatility
    volatility = ti.calculate_volatility_metrics(df['Close'])
    
    # Generate signal
    signal = "NEUTRAL"
    if rsi < 30 and bb_position < 0.2:
        signal = "STRONG BUY"
    elif rsi < 40 and macd_current > macd_signal:
        signal = "BUY"
    elif rsi > 70 and bb_position > 0.8:
        signal = "STRONG SELL"
    elif rsi > 60 and macd_current < macd_signal:
        signal = "SELL"
    
    return {
        'current_price': current_price,
        'trend': trend,
        'signal': signal,
        'rsi': rsi,
        'macd': macd_current,
        'bollinger_position': bb_position * 100,
        'support_levels': sr_levels['support'],
        'resistance_levels': sr_levels['resistance'],
        'volatility': volatility['annualized_volatility'] * 100,
        'sma_20': sma_20,
        'sma_50': sma_50
    }