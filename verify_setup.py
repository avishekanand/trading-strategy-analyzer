#!/usr/bin/env python3
"""
Setup Verification Script for Multi-Stock Backtesting Tool
===========================================================

This script verifies that all required dependencies are installed
and working correctly.
"""

import sys
import importlib

def check_package(package_name, min_version=None):
    """Check if a package is installed and optionally verify version"""
    try:
        module = importlib.import_module(package_name)
        version = getattr(module, '__version__', 'Unknown')
        print(f"✅ {package_name}: {version}")
        return True
    except ImportError:
        print(f"❌ {package_name}: NOT INSTALLED")
        return False

def main():
    """Main verification function"""
    print("🔍 VERIFYING MULTI-STOCK BACKTESTING TOOL SETUP")
    print("=" * 60)
    
    # Required packages
    required_packages = [
        'yfinance',
        'backtrader', 
        'pandas',
        'numpy',
        'matplotlib',
        'seaborn',
        'requests',
        'bs4',  # beautifulsoup4
    ]
    
    print("\n📦 CHECKING REQUIRED PACKAGES:")
    print("-" * 40)
    
    all_installed = True
    for package in required_packages:
        if not check_package(package):
            all_installed = False
    
    print(f"\n🐍 PYTHON VERSION:")
    print("-" * 20)
    print(f"✅ Python: {sys.version}")
    
    # Test basic functionality
    print(f"\n🧪 TESTING BASIC FUNCTIONALITY:")
    print("-" * 35)
    
    try:
        import yfinance as yf
        import backtrader as bt
        import matplotlib.pyplot as plt
        import pandas as pd
        import numpy as np
        
        # Test data download
        print("✅ Testing data download...")
        test_data = yf.download('AAPL', start='2023-01-01', end='2023-01-10', progress=False)
        if not test_data.empty:
            print("✅ Data download working")
        else:
            print("❌ Data download failed")
            all_installed = False
            
        # Test backtrader
        print("✅ Testing backtrader...")
        cerebro = bt.Cerebro()
        print("✅ Backtrader working")
        
        # Test plotting
        print("✅ Testing matplotlib...")
        fig, ax = plt.subplots(figsize=(1, 1))
        plt.close(fig)
        print("✅ Matplotlib working")
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        all_installed = False
    
    # Final result
    print(f"\n{'='*60}")
    if all_installed:
        print("🎉 SETUP VERIFICATION SUCCESSFUL!")
        print("✅ All dependencies are installed and working correctly.")
        print("🚀 You can now run the backtesting tool:")
        print("   python backtest-stock.py --help")
    else:
        print("❌ SETUP VERIFICATION FAILED!")
        print("💡 Please install missing dependencies:")
        print("   pip install -r requirements.txt")
    print("=" * 60)
    
    return all_installed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
