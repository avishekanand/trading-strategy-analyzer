#!/usr/bin/env python3
"""
Comprehensive Test Suite for Multi-Stock Backtesting Tool
=========================================================

This test suite validates all critical aspects of the backtesting system:
- Stock purchasing functionality
- Strategy execution
- Data handling and preparation
- Performance metric calculations
- Error handling and edge cases
"""

import unittest
import sys
import os
import tempfile
import pandas as pd
import numpy as np
import backtrader as bt
from unittest.mock import patch, MagicMock
import warnings

# Add the parent directory to path to import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our backtesting modules
import importlib.util

# Load the module from the new main file
spec = importlib.util.spec_from_file_location("backtest_main", "../backtest_main.py")
backtest_stock = importlib.util.module_from_spec(spec)
sys.modules["backtest_stock"] = backtest_stock  # Add to sys.modules to fix backtrader issue
spec.loader.exec_module(backtest_stock)

# Import the functions and get strategies from registry
run_strategy = backtest_stock.run_strategy
download_and_prepare_data = backtest_stock.download_and_prepare_data
calculate_manual_sharpe = backtest_stock.calculate_manual_sharpe
explain_strategies = backtest_stock.explain_strategies
create_performance_plots = backtest_stock.create_performance_plots

# Import strategies from the registry
from strategies import StrategyRegistry
BuyHold = StrategyRegistry.get_strategy('Buy & Hold')
FixedStopLoss = StrategyRegistry.get_strategy('Fixed Stop-Loss')
TrailingStop = StrategyRegistry.get_strategy('Trailing Stop')
ATRStop = StrategyRegistry.get_strategy('ATR-Based Stop')
ReentryLogic = StrategyRegistry.get_strategy('Re-entry Logic')

class TestDataHandling(unittest.TestCase):
    """Test data download and preparation functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_symbols = ['AAPL', 'MSFT', 'BTC-USD']
        self.start_date = '2023-01-01'
        self.end_date = '2023-12-31'
    
    def test_data_download_valid_symbol(self):
        """Test that valid symbols can be downloaded"""
        with patch('yfinance.download') as mock_download:
            # Mock successful data download
            mock_data = pd.DataFrame({
                'Open': [100, 101, 102],
                'High': [105, 106, 107],
                'Low': [99, 100, 101],
                'Close': [104, 105, 106],
                'Volume': [1000, 1100, 1200],
                'Adj Close': [104, 105, 106]
            }, index=pd.date_range('2023-01-01', periods=3))
            mock_download.return_value = mock_data
            
            feed = download_and_prepare_data('AAPL', self.start_date, self.end_date)
            
            self.assertIsNotNone(feed, "Data feed should not be None for valid symbol")
            mock_download.assert_called_once()
    
    def test_data_download_invalid_symbol(self):
        """Test handling of invalid symbols"""
        with patch('yfinance.download') as mock_download:
            # Mock empty data for invalid symbol
            mock_download.return_value = pd.DataFrame()
            
            feed = download_and_prepare_data('INVALID', self.start_date, self.end_date)
            
            self.assertIsNone(feed, "Data feed should be None for invalid symbol")
    
    def test_data_preparation(self):
        """Test that data is properly prepared for backtrader"""
        with patch('yfinance.download') as mock_download:
            # Mock data with multi-level columns (as yfinance sometimes returns)
            mock_data = pd.DataFrame({
                ('Open', 'AAPL'): [100, 101, 102],
                ('High', 'AAPL'): [105, 106, 107],
                ('Low', 'AAPL'): [99, 100, 101],
                ('Close', 'AAPL'): [104, 105, 106],
                ('Volume', 'AAPL'): [1000, 1100, 1200],
                ('Adj Close', 'AAPL'): [104, 105, 106]
            }, index=pd.date_range('2023-01-01', periods=3))
            mock_download.return_value = mock_data
            
            feed = download_and_prepare_data('AAPL', self.start_date, self.end_date)
            
            self.assertIsNotNone(feed, "Data feed should be created successfully")
            # Verify that feed is created successfully (backtrader feeds don't have dataname attribute directly)
            self.assertIsInstance(feed, bt.feeds.PandasData, "Feed should be a PandasData instance")


class TestStockPurchasing(unittest.TestCase):
    """Test that stocks are actually being purchased by strategies"""
    
    def setUp(self):
        """Set up test data for purchasing tests"""
        # Create realistic test data
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        self.test_data = pd.DataFrame({
            'open': np.random.uniform(95, 105, 50),
            'high': np.random.uniform(100, 110, 50),
            'low': np.random.uniform(90, 100, 50),
            'close': np.random.uniform(95, 105, 50),
            'volume': np.random.randint(1000, 10000, 50),
            'openinterest': [0] * 50
        }, index=dates)
        
        # Ensure high >= close >= low and high >= open >= low
        for i in range(len(self.test_data)):
            low = self.test_data.iloc[i]['low']
            high = self.test_data.iloc[i]['high']
            self.test_data.iloc[i, self.test_data.columns.get_loc('open')] = np.random.uniform(low, high)
            self.test_data.iloc[i, self.test_data.columns.get_loc('close')] = np.random.uniform(low, high)
    
    def create_test_feed(self):
        """Create a backtrader data feed from test data"""
        return bt.feeds.PandasData(dataname=self.test_data)
    
    def test_buy_hold_purchases_stock(self):
        """Test that Buy & Hold strategy actually purchases stock"""
        feed = self.create_test_feed()
        
        # Track purchases
        class TrackingBuyHold(BuyHold):
            def __init__(self):
                super().__init__()
                self.purchase_made = False
                self.purchase_size = 0
            
            def buy(self, size=None):
                self.purchase_made = True
                self.purchase_size = size
                return super().buy(size=size)
        
        # Run strategy
        cerebro = bt.Cerebro()
        cerebro.addstrategy(TrackingBuyHold)
        cerebro.adddata(feed)
        cerebro.broker.setcash(100000)
        
        results = cerebro.run()
        strategy = results[0]
        
        # Verify purchase was made
        self.assertTrue(strategy.purchase_made, "Buy & Hold strategy should make a purchase")
        self.assertGreater(strategy.purchase_size, 0, "Purchase size should be greater than 0")
        
        # Verify money was actually spent
        final_cash = cerebro.broker.getcash()
        self.assertLess(final_cash, 100000, "Cash should be reduced after purchase")
        
        # Verify portfolio value changed
        portfolio_value = cerebro.broker.getvalue()
        self.assertNotEqual(portfolio_value, 100000, "Portfolio value should change from initial cash")
    
    def test_fixed_stop_loss_purchases_stock(self):
        """Test that Fixed Stop-Loss strategy purchases stock"""
        feed = self.create_test_feed()
        
        class TrackingFixedStopLoss(FixedStopLoss):
            def __init__(self):
                super().__init__()
                self.purchases_made = 0
                self.total_purchase_size = 0
            
            def buy(self, size=None):
                self.purchases_made += 1
                self.total_purchase_size += size if size else 0
                return super().buy(size=size)
        
        cerebro = bt.Cerebro()
        cerebro.addstrategy(TrackingFixedStopLoss)
        cerebro.adddata(feed)
        cerebro.broker.setcash(100000)
        
        results = cerebro.run()
        strategy = results[0]
        
        self.assertGreaterEqual(strategy.purchases_made, 1, "Fixed Stop-Loss should make at least one purchase")
        self.assertGreater(strategy.total_purchase_size, 0, "Total purchase size should be positive")
    
    def test_all_strategies_purchase_stock(self):
        """Test that all strategies actually purchase stock"""
        strategies_to_test = [
            ('Buy & Hold', BuyHold),
            ('Fixed Stop-Loss', FixedStopLoss),
            ('Trailing Stop', TrailingStop),
            ('ATR-Based Stop', ATRStop),
            ('Re-entry Logic', ReentryLogic)
        ]
        
        for strategy_name, strategy_class in strategies_to_test:
            with self.subTest(strategy=strategy_name):
                feed = self.create_test_feed()
                
                cerebro = bt.Cerebro()
                cerebro.addstrategy(strategy_class)
                cerebro.adddata(feed)
                cerebro.broker.setcash(100000)
                cerebro.broker.setcommission(commission=0.001)
                
                initial_cash = cerebro.broker.getcash()
                results = cerebro.run()
                final_cash = cerebro.broker.getcash()
                final_value = cerebro.broker.getvalue()
                
                # At minimum, cash should be different from initial (indicating activity)
                # or portfolio value should be different from cash (indicating positions)
                activity_occurred = (final_cash != initial_cash) or (final_value != final_cash)
                
                self.assertTrue(
                    activity_occurred, 
                    f"{strategy_name} strategy should show trading activity"
                )


class TestStrategyExecution(unittest.TestCase):
    """Test strategy execution logic and behavior"""
    
    def setUp(self):
        """Set up test environment"""
        # Create test data with known patterns
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        
        # Create trending upward data for testing
        base_prices = np.linspace(100, 150, 100)
        noise = np.random.normal(0, 2, 100)
        
        self.test_data = pd.DataFrame({
            'open': base_prices + noise,
            'high': base_prices + noise + np.abs(np.random.normal(0, 1, 100)),
            'low': base_prices + noise - np.abs(np.random.normal(0, 1, 100)),
            'close': base_prices + noise,
            'volume': np.random.randint(1000, 10000, 100),
            'openinterest': [0] * 100
        }, index=dates)
        
        # Ensure price relationships are valid
        for i in range(len(self.test_data)):
            low = self.test_data.iloc[i]['low']
            high = self.test_data.iloc[i]['high']
            if self.test_data.iloc[i]['open'] < low:
                self.test_data.iloc[i, self.test_data.columns.get_loc('open')] = low
            if self.test_data.iloc[i]['open'] > high:
                self.test_data.iloc[i, self.test_data.columns.get_loc('open')] = high
            if self.test_data.iloc[i]['close'] < low:
                self.test_data.iloc[i, self.test_data.columns.get_loc('close')] = low
            if self.test_data.iloc[i]['close'] > high:
                self.test_data.iloc[i, self.test_data.columns.get_loc('close')] = high
    
    def test_run_strategy_returns_metrics(self):
        """Test that run_strategy returns proper performance metrics"""
        feed = bt.feeds.PandasData(dataname=self.test_data)
        
        result = run_strategy(BuyHold, feed)
        
        self.assertIsInstance(result, dict, "run_strategy should return a dictionary")
        self.assertIn('Final Value', result, "Result should contain Final Value")
        self.assertIn('Sharpe', result, "Result should contain Sharpe ratio")
        self.assertIn('Max Drawdown', result, "Result should contain Max Drawdown")
        
        # Verify values are reasonable
        self.assertIsInstance(result['Final Value'], (int, float), "Final Value should be numeric")
        self.assertGreater(result['Final Value'], 0, "Final Value should be positive")
        
        if result['Sharpe'] is not None:
            self.assertIsInstance(result['Sharpe'], (int, float), "Sharpe should be numeric")
        
        if result['Max Drawdown'] is not None:
            self.assertIsInstance(result['Max Drawdown'], (int, float), "Max Drawdown should be numeric")
            self.assertGreaterEqual(result['Max Drawdown'], 0, "Max Drawdown should be non-negative")
    
    def test_trailing_stop_logic(self):
        """Test that trailing stop actually trails the price"""
        feed = bt.feeds.PandasData(dataname=self.test_data)
        
        class InspectableTrailingStop(TrailingStop):
            def __init__(self):
                super().__init__()
                self.stop_updates = []
            
            def next(self):
                old_stop = getattr(self, 'trailing_stop_price', None)
                super().next()
                new_stop = getattr(self, 'trailing_stop_price', None)
                
                if old_stop != new_stop:
                    self.stop_updates.append({
                        'day': len(self.data),
                        'price': self.data.close[0],
                        'old_stop': old_stop,
                        'new_stop': new_stop
                    })
        
        cerebro = bt.Cerebro()
        cerebro.addstrategy(InspectableTrailingStop)
        cerebro.adddata(feed)
        cerebro.broker.setcash(100000)
        
        results = cerebro.run()
        strategy = results[0]
        
        # In an uptrending market, trailing stop should update multiple times
        self.assertGreater(len(strategy.stop_updates), 0, "Trailing stop should update in trending market")


class TestPerformanceCalculations(unittest.TestCase):
    """Test performance metric calculations"""
    
    def test_manual_sharpe_calculation(self):
        """Test manual Sharpe ratio calculation"""
        # Test case 1: Positive return
        sharpe1 = calculate_manual_sharpe(150000, 100000, 252)  # 50% return over 1 year
        self.assertIsInstance(sharpe1, (int, float), "Sharpe should be numeric")
        self.assertGreater(sharpe1, 0, "Positive return should give positive Sharpe")
        
        # Test case 2: Negative return
        sharpe2 = calculate_manual_sharpe(80000, 100000, 252)  # -20% return over 1 year
        self.assertIsInstance(sharpe2, (int, float), "Sharpe should be numeric")
        self.assertLess(sharpe2, 0, "Negative return should give negative Sharpe")
        
        # Test case 3: Edge case - no time periods
        sharpe3 = calculate_manual_sharpe(150000, 100000, 0)
        self.assertEqual(sharpe3, 0.0, "Zero periods should return 0 Sharpe")
        
        # Test case 4: Edge case - same values
        sharpe4 = calculate_manual_sharpe(100000, 100000, 252)
        self.assertLessEqual(abs(sharpe4), 0.2, "No return should give near-zero Sharpe (allowing for risk-free rate)")
    
    def test_performance_metrics_consistency(self):
        """Test that performance metrics are consistent across runs"""
        # Create deterministic test data
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        test_data = pd.DataFrame({
            'open': [100] * 50,
            'high': [105] * 50,
            'low': [95] * 50,
            'close': list(range(100, 150)),  # Linear increase
            'volume': [1000] * 50,
            'openinterest': [0] * 50
        }, index=dates)
        
        feed = bt.feeds.PandasData(dataname=test_data)
        
        # Run same strategy multiple times
        results = []
        for _ in range(3):
            result = run_strategy(BuyHold, feed)
            results.append(result)
        
        # Results should be identical for deterministic data
        for i in range(1, len(results)):
            self.assertEqual(
                results[0]['Final Value'], 
                results[i]['Final Value'],
                "Final values should be consistent across runs"
            )


class TestErrorHandling(unittest.TestCase):
    """Test error handling and edge cases"""
    
    def test_empty_data_handling(self):
        """Test handling of empty or insufficient data"""
        # Test with minimal data
        minimal_data = pd.DataFrame({
            'open': [100],
            'high': [105],
            'low': [95],
            'close': [102],
            'volume': [1000],
            'openinterest': [0]
        }, index=[pd.Timestamp('2023-01-01')])
        
        feed = bt.feeds.PandasData(dataname=minimal_data)
        
        # Should not crash with minimal data
        try:
            result = run_strategy(BuyHold, feed)
            self.assertIsInstance(result, dict, "Should return result dict even with minimal data")
        except Exception as e:
            self.fail(f"Should handle minimal data gracefully, but got: {e}")
    
    def test_invalid_strategy_parameters(self):
        """Test handling of invalid strategy parameters"""
        dates = pd.date_range('2023-01-01', periods=20, freq='D')
        test_data = pd.DataFrame({
            'open': [100] * 20,
            'high': [105] * 20,
            'low': [95] * 20,
            'close': [100] * 20,
            'volume': [1000] * 20,
            'openinterest': [0] * 20
        }, index=dates)
        
        feed = bt.feeds.PandasData(dataname=test_data)
        
        # Test with strategies that might have parameter issues
        strategies_to_test = [FixedStopLoss, TrailingStop, ATRStop, ReentryLogic]
        
        for strategy_class in strategies_to_test:
            with self.subTest(strategy=strategy_class.__name__):
                try:
                    result = run_strategy(strategy_class, feed)
                    self.assertIsInstance(result, dict, f"{strategy_class.__name__} should return valid result")
                except Exception as e:
                    self.fail(f"{strategy_class.__name__} should handle edge cases gracefully: {e}")


class TestUtilityFunctions(unittest.TestCase):
    """Test utility and helper functions"""
    
    def test_explain_strategies_function(self):
        """Test that explain_strategies returns proper information"""
        strategies_info = explain_strategies()
        
        self.assertIsInstance(strategies_info, dict, "explain_strategies should return a dictionary")
        
        expected_strategies = ['Buy & Hold', 'Fixed Stop-Loss', 'Trailing Stop', 'ATR-Based Stop', 'Re-entry Logic']
        
        for strategy in expected_strategies:
            self.assertIn(strategy, strategies_info, f"Should contain info for {strategy}")
            
            strategy_info = strategies_info[strategy]
            self.assertIn('description', strategy_info, f"{strategy} should have description")
            self.assertIn('buying_strategy', strategy_info, f"{strategy} should have buying_strategy")
            self.assertIn('selling_strategy', strategy_info, f"{strategy} should have selling_strategy")
            self.assertIn('key_features', strategy_info, f"{strategy} should have key_features")
            self.assertIn('best_for', strategy_info, f"{strategy} should have best_for")
    
    def test_create_performance_plots_function(self):
        """Test that create_performance_plots handles data correctly"""
        # Create mock results data
        mock_results = {
            'AAPL': {
                'Buy & Hold': {'Final Value': 150000, 'Sharpe': 1.5, 'Max Drawdown': 10.0},
                'Fixed Stop-Loss': {'Final Value': 145000, 'Sharpe': 1.4, 'Max Drawdown': 8.0}
            },
            'MSFT': {
                'Buy & Hold': {'Final Value': 160000, 'Sharpe': 1.6, 'Max Drawdown': 12.0},
                'Fixed Stop-Loss': {'Final Value': 155000, 'Sharpe': 1.5, 'Max Drawdown': 9.0}
            }
        }
        
        # Test that function doesn't crash with valid data
        try:
            with patch('matplotlib.pyplot.show'):  # Prevent actual plot display
                fig = create_performance_plots(mock_results)
                self.assertIsNotNone(fig, "create_performance_plots should return a figure")
        except Exception as e:
            self.fail(f"create_performance_plots should handle valid data: {e}")


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def test_end_to_end_single_stock(self):
        """Test complete workflow with a single stock"""
        # Mock data download
        with patch('yfinance.download') as mock_download:
            # Create realistic mock data
            dates = pd.date_range('2023-01-01', periods=100, freq='D')
            mock_data = pd.DataFrame({
                'Open': np.random.uniform(95, 105, 100),
                'High': np.random.uniform(100, 110, 100),
                'Low': np.random.uniform(90, 100, 100),
                'Close': np.random.uniform(95, 105, 100),
                'Volume': np.random.randint(1000, 10000, 100),
                'Adj Close': np.random.uniform(95, 105, 100)
            }, index=dates)
            mock_download.return_value = mock_data
            
            # Test data download and preparation
            feed = download_and_prepare_data('AAPL', '2023-01-01', '2023-12-31')
            self.assertIsNotNone(feed, "Should successfully create data feed")
            
            # Test all strategies
            strategies = [BuyHold, FixedStopLoss, TrailingStop, ATRStop, ReentryLogic]
            results = {}
            
            for strategy_class in strategies:
                result = run_strategy(strategy_class, feed)
                results[strategy_class.__name__] = result
                
                # Verify each strategy returns valid results
                self.assertIsInstance(result, dict, f"{strategy_class.__name__} should return dict")
                self.assertIn('Final Value', result, f"{strategy_class.__name__} should have Final Value")
                self.assertGreater(result['Final Value'], 0, f"{strategy_class.__name__} Final Value should be positive")
            
            # Verify all strategies completed
            self.assertEqual(len(results), len(strategies), "All strategies should complete successfully")


def run_test_suite():
    """Run the complete test suite with detailed reporting"""
    print("🧪 RUNNING COMPREHENSIVE BACKTESTING TEST SUITE")
    print("=" * 60)
    
    # Suppress warnings during testing
    warnings.filterwarnings('ignore')
    
    # Create test suite
    test_classes = [
        TestDataHandling,
        TestStockPurchasing,
        TestStrategyExecution,
        TestPerformanceCalculations,
        TestErrorHandling,
        TestUtilityFunctions,
        TestIntegration
    ]
    
    suite = unittest.TestSuite()
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("🏁 TEST SUITE SUMMARY")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print(f"\n❌ FAILURES ({len(result.failures)}):")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print(f"\n🚨 ERRORS ({len(result.errors)}):")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback.split('Exception:')[-1].strip()}")
    
    if result.wasSuccessful():
        print("\n✅ ALL TESTS PASSED! The backtesting tool is working correctly.")
    else:
        print("\n❌ SOME TESTS FAILED! Please review the issues above.")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_test_suite()
    sys.exit(0 if success else 1)
