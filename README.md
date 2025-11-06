# AI-Powered Stock Backtesting App

A sophisticated stock backtesting application that uses Claude AI to generate and explain trading strategies, with interactive D3.js visualizations and real-time performance analytics.

![Bloomberg-style Terminal Interface](https://img.shields.io/badge/Style-Terminal-00d4ff?style=flat-square) ![Flask](https://img.shields.io/badge/Flask-2.0+-green?style=flat-square) ![Claude AI](https://img.shields.io/badge/Claude-Haiku%204.5-purple?style=flat-square) ![D3.js](https://img.shields.io/badge/D3.js-v7-orange?style=flat-square)

## 🎯 What Does This Do?

This app lets you create **AI-powered trading strategies** using plain English, then backtests them against historical stock data with beautiful visualizations. Claude AI interprets your strategy ideas and explains WHY it chose specific trading rules.

### Key Features

- **🤖 AI Strategy Generation**: Describe your strategy in natural language (e.g., "do something crazy with NVDA") and Claude converts it to executable trading logic
- **🧠 Strategy Reasoning**: Claude explains WHY it chose specific rules and indicators
- **📊 Interactive Charts**: D3.js-powered visualizations with portfolio performance, yearly/quarterly returns
- **📈 Benchmark Comparisons**: Compare your strategy against VOO, TQQQ, and NVDA
- **🎨 Holdings Overlay**: Toggle individual stock performance overlays
- **💼 Technical Indicators**: Supports RSI, MACD, SuperTrend, Moving Averages
- **🌑 Bloomberg Terminal Theme**: Professional dark mode interface

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Anthropic API key ([get one here](https://console.anthropic.com/))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/vibedatascience/backtesting_app.git
cd backtesting_app
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up your API key**
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

Or add it to your `~/.zshrc` or `~/.bashrc`:
```bash
echo 'export ANTHROPIC_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

4. **Run the app**
```bash
python main.py
```

5. **Open your browser**
```
http://127.0.0.1:5000
```

## 📖 How to Use

### 1. Describe Your Strategy

Use natural language to describe your trading strategy:

**Examples:**
- `"Buy TQQQ when SPY crosses above 200-day MA"`
- `"Aggressive momentum strategy with NVDA"`
- `"Rotate between QQQ, TLT, and CASH based on RSI"`
- `"Do something crazy with tech stocks"`

### 2. Set Parameters

- **Date Range**: Choose start and end dates for backtesting
- **Technical Indicators**:
  - Long MA (default: 225 days)
  - Short MA (default: 20 days)
  - RSI period (default: 10 days)

### 3. View Results

The app displays:
- **Strategy Reasoning**: Claude's explanation of WHY it chose specific rules
- **Portfolio Performance**: Interactive chart with holding periods
- **Yearly/Quarterly Returns**: Bar charts showing performance over time
- **Benchmark Comparison**: How your strategy performed vs buy-and-hold
- **Performance Summary**: Detailed metrics per asset

## 🎨 Features in Detail

### AI-Powered Strategy Generation

Claude Haiku 4.5 interprets your natural language input and generates valid trading logic using:
- **Conditions**: RSI, MACD, Moving Averages, SuperTrend
- **Operators**: `&` (AND), `|` (OR), comparison operators
- **Assets**: Any stock ticker (NVDA, SPY, QQQ, TQQQ, SQQQ, TLT, etc.)

### Strategy Reasoning

New feature! Claude now explains:
- Why it chose specific indicators
- What each condition does
- The strategic thinking behind the rules

### Interactive Visualizations

**Portfolio Chart:**
- White line shows your portfolio value over time
- Colored shading shows which asset was held when
- Toggle benchmark overlays (VOO, TQQQ, NVDA)
- Toggle individual holding overlays

**Performance Charts:**
- Yearly returns bar chart
- Quarterly returns with QTD indicators
- Color-coded: Green (gains), Red (losses)

### Color System

- **Portfolio Line**: Pure white (#ffffff) for maximum visibility
- **Benchmarks**: Gold (VOO), Red (TQQQ), Green (NVDA)
- **Holdings**: Violet, Orange, Teal, Pink (dynamically assigned)
- **Shading**: Semi-transparent colors showing hold periods

## 🛠️ Technical Stack

- **Backend**: Flask, Python 3.9+
- **AI**: Anthropic Claude Haiku 4.5
- **Data**: Yahoo Finance (yfinance)
- **Charts**: D3.js v7
- **Styling**: Bootstrap 5, Bloomberg terminal theme
- **Technical Analysis**: pandas, numpy

## 📊 Available Technical Indicators

- **RSI** (Relative Strength Index): Momentum oscillator
- **MACD** (Moving Average Convergence Divergence): Trend-following momentum
- **SuperTrend**: Trend direction indicator
- **Moving Averages**: Long-term (225d) and short-term (20d)
- **Bollinger Bands**: Volatility indicator

## 🔍 Example Strategy Output

**Input**: `"Aggressive momentum strategy with NVDA"`

**Claude's Logic**:
```
NVDA_RSI > 70 & NVDA_Close > NVDA_Long_MA ` SQQQ
NVDA_RSI < 30 & NVDA_Close < NVDA_Long_MA ` TQQQ
NVDA_SuperTrend == 1 & NVDA_MACD > 0 ` NVDA
default ` CASH
```

**Claude's Reasoning**:
> "This momentum-based strategy uses NVDA as the primary indicator. When NVDA is overbought and above its trend, we go short with SQQQ. When oversold and below trend, we leverage up with TQQQ. When NVDA shows strong momentum with SuperTrend confirmation, we hold the stock directly. Otherwise, we stay in cash to preserve capital."

## 🎯 Performance Metrics

The app calculates:
- **Total ROI**: Overall return on investment
- **Average ROI**: Mean daily return per asset
- **Maximum/Minimum ROI**: Best and worst single-day returns
- **Trade Count**: Number of days each asset was held
- **Median Holding Period**: Typical hold duration

## 🔐 Security

- API keys are stored as environment variables
- No secrets committed to git
- GitHub push protection enabled

## 📝 Requirements

```
pandas
yfinance
numpy
flask
anthropic
plotly
bokeh
tabulate
```

## 🤝 Contributing

Contributions welcome! This is a solo project but open to improvements.

## 📄 License

MIT License - feel free to use this for your own trading experiments!

## ⚠️ Disclaimer

**This app is for educational and research purposes only.**

- Past performance does not guarantee future results
- Trading stocks involves risk of loss
- This is NOT financial advice
- Always do your own research before trading
- The AI-generated strategies are experimental

## 🙏 Acknowledgments

- Built with Claude AI assistance
- Data provided by Yahoo Finance
- Inspired by Bloomberg Terminal aesthetics
- Uses D3.js for beautiful visualizations

## 📧 Contact

Built by [@vibedatascience](https://github.com/vibedatascience)

---

**Made with 🤖 by Claude Code**
