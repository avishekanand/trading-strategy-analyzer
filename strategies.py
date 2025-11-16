#!/usr/bin/env python3
"""
Trading Strategies Module
========================

This module provides a base class and framework for implementing custom trading strategies.
It includes all built-in strategies and provides an easy way to extend with new ones.

Usage:
    from strategies import BaseStrategy, StrategyRegistry
    
    # Create custom strategy
    class MyStrategy(BaseStrategy):
        def next(self):
            # Your strategy logic here
            pass
    
    # Register and use
    StrategyRegistry.register('My Strategy', MyStrategy)
"""

import backtrader as bt
import numpy as np
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional, Any


class BaseStrategy(bt.Strategy):
    """
    Base class for all trading strategies with common functionality
    
    This class provides:
    - Standardized parameter handling
    - Common utility methods
    - Consistent buying logic
    - Performance tracking
    - Extensible framework for custom strategies
    """
    
    # Default parameters that can be overridden
    params = dict(
        # Common parameters for all strategies
        initial_cash=100000,        # Starting capital
        commission=0.001,           # Commission rate (0.1%)
        position_size_pct=0.99,     # Percentage of cash to use for positions
        
        # Strategy-specific parameters (override in subclasses)
        debug=False,                # Enable debug output
    )
    
    def __init__(self):
        """Initialize the strategy with common setup"""
        super().__init__()
        
        # Common attributes
        self.order = None
        self.position_entered = False
        self.entry_price = None
        self.entry_date = None
        
        # Performance tracking
        self.trades_count = 0
        self.winning_trades = 0
        self.losing_trades = 0
        
        # Debug mode
        self.debug = self.params.debug
        
        # Call strategy-specific initialization
        self.init_strategy()
    
    def init_strategy(self):
        """Override this method for strategy-specific initialization"""
        pass
    
    def log(self, message: str, level: str = "INFO"):
        """Logging utility for debugging"""
        if self.debug:
            date = self.datas[0].datetime.date(0)
            print(f"[{date}] {level}: {message}")
    
    def calculate_position_size(self, price: float) -> int:
        """
        Calculate the number of shares to buy based on available cash
        
        Args:
            price: Current price per share
            
        Returns:
            int: Number of shares to buy
        """
        available_cash = self.broker.getcash()
        max_investment = available_cash * self.params.position_size_pct
        shares = int(max_investment / price) if price > 0 else 0
        
        self.log(f"Position sizing: Cash=${available_cash:.2f}, Price=${price:.2f}, Shares={shares}")
        return shares
    
    def buy_with_size(self, size: Optional[int] = None) -> Optional[bt.Order]:
        """
        Buy stocks with proper position sizing
        
        Args:
            size: Number of shares to buy (if None, calculates automatically)
            
        Returns:
            Order object or None
        """
        if size is None:
            size = self.calculate_position_size(self.data.close[0])
        
        if size > 0:
            order = self.buy(size=size)
            self.log(f"BUY ORDER: {size} shares at ${self.data.close[0]:.2f}")
            return order
        else:
            self.log("Cannot buy: insufficient funds or invalid price", "WARNING")
            return None
    
    def sell_position(self, reason: str = "Strategy signal") -> Optional[bt.Order]:
        """
        Sell entire position
        
        Args:
            reason: Reason for selling (for logging)
            
        Returns:
            Order object or None
        """
        if self.position:
            order = self.sell()
            self.log(f"SELL ORDER: {reason} at ${self.data.close[0]:.2f}")
            return order
        return None
    
    def notify_order(self, order):
        """Handle order notifications"""
        if order.status in [order.Completed]:
            if order.isbuy():
                self.position_entered = True
                self.entry_price = order.executed.price
                self.entry_date = self.datas[0].datetime.date(0)
                self.log(f"BUY EXECUTED: Price=${order.executed.price:.2f}, Size={order.executed.size}")
            elif order.issell():
                self.position_entered = False
                self.log(f"SELL EXECUTED: Price=${order.executed.price:.2f}, Size={order.executed.size}")
        
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log(f"ORDER FAILED: Status={order.status}", "ERROR")
        
        self.order = None
    
    def notify_trade(self, trade):
        """Handle trade notifications for performance tracking"""
        if trade.isclosed:
            self.trades_count += 1
            if trade.pnl > 0:
                self.winning_trades += 1
            else:
                self.losing_trades += 1
            
            self.log(f"TRADE CLOSED: PnL=${trade.pnl:.2f}, Total trades={self.trades_count}")
    
    def next(self):
        """
        Main strategy logic - should be implemented by subclasses
        
        This method is called for each bar of data and should contain
        the core trading logic for the strategy.
        """
        raise NotImplementedError("Subclasses must implement the next() method")
    
    def get_strategy_info(self) -> Dict[str, Any]:
        """
        Return strategy information for documentation
        
        Returns:
            Dictionary with strategy details
        """
        return {
            'name': self.__class__.__name__,
            'description': self.__doc__ or 'No description available',
            'parameters': dict(self.params._getkeys()),
            'trades_count': getattr(self, 'trades_count', 0),
            'winning_trades': getattr(self, 'winning_trades', 0),
            'losing_trades': getattr(self, 'losing_trades', 0)
        }


class StrategyRegistry:
    """
    Registry for managing and discovering trading strategies
    
    This class provides a centralized way to register, discover, and instantiate
    trading strategies, making it easy to extend the system with new strategies.
    """
    
    _strategies: Dict[str, type] = {}
    _strategy_info: Dict[str, Dict[str, Any]] = {}
    
    @classmethod
    def register(cls, name: str, strategy_class: type, info: Optional[Dict[str, Any]] = None):
        """
        Register a new strategy
        
        Args:
            name: Human-readable name for the strategy
            strategy_class: The strategy class (must inherit from BaseStrategy)
            info: Optional additional information about the strategy
        """
        if not issubclass(strategy_class, BaseStrategy):
            raise ValueError(f"Strategy {strategy_class.__name__} must inherit from BaseStrategy")
        
        cls._strategies[name] = strategy_class
        cls._strategy_info[name] = info or {}
        print(f"✅ Registered strategy: {name}")
    
    @classmethod
    def get_strategy(cls, name: str) -> Optional[type]:
        """Get a strategy class by name"""
        return cls._strategies.get(name)
    
    @classmethod
    def list_strategies(cls) -> List[str]:
        """List all registered strategy names"""
        return list(cls._strategies.keys())
    
    @classmethod
    def get_all_strategies(cls) -> Dict[str, type]:
        """Get all registered strategies"""
        return cls._strategies.copy()
    
    @classmethod
    def get_strategy_info(cls, name: str) -> Dict[str, Any]:
        """Get information about a specific strategy"""
        return cls._strategy_info.get(name, {})
    
    @classmethod
    def create_strategy_list(cls) -> List[Tuple[str, type]]:
        """Create a list of (name, class) tuples for easy iteration"""
        return [(name, strategy_class) for name, strategy_class in cls._strategies.items()]


# Built-in Strategy Implementations
# =================================

class BuyHold(BaseStrategy):
    """
    Buy and Hold Strategy
    
    The simplest baseline strategy that buys on the first day and holds
    until the end of the backtesting period.
    """
    
    def next(self):
        if not self.position and not self.position_entered:
            self.buy_with_size()


class FixedStopLoss(BaseStrategy):
    """
    Fixed Stop-Loss Strategy
    
    Implements a fixed percentage stop-loss with immediate re-entry.
    """
    
    params = dict(
        stop_loss=0.1,  # 10% stop-loss
    )
    
    def next(self):
        if not self.position:
            # Enter position if not already in
            if not self.order:
                self.buy_with_size()
        else:
            # Check stop-loss condition
            current_price = self.data.close[0]
            if self.entry_price and current_price <= self.entry_price * (1 - self.params.stop_loss):
                self.sell_position("Stop-loss triggered")


class TrailingStop(BaseStrategy):
    """
    Trailing Stop Strategy
    
    Implements a trailing stop-loss that follows the price upward.
    """
    
    params = dict(
        trail_percent=0.10,     # 10% trailing distance
        initial_stop=0.10,      # Initial stop-loss
    )
    
    def init_strategy(self):
        self.highest_price = 0
        self.trailing_stop_price = 0
    
    def next(self):
        if not self.position:
            if not self.order:
                self.buy_with_size()
                self.highest_price = self.data.close[0]
                self.trailing_stop_price = self.highest_price * (1 - self.params.initial_stop)
        else:
            current_price = self.data.close[0]
            
            # Update highest price and trailing stop
            if current_price > self.highest_price:
                self.highest_price = current_price
                new_stop = self.highest_price * (1 - self.params.trail_percent)
                if new_stop > self.trailing_stop_price:
                    self.trailing_stop_price = new_stop
                    self.log(f"Trailing stop updated to ${self.trailing_stop_price:.2f}")
            
            # Check if trailing stop is hit
            if current_price <= self.trailing_stop_price:
                self.sell_position("Trailing stop triggered")


class ATRStop(BaseStrategy):
    """
    ATR-Based Stop Strategy
    
    Uses Average True Range for volatility-adjusted stop-losses.
    """
    
    params = dict(
        atr_period=14,          # ATR calculation period
        atr_multiplier=2.0,     # Stop distance multiplier
        min_stop=0.05,          # Minimum stop-loss (5%)
        max_stop=0.20,          # Maximum stop-loss (20%)
    )
    
    def init_strategy(self):
        self.atr = bt.indicators.ATR(self.data, period=self.params.atr_period)
        self.stop_price = 0
    
    def next(self):
        # Wait for ATR to be calculated
        if len(self.data) < self.params.atr_period:
            return
        
        if not self.position:
            if not self.order:
                self.buy_with_size()
        else:
            current_price = self.data.close[0]
            atr_value = self.atr[0]
            
            # Calculate ATR-based stop distance
            atr_stop_distance = atr_value * self.params.atr_multiplier
            stop_percentage = atr_stop_distance / current_price
            
            # Apply min/max constraints
            stop_percentage = max(self.params.min_stop, min(stop_percentage, self.params.max_stop))
            
            self.stop_price = self.entry_price * (1 - stop_percentage) if self.entry_price else 0
            
            if current_price <= self.stop_price:
                self.sell_position(f"ATR stop triggered (ATR={atr_value:.2f})")


class ReentryLogic(BaseStrategy):
    """
    Re-entry Logic Strategy
    
    Sophisticated re-entry rules with cooling-off periods and momentum filters.
    """
    
    params = dict(
        stop_loss=0.10,             # Stop-loss threshold
        reentry_threshold=0.02,     # Re-entry price threshold
        cooloff_bars=5,             # Cooling-off period
        max_daily_trades=3,         # Daily trade limit
        momentum_period=10,         # Momentum calculation period
    )
    
    def init_strategy(self):
        self.last_exit_bar = -999
        self.daily_trades = 0
        self.last_trade_date = None
        self.momentum = bt.indicators.ROC(self.data.close, period=self.params.momentum_period)
    
    def next(self):
        current_date = self.datas[0].datetime.date(0)
        
        # Reset daily trade counter
        if self.last_trade_date != current_date:
            self.daily_trades = 0
            self.last_trade_date = current_date
        
        if not self.position:
            # Check re-entry conditions
            bars_since_exit = len(self.data) - self.last_exit_bar
            can_reenter = (
                bars_since_exit >= self.params.cooloff_bars and
                self.daily_trades < self.params.max_daily_trades and
                len(self.data) >= self.params.momentum_period
            )
            
            if can_reenter and self.momentum[0] > 0:  # Positive momentum
                self.buy_with_size()
                self.daily_trades += 1
        else:
            # Check stop-loss
            current_price = self.data.close[0]
            if self.entry_price and current_price <= self.entry_price * (1 - self.params.stop_loss):
                self.sell_position("Stop-loss triggered")
                self.last_exit_bar = len(self.data)
                self.daily_trades += 1


# Register all built-in strategies
def register_builtin_strategies():
    """Register all built-in strategies with the registry"""
    
    strategies_to_register = [
        ('Buy & Hold', BuyHold, {
            'description': 'The simplest baseline strategy',
            'buying_strategy': 'Invests ALL available cash on the very first trading day',
            'selling_strategy': 'NEVER sells - holds until the end of the period',
            'best_for': 'Strong bull markets and long-term growth assets'
        }),
        ('Fixed Stop-Loss', FixedStopLoss, {
            'description': 'Risk management through fixed percentage stop-losses',
            'buying_strategy': 'Invests ALL available cash whenever not in a position',
            'selling_strategy': 'Sells entire position if price drops 10% below entry price',
            'best_for': 'Volatile markets where limiting downside is crucial'
        }),
        ('Trailing Stop', TrailingStop, {
            'description': 'Dynamic stop-loss that follows price upward',
            'buying_strategy': 'Invests ALL available cash when entering positions',
            'selling_strategy': 'Stop-loss trails 10% below the highest price achieved since entry',
            'best_for': 'Trending markets with sustained upward momentum'
        }),
        ('ATR-Based Stop', ATRStop, {
            'description': 'Volatility-adjusted stop-losses using Average True Range',
            'buying_strategy': 'Invests ALL available cash after 14-day ATR calculation period',
            'selling_strategy': 'Stop-loss distance = 2x ATR (adapts to market volatility)',
            'best_for': 'Markets with changing volatility regimes'
        }),
        ('Re-entry Logic', ReentryLogic, {
            'description': 'Sophisticated re-entry rules with multiple filters',
            'buying_strategy': 'Invests ALL available cash when ALL re-entry conditions are met',
            'selling_strategy': '10% fixed stop-loss with complex re-entry logic',
            'best_for': 'Reducing overtrading and improving entry timing'
        })
    ]
    
    for name, strategy_class, info in strategies_to_register:
        StrategyRegistry.register(name, strategy_class, info)


# Auto-register built-in strategies when module is imported
register_builtin_strategies()


# Example custom strategy for demonstration
class ExampleCustomStrategy(BaseStrategy):
    """
    Example Custom Strategy
    
    This is an example of how to create a custom strategy.
    It implements a simple moving average crossover strategy.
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


# Register the example strategy (commented out by default)
# StrategyRegistry.register('MA Crossover', ExampleCustomStrategy, {
#     'description': 'Moving average crossover strategy',
#     'buying_strategy': 'Buys when fast MA crosses above slow MA',
#     'selling_strategy': 'Sells when fast MA crosses below slow MA',
#     'best_for': 'Trending markets with clear directional moves'
# })


if __name__ == "__main__":
    # Demo the registry system
    print("🚀 STRATEGY REGISTRY DEMO")
    print("=" * 40)
    
    print(f"📋 Registered Strategies ({len(StrategyRegistry.list_strategies())}):")
    for name in StrategyRegistry.list_strategies():
        strategy_class = StrategyRegistry.get_strategy(name)
        info = StrategyRegistry.get_strategy_info(name)
        print(f"  ✅ {name}: {strategy_class.__name__}")
        if 'description' in info:
            print(f"     📝 {info['description']}")
    
    print(f"\n🔧 Example: Getting a strategy")
    buy_hold = StrategyRegistry.get_strategy('Buy & Hold')
    print(f"  Strategy class: {buy_hold}")
    print(f"  Parameters: {dict(buy_hold.params._getkeys()) if hasattr(buy_hold, 'params') else 'None'}")
