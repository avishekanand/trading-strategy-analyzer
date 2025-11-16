#!/usr/bin/env python3
"""
Custom Trading Strategies Example
================================

This file demonstrates how to create and register custom trading strategies
using the extensible framework provided by the backtesting tool.

Usage:
    1. Create your strategy class inheriting from BaseStrategy
    2. Implement the required methods
    3. Register your strategy with the StrategyRegistry
    4. Run backtests using the main tool

Example:
    python custom_strategies_example.py  # Demo the custom strategies
    python backtest_main.py              # Will include custom strategies
"""

import backtrader as bt
import numpy as np
from strategies import BaseStrategy, StrategyRegistry


class MovingAverageCrossover(BaseStrategy):
    """
    Moving Average Crossover Strategy
    
    This strategy uses two moving averages (fast and slow) to generate
    buy and sell signals based on crossovers.
    
    - Buy when fast MA crosses above slow MA (golden cross)
    - Sell when fast MA crosses below slow MA (death cross)
    """
    
    params = dict(
        fast_period=10,     # Fast moving average period
        slow_period=30,     # Slow moving average period
    )
    
    def init_strategy(self):
        # Create moving averages
        self.fast_ma = bt.indicators.SMA(self.data.close, period=self.params.fast_period)
        self.slow_ma = bt.indicators.SMA(self.data.close, period=self.params.slow_period)
        
        # Create crossover signal
        self.crossover = bt.indicators.CrossOver(self.fast_ma, self.slow_ma)
    
    def next(self):
        # Wait for indicators to be ready
        if len(self.data) < self.params.slow_period:
            return
        
        if not self.position:
            # Buy on bullish crossover
            if self.crossover > 0:
                self.buy_with_size()
                self.log(f"MA Crossover BUY: Fast={self.fast_ma[0]:.2f}, Slow={self.slow_ma[0]:.2f}")
        else:
            # Sell on bearish crossover
            if self.crossover < 0:
                self.sell_position("MA Crossover SELL")
                self.log(f"MA Crossover SELL: Fast={self.fast_ma[0]:.2f}, Slow={self.slow_ma[0]:.2f}")


class RSIStrategy(BaseStrategy):
    """
    RSI (Relative Strength Index) Strategy
    
    This strategy uses RSI to identify overbought and oversold conditions:
    - Buy when RSI < 30 (oversold)
    - Sell when RSI > 70 (overbought)
    """
    
    params = dict(
        rsi_period=14,      # RSI calculation period
        oversold=30,        # Oversold threshold
        overbought=70,      # Overbought threshold
    )
    
    def init_strategy(self):
        # Create RSI indicator
        self.rsi = bt.indicators.RSI(self.data.close, period=self.params.rsi_period)
    
    def next(self):
        # Wait for RSI to be ready
        if len(self.data) < self.params.rsi_period:
            return
        
        current_rsi = self.rsi[0]
        
        if not self.position:
            # Buy when oversold
            if current_rsi < self.params.oversold:
                self.buy_with_size()
                self.log(f"RSI BUY: RSI={current_rsi:.2f} (oversold)")
        else:
            # Sell when overbought
            if current_rsi > self.params.overbought:
                self.sell_position("RSI overbought")
                self.log(f"RSI SELL: RSI={current_rsi:.2f} (overbought)")


class BollingerBandsStrategy(BaseStrategy):
    """
    Bollinger Bands Strategy
    
    This strategy uses Bollinger Bands to identify potential reversal points:
    - Buy when price touches lower band (potential bounce)
    - Sell when price touches upper band (potential reversal)
    """
    
    params = dict(
        bb_period=20,       # Bollinger Bands period
        bb_dev=2.0,         # Standard deviation multiplier
    )
    
    def init_strategy(self):
        # Create Bollinger Bands
        self.bb = bt.indicators.BollingerBands(
            self.data.close, 
            period=self.params.bb_period,
            devfactor=self.params.bb_dev
        )
        
        self.bb_top = self.bb.lines.top
        self.bb_mid = self.bb.lines.mid
        self.bb_bot = self.bb.lines.bot
    
    def next(self):
        # Wait for Bollinger Bands to be ready
        if len(self.data) < self.params.bb_period:
            return
        
        current_price = self.data.close[0]
        
        if not self.position:
            # Buy when price touches lower band
            if current_price <= self.bb_bot[0]:
                self.buy_with_size()
                self.log(f"BB BUY: Price={current_price:.2f}, Lower Band={self.bb_bot[0]:.2f}")
        else:
            # Sell when price touches upper band
            if current_price >= self.bb_top[0]:
                self.sell_position("BB upper band")
                self.log(f"BB SELL: Price={current_price:.2f}, Upper Band={self.bb_top[0]:.2f}")


class MomentumStrategy(BaseStrategy):
    """
    Momentum Strategy
    
    This strategy follows price momentum:
    - Buy when momentum is positive and increasing
    - Sell when momentum turns negative
    """
    
    params = dict(
        momentum_period=10,     # Momentum calculation period
        min_momentum=0.02,      # Minimum momentum threshold (2%)
    )
    
    def init_strategy(self):
        # Create momentum indicator (Rate of Change)
        self.momentum = bt.indicators.ROC(self.data.close, period=self.params.momentum_period)
        
        # Create momentum trend (is momentum increasing?)
        self.momentum_trend = self.momentum - self.momentum(-1)
    
    def next(self):
        # Wait for momentum to be ready
        if len(self.data) < self.params.momentum_period + 1:
            return
        
        current_momentum = self.momentum[0]
        momentum_trend = self.momentum_trend[0]
        
        if not self.position:
            # Buy when momentum is positive and increasing
            if (current_momentum > self.params.min_momentum and 
                momentum_trend > 0):
                self.buy_with_size()
                self.log(f"MOMENTUM BUY: Momentum={current_momentum:.3f}, Trend={momentum_trend:.3f}")
        else:
            # Sell when momentum turns negative
            if current_momentum < -self.params.min_momentum:
                self.sell_position("Negative momentum")
                self.log(f"MOMENTUM SELL: Momentum={current_momentum:.3f}")


class VolumeWeightedStrategy(BaseStrategy):
    """
    Volume-Weighted Strategy
    
    This strategy considers volume in trading decisions:
    - Only buy on high volume (above average)
    - Use volume-weighted average price for entry timing
    """
    
    params = dict(
        volume_period=20,       # Period for volume average
        volume_threshold=1.5,   # Volume must be 1.5x average
        price_period=10,        # Period for price average
    )
    
    def init_strategy(self):
        # Create volume indicators
        self.volume_avg = bt.indicators.SMA(self.data.volume, period=self.params.volume_period)
        
        # Create price indicators
        self.price_avg = bt.indicators.SMA(self.data.close, period=self.params.price_period)
        
        # Volume-weighted average price (simplified)
        self.vwap = bt.indicators.WeightedAverage(
            self.data.close, 
            self.data.volume, 
            period=self.params.price_period
        )
    
    def next(self):
        # Wait for indicators to be ready
        if len(self.data) < max(self.params.volume_period, self.params.price_period):
            return
        
        current_price = self.data.close[0]
        current_volume = self.data.volume[0]
        avg_volume = self.volume_avg[0]
        
        if not self.position:
            # Buy when: high volume + price above VWAP
            if (current_volume > avg_volume * self.params.volume_threshold and
                current_price > self.vwap[0]):
                self.buy_with_size()
                self.log(f"VOLUME BUY: Volume={current_volume:.0f} (avg={avg_volume:.0f}), Price={current_price:.2f}, VWAP={self.vwap[0]:.2f}")
        else:
            # Sell when price falls below VWAP on high volume
            if (current_volume > avg_volume * self.params.volume_threshold and
                current_price < self.vwap[0]):
                self.sell_position("Price below VWAP on high volume")
                self.log(f"VOLUME SELL: Price={current_price:.2f}, VWAP={self.vwap[0]:.2f}")


def register_custom_strategies():
    """
    Register all custom strategies with the main registry
    
    This function demonstrates how to add custom strategies to the system.
    Once registered, they will be available in the main backtesting tool.
    """
    
    # Register Moving Average Crossover Strategy
    StrategyRegistry.register(
        'MA Crossover', 
        MovingAverageCrossover, 
        {
            'description': 'Moving average crossover strategy with golden/death cross signals',
            'buying_strategy': 'Buys when fast MA crosses above slow MA (golden cross)',
            'selling_strategy': 'Sells when fast MA crosses below slow MA (death cross)',
            'best_for': 'Trending markets with clear directional moves',
            'key_features': [
                '• Configurable MA periods (default: 10/30)',
                '• Clear entry/exit signals',
                '• Works well in trending markets',
                '• Avoids choppy sideways markets'
            ]
        }
    )
    
    # Register RSI Strategy
    StrategyRegistry.register(
        'RSI Strategy', 
        RSIStrategy, 
        {
            'description': 'RSI-based mean reversion strategy using overbought/oversold levels',
            'buying_strategy': 'Buys when RSI < 30 (oversold condition)',
            'selling_strategy': 'Sells when RSI > 70 (overbought condition)',
            'best_for': 'Range-bound markets with clear support/resistance',
            'key_features': [
                '• Configurable RSI period (default: 14)',
                '• Customizable overbought/oversold levels',
                '• Mean reversion approach',
                '• Good for volatile, range-bound stocks'
            ]
        }
    )
    
    # Register Bollinger Bands Strategy
    StrategyRegistry.register(
        'Bollinger Bands', 
        BollingerBandsStrategy, 
        {
            'description': 'Bollinger Bands strategy for volatility-based trading',
            'buying_strategy': 'Buys when price touches lower Bollinger Band',
            'selling_strategy': 'Sells when price touches upper Bollinger Band',
            'best_for': 'Markets with clear volatility cycles and mean reversion',
            'key_features': [
                '• Adaptive to volatility changes',
                '• Configurable period and deviation',
                '• Mean reversion signals',
                '• Works in various market conditions'
            ]
        }
    )
    
    # Register Momentum Strategy
    StrategyRegistry.register(
        'Momentum Strategy', 
        MomentumStrategy, 
        {
            'description': 'Momentum-following strategy based on rate of change',
            'buying_strategy': 'Buys when momentum is positive and increasing',
            'selling_strategy': 'Sells when momentum turns negative',
            'best_for': 'Strong trending markets with sustained directional moves',
            'key_features': [
                '• Follows price momentum trends',
                '• Configurable momentum period',
                '• Trend confirmation required',
                '• Good for breakout scenarios'
            ]
        }
    )
    
    # Register Volume-Weighted Strategy
    StrategyRegistry.register(
        'Volume Strategy', 
        VolumeWeightedStrategy, 
        {
            'description': 'Volume-weighted strategy considering trading volume in decisions',
            'buying_strategy': 'Buys on high volume when price is above VWAP',
            'selling_strategy': 'Sells on high volume when price falls below VWAP',
            'best_for': 'Liquid markets where volume provides meaningful signals',
            'key_features': [
                '• Volume confirmation required',
                '• VWAP-based entry/exit',
                '• High-volume breakout focus',
                '• Good for institutional-heavy stocks'
            ]
        }
    )


def demo_custom_strategies():
    """
    Demonstrate the custom strategies system
    """
    print("🚀 CUSTOM STRATEGIES DEMONSTRATION")
    print("=" * 50)
    
    print("📋 Built-in Strategies:")
    for name in StrategyRegistry.list_strategies():
        print(f"  ✅ {name}")
    
    print(f"\n🔧 Registering Custom Strategies...")
    register_custom_strategies()
    
    print(f"\n📋 All Available Strategies (Built-in + Custom):")
    for name in StrategyRegistry.list_strategies():
        strategy_class = StrategyRegistry.get_strategy(name)
        info = StrategyRegistry.get_strategy_info(name)
        print(f"  ✅ {name}: {info.get('description', 'No description')}")
    
    print(f"\n💡 Custom strategies are now available in the main backtesting tool!")
    print(f"💡 Run 'python backtest_main.py' to test all strategies including custom ones.")
    
    print(f"\n🎯 Example Custom Strategy Parameters:")
    ma_strategy = StrategyRegistry.get_strategy('MA Crossover')
    if ma_strategy:
        try:
            params = {k: getattr(ma_strategy.params, k) for k in ma_strategy.params._getkeys()}
            print(f"  MA Crossover parameters: {params}")
        except:
            print(f"  MA Crossover: Available (parameters can be viewed when instantiated)")


if __name__ == "__main__":
    # Run the demonstration
    demo_custom_strategies()
    
    print(f"\n" + "="*50)
    print("🎓 HOW TO CREATE YOUR OWN STRATEGIES:")
    print("="*50)
    print("""
1. Create a new class inheriting from BaseStrategy:
   
   class MyStrategy(BaseStrategy):
       params = dict(
           my_parameter=10,  # Your custom parameters
       )
       
       def init_strategy(self):
           # Initialize indicators here
           self.my_indicator = bt.indicators.SMA(self.data.close, period=self.params.my_parameter)
       
       def next(self):
           # Your trading logic here
           if not self.position and self.my_indicator[0] > self.data.close[0]:
               self.buy_with_size()
           elif self.position and self.my_indicator[0] < self.data.close[0]:
               self.sell_position("My exit condition")

2. Register your strategy:
   
   StrategyRegistry.register('My Strategy', MyStrategy, {
       'description': 'My custom strategy description',
       'buying_strategy': 'When to buy',
       'selling_strategy': 'When to sell',
       'best_for': 'What market conditions'
   })

3. Use in backtesting:
   
   python backtest_main.py  # Your strategy will be included automatically!

🔧 Available BaseStrategy methods:
  - self.buy_with_size()           # Buy with automatic position sizing
  - self.sell_position(reason)     # Sell entire position
  - self.log(message)              # Debug logging
  - self.calculate_position_size() # Manual position sizing

📊 Available indicators (via backtrader):
  - bt.indicators.SMA, EMA, RSI, MACD, BollingerBands
  - bt.indicators.ATR, Stochastic, Williams%R
  - bt.indicators.CrossOver, CrossUp, CrossDown
  - And many more...
""")
