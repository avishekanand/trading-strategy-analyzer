# Trading Strategy Analyzer

A comprehensive, extensible Python framework for backtesting and comparing trading strategies across multiple assets. Features 5 built-in strategies, easy custom strategy development, normalized price comparisons, and professional performance analysis with automated chart generation.

## 🚀 Features

- **🔧 Extensible Framework**: Easy custom strategy development with BaseStrategy class
- **📈 Normalized Price Charts**: Compare multiple stocks on the same plot (NEW!)
- **5️⃣ Built-in Strategies**: Buy & Hold, Fixed Stop-Loss, Trailing Stop, ATR-Based Stop, Re-entry Logic
- **🌐 Multi-Asset Support**: Stocks, ETFs, cryptocurrencies (any Yahoo Finance symbol)
- **⚡ Command-Line Interface**: Easy customization of stocks, dates, and parameters
- **📊 Comprehensive Analysis**: Returns, Sharpe ratios, maximum drawdowns, success rates
- **📈 Professional Visualizations**: Dual chart system (price comparison + strategy analysis)
- **🧪 100% Test Coverage**: 15 comprehensive tests ensuring reliability
- **📚 Educational Output**: Detailed strategy explanations and market insights

## 📋 Trading Strategies Explained

### 1. Buy & Hold Strategy
- **Description**: The simplest baseline strategy
- **Buying Strategy**: Invests ALL available cash ($100,000) into the stock on the very first trading day
- **Selling Strategy**: NEVER sells - holds the position until the end of the period
- **Key Features**:
  - Single purchase transaction on day 1
  - No stop-losses or exit rules
  - Captures full market appreciation
  - Minimal transaction costs
  - Pure market exposure
- **Best For**: Strong bull markets and long-term growth assets

### 2. Fixed Stop-Loss Strategy
- **Description**: Risk management through fixed percentage stop-losses
- **Buying Strategy**: Invests ALL available cash whenever not in a position
- **Selling Strategy**: Sells entire position if price drops 10% below entry price
- **Key Features**:
  - 10% stop-loss threshold (configurable)
  - Immediate re-entry after stop-out
  - Protects against large losses
  - Can miss recoveries after stops
  - Multiple buy/sell cycles
- **Best For**: Volatile markets where limiting downside is crucial

### 3. Trailing Stop Strategy
- **Description**: Dynamic stop-loss that follows price upward
- **Buying Strategy**: Invests ALL available cash when entering positions
- **Selling Strategy**: Stop-loss trails 10% below the highest price achieved since entry
- **Key Features**:
  - Stop-loss moves UP with price, never down
  - Locks in profits as price rises
  - Initial 10% stop, then trailing 10% stop
  - Protects gains in trending markets
  - Can exit early in volatile conditions
- **Best For**: Trending markets with sustained upward momentum

### 4. ATR-Based Stop Strategy
- **Description**: Volatility-adjusted stop-losses using Average True Range
- **Buying Strategy**: Invests ALL available cash after 14-day ATR calculation period
- **Selling Strategy**: Stop-loss distance = 2x ATR (adapts to market volatility)
- **Key Features**:
  - 14-period ATR calculation
  - Stop distance = 2x current ATR
  - Min 5% / Max 20% stop constraints
  - Wider stops in volatile periods
  - Tighter stops in calm periods
- **Best For**: Markets with changing volatility regimes

### 5. Re-entry Logic Strategy
- **Description**: Sophisticated re-entry rules with multiple filters
- **Buying Strategy**: Invests ALL available cash when ALL re-entry conditions are met
- **Selling Strategy**: 10% fixed stop-loss with complex re-entry logic
- **Key Features**:
  - 5-bar cooling-off period after exits
  - Requires 2% price recovery for re-entry
  - Max 3 trades per day limit
  - Positive momentum confirmation required
  - Tracks individual trade performance

## 🛠️ Installation

### Method 1: Using requirements.txt (Recommended)
```bash
# Clone the repository
git clone https://github.com/avishekanand/trading-strategy-analyzer.git
cd trading-strategy-analyzer

# Install all dependencies
pip install -r requirements.txt
```
### Method 2: Manual Installation
```bash
# Install core dependencies
pip install yfinance backtrader matplotlib seaborn pandas numpy

# Install additional dependencies
pip install requests beautifulsoup4 lxml
```

### Method 3: Using Virtual Environment (Best Practice)
```bash
# Create virtual environment
python -m venv backtest_env

# Activate virtual environment
# On Windows:
backtest_env\Scripts\activate
# On macOS/Linux:
source backtest_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Verify Installation
```bash
# Run the setup verification script
python verify_setup.py

# Test the main tool
python backtest_main.py --help

# Run the comprehensive test suite
cd tests && python test_backtest.py
```

## 📖 Usage

### Basic Usage
```bash
# Run with default stocks (BTC-USD, AAPL, NVDA, AMZN, GOOG)
python backtest_main.py

# Custom stocks
python backtest_main.py --stocks AAPL MSFT TSLA

# Custom analysis period
python backtest_main.py --start-date 2021-01-01 --end-date 2023-12-31

# Strategy explanations
python backtest_main.py --explain
```

### 📈 **NEW: Price Chart Comparison**
The tool now automatically generates **normalized price comparison charts**:

- **Normalized to 100**: All stocks start at 100 for easy comparison
- **Percentage returns**: Shows relative performance clearly
- **Automatic annotations**: Final return percentages displayed
- **Professional styling**: Clean, publication-ready charts

**Example: Normalized Price Comparison**
![Normalized Price Comparison](normalized_price_comparison.png)
*All stocks normalized to start at 100, showing relative performance over time with final return percentages*

**Generated Files**:
- `normalized_price_comparison.png` - Stock price comparison chart
- `trading_strategy_comparison.png` - Strategy performance analysis

### Help
```bash
# Show all available options
python backtest_main.py --help
```

## 📊 Output Features

### Performance Metrics
- **Total Returns**: Percentage gains/losses for each strategy
- **Sharpe Ratio**: Risk-adjusted return measurement
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Success Rate**: Percentage of profitable strategies

### Visual Reports
The tool automatically generates comprehensive charts showing:
- **Strategy Performance Comparison**: Side-by-side returns analysis
- **Risk vs Return Scatter Plot**: Visualizing the risk-return tradeoff
- **Sharpe Ratio Rankings**: Risk-adjusted performance comparison
- **Stock Performance Analysis**: Individual asset performance breakdown

**Example: Strategy Performance Analysis**
![Strategy Performance Analysis](trading_strategy_comparison.png)
*4-panel analysis showing strategy returns, risk-return relationships, Sharpe ratios, and stock performance*


### Strategy Insights
- Detailed buying/selling explanations for each strategy
- Best performing stock for each strategy
- Performance ranking across all assets
- Key insights and recommendations

## 📈 Sample Output

### Console Output Example
```
======================================================================
TRADING STRATEGY ANALYZER
======================================================================
Analyzing 3 stocks with 5 strategies
Period: 2023-01-01 to 2024-01-01
Initial Capital: $100,000 per backtest
Stocks: AAPL, MSFT, TSLA

📈 Testing AAPL:
  - Buy & Hold... ✅ +51.1%
  - Fixed Stop-Loss... ✅ +51.1%
  - Trailing Stop... ✅ +50.5%
  - ATR-Based Stop... ✅ +35.7%
  - Re-entry Logic... ✅ +42.7%

📊 CREATING VISUALIZATIONS
📈 Creating normalized price comparison chart...
✅ Price comparison chart saved to: normalized_price_comparison.png
📊 Creating strategy performance analysis...
✅ Performance plots saved to: trading_strategy_comparison.png

🏆 OVERALL STRATEGY RANKING (ACROSS ALL STOCKS)
Rank Strategy           Avg Return Std Dev  Min      Max      Success Rate
--------------------------------------------------------------------------------
1    Buy & Hold            +79.3%    34.2%   +51.1%  +127.4%      100%
2    Fixed Stop-Loss       +79.3%    34.2%   +51.1%  +127.4%      100%
3    Trailing Stop         +77.1%    32.5%   +50.5%  +122.8%      100%

✅ BACKTESTING COMPLETED SUCCESSFULLY!
📈 Best Overall Strategy: Buy & Hold (+79.3% avg return)
```

### Generated Visualizations

The tool automatically creates two professional charts:

1. **Normalized Price Comparison** - Shows all stocks on the same scale
2. **Strategy Performance Analysis** - 4-panel comprehensive analysis

Both charts are saved as high-resolution PNG files ready for presentations or reports.

## 📈 Sample Results

### Example Output (AAPL, MSFT, TSLA Analysis)
```
🏆 OVERALL STRATEGY RANKING (ACROSS ALL STOCKS)
--------------------------------------------------
Rank Strategy             Avg Return   Std Dev    Min      Max      Success Rate
--------------------------------------------------------------------------------
1    Buy & Hold             +341.4%    278.0%   +134.0% +734.4%      100%
2    ATR-Based Stop         +281.5%    204.7%   +118.5% +570.2%      100%
3    Re-entry Logic         +256.4%    199.5%   +112.8% +538.6%      100%
4    Fixed Stop-Loss        +218.4%     83.9%   +142.4% +335.4%      100%
5    Trailing Stop          +187.9%     37.1%   +138.4% +227.8%      100%
```

### Key Findings
- **Buy & Hold** dominated during 2020-2024 bull market period
- **TSLA** showed exceptional performance (+734.4% with Buy & Hold)
- **Trailing Stop** worked best for AAPL (+197.6% vs +155.7% Buy & Hold)
- **Stop-loss strategies** can outperform in specific market conditions

## ⚙️ Configuration

### Modifiable Parameters
You can customize the following parameters by editing the strategy classes:

**Fixed Stop-Loss**:
```python
params = dict(stop_loss=0.1)  # 10% stop-loss
```

**Trailing Stop**:
```python
params = dict(
    trail_percent=0.10,  # 10% trailing distance
    initial_stop=0.10    # Initial stop-loss
)
```

**ATR-Based Stop**:
```python
params = dict(
    atr_period=14,      # ATR calculation period
    atr_multiplier=2.0, # Stop distance multiplier
    min_stop=0.05,      # Minimum stop-loss (5%)
    max_stop=0.20       # Maximum stop-loss (20%)
)
```

**Re-entry Logic**:
```python
params = dict(
    stop_loss=0.10,           # Stop-loss threshold
    reentry_threshold=0.02,   # Re-entry price threshold
    cooloff_bars=5,           # Cooling-off period
    max_daily_trades=3,       # Daily trade limit
    momentum_period=10        # Momentum calculation period
)
```

## 🔧 Extensible Strategy Framework

### Overview
The tool now features a **modular, extensible architecture** that makes it easy to add custom trading strategies without modifying the core codebase.

### Key Components

#### 1. **BaseStrategy Class** (`strategies.py`)
- **Foundation**: All strategies inherit from `BaseStrategy`
- **Built-in utilities**: Position sizing, logging, order management
- **Standardized interface**: Consistent parameter handling and execution

#### 2. **StrategyRegistry System**
- **Dynamic discovery**: Automatically finds and registers strategies
- **Easy extension**: Add new strategies with simple registration
- **Metadata support**: Rich strategy descriptions and documentation

#### 3. **Built-in Strategies** (5 included)
- ✅ **Buy & Hold**: Baseline strategy
- ✅ **Fixed Stop-Loss**: Risk management with fixed stops
- ✅ **Trailing Stop**: Dynamic stop-loss following price
- ✅ **ATR-Based Stop**: Volatility-adjusted stops
- ✅ **Re-entry Logic**: Sophisticated re-entry rules

### Creating Custom Strategies

#### Step 1: Create Strategy Class
```python
from strategies import BaseStrategy
import backtrader as bt

class MyCustomStrategy(BaseStrategy):
    params = dict(
        my_parameter=10,  # Custom parameters
    )
    
    def init_strategy(self):
        # Initialize indicators
        self.sma = bt.indicators.SMA(self.data.close, period=self.params.my_parameter)
    
    def next(self):
        # Trading logic
        if not self.position and self.data.close[0] > self.sma[0]:
            self.buy_with_size()  # Built-in position sizing
        elif self.position and self.data.close[0] < self.sma[0]:
            self.sell_position("SMA exit")  # Built-in exit logic
```

#### Step 2: Register Strategy
```python
from strategies import StrategyRegistry

StrategyRegistry.register('My Strategy', MyCustomStrategy, {
    'description': 'Simple moving average strategy',
    'buying_strategy': 'Buys when price crosses above SMA',
    'selling_strategy': 'Sells when price crosses below SMA',
    'best_for': 'Trending markets'
})
```

#### Step 3: Use in Backtesting
```bash
# Your strategy is automatically included!
python backtest_main.py --stocks AAPL MSFT
```

### Example Custom Strategies
See `custom_strategies_example.py` for 5 additional example strategies:
- **MA Crossover**: Golden/death cross signals
- **RSI Strategy**: Overbought/oversold mean reversion
- **Bollinger Bands**: Volatility-based trading
- **Momentum Strategy**: Trend-following approach
- **Volume Strategy**: Volume-weighted decisions

```bash
# Demo custom strategies
python custom_strategies_example.py

# Use custom strategies in backtesting
python backtest_main.py  # Includes all registered strategies
```

### Built-in Utilities (BaseStrategy)

#### Position Management
- `self.buy_with_size()` - Automatic position sizing
- `self.sell_position(reason)` - Complete position exit
- `self.calculate_position_size(price)` - Manual sizing

#### Logging & Debugging
- `self.log(message, level)` - Strategy logging
- `self.debug` - Debug mode flag

#### Performance Tracking
- Automatic trade counting
- Win/loss tracking
- Performance metrics integration

### Project Structure
```
trading-strategy-analyzer/
├── .gitignore                        # Git ignore rules
├── README.md                         # User documentation (this file)
├── PROJECT_DOCUMENTATION.md          # Complete technical documentation
├── backtest_main.py                  # Main backtesting application ✨
├── strategies.py                     # Extensible strategy framework ✨
├── custom_strategies_example.py      # 5 example custom strategies ✨
├── tests/                           # Comprehensive test suite ✨
│   ├── __init__.py                  # Test package initialization
│   ├── test_backtest.py            # 15 tests (100% success rate)
│   └── TEST_SUMMARY.md             # Test documentation
├── requirements.txt                 # Python dependencies
├── verify_setup.py                 # Installation verification
├── normalized_price_comparison.png  # Example price chart
└── trading_strategy_comparison.png  # Example strategy analysis
```

## 🧪 Testing

### Comprehensive Test Suite
The tool includes a comprehensive test suite that validates all critical functionality:

```bash
# Run all tests (from project root)
cd tests && python test_backtest.py
```

### Test Categories

#### 1. **Data Handling Tests**
- Valid/invalid symbol handling
- Data download and preparation
- Data format validation

#### 2. **Stock Purchasing Tests**
- Verifies that strategies actually purchase stocks
- Validates that money is spent and positions are taken
- Tests all 5 strategies for actual trading activity

#### 3. **Strategy Execution Tests**
- Strategy logic validation
- Performance metrics calculation
- Trailing stop behavior verification

#### 4. **Performance Calculation Tests**
- Sharpe ratio calculation accuracy
- Metrics consistency across runs
- Edge case handling

#### 5. **Error Handling Tests**
- Empty/insufficient data handling
- Invalid parameter handling
- Graceful failure scenarios

#### 6. **Integration Tests**
- End-to-end workflow validation
- Multi-strategy testing
- Complete system verification

### Test Results
- **15 comprehensive tests**
- **100% success rate** when properly configured
- **Validates critical functionality**:
  - ✅ Stock purchasing verification
  - ✅ Strategy execution validation
  - ✅ Performance metric accuracy
  - ✅ Error handling robustness
  - ✅ Data processing reliability

### Running Specific Tests
```bash
# Run with verbose output
python test_backtest.py -v

# Run specific test categories (modify the script as needed)
# Example: Comment out unwanted test classes in run_test_suite()
```

## 🎯 Use Cases

### Investment Research
- Compare strategy performance across different asset classes
- Identify optimal strategies for specific stocks
- Analyze risk-adjusted returns

### Educational Purposes
- Learn about different trading strategies
- Understand risk management techniques
- Study market behavior and strategy effectiveness

### Strategy Development
- Backtest custom trading ideas
- Optimize strategy parameters
- Validate strategy performance

## 📝 Technical Details

### Data Source
- **Yahoo Finance**: Historical price data via `yfinance` library
- **Data Quality**: Automatic handling of stock splits and dividends
- **Coverage**: Global stocks, ETFs, cryptocurrencies

### Backtesting Framework
- **Backtrader**: Professional-grade backtesting engine
- **Commission**: 0.1% per trade (configurable)
- **Initial Capital**: $100,000 per backtest
- **Position Sizing**: Uses all available cash for each entry

### Performance Metrics
- **Returns**: Simple percentage returns
- **Sharpe Ratio**: (Return - Risk-free rate) / Standard deviation
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Success Rate**: Percentage of successful backtests

## 🚨 Limitations & Disclaimers

### Important Notes
- **Past performance does not guarantee future results**
- **Backtesting may not reflect real-world trading conditions**
- **Transaction costs and slippage may affect actual performance**
- **Market conditions change over time**

### Technical Limitations
- No consideration for dividends in some calculations
- Assumes perfect execution at closing prices
- Does not account for market gaps or liquidity issues
- Limited to daily data (no intraday analysis)

## 🌐 Repository

**GitHub**: https://github.com/avishekanand/trading-strategy-analyzer

### Quick Start
```bash
# Clone and run
git clone https://github.com/avishekanand/trading-strategy-analyzer.git
cd trading-strategy-analyzer
pip install -r requirements.txt
python backtest_main.py --stocks AAPL MSFT TSLA
```

## 🤝 Contributing

Contributions are welcome! Feel free to:
- **Add new trading strategies** using the extensible framework
- **Enhance visualization features** and chart capabilities
- **Improve performance metrics** and analysis tools
- **Add new asset classes** or data sources
- **Expand test coverage** for edge cases
- **Improve documentation** and examples

### Development Setup
```bash
# Fork the repository on GitHub
git clone https://github.com/yourusername/trading-strategy-analyzer.git
cd trading-strategy-analyzer
pip install -r requirements.txt

# Run tests to ensure everything works
cd tests && python test_backtest.py

# Create your feature branch
git checkout -b feature/your-feature-name
```

## 📄 License

This project is open source. Use at your own risk for educational and research purposes.

## 📞 Support

For questions or issues:
1. Check the `--help` output for usage information
2. Use `--explain` to understand strategy details
3. Verify stock symbols are correct (use Yahoo Finance format)
4. Ensure sufficient historical data is available for the selected period

---

**Happy Backtesting! 📈**
