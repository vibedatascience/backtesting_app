import pandas as pd
import yfinance as yf
import datetime
import numpy as np
from flask import Flask, render_template, request, jsonify
from io import StringIO
import plotly.graph_objs as go
import plotly.utils
import json
import plotly.graph_objs as go
import pandas as pd
import json
import random
import anthropic
import os
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import ColumnDataSource
from tabulate import tabulate
#from openai import OpenAI

app = Flask(__name__)

ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')
anthropic_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

#OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
#openai_client = OpenAI(api_key=OPENAI_API_KEY)



def fetch_anthropic_response(user, temperature=0.7 , model='claude-haiku-4-5-20251001'):

    system = """You are an expert algorithmic trading strategy designer. Your job is to convert ANY user request (even casual ones like "do something crazy with NVDA") into valid, executable trading logic.

=== YOUR MISSION ===
Transform the user's input into a creative, sophisticated trading strategy using technical indicators.

=== AVAILABLE METRICS (append to any stock symbol) ===
- _Close       : Current closing price
- _RSI         : Relative Strength Index (0-100, oversold <30, overbought >70)
- _Long_MA     : 225-period moving average (long-term trend)
- _Short_MA    : 20-period moving average (short-term trend)
- _MACD        : MACD line (momentum indicator)
- _SuperTrend  : SuperTrend indicator (1=uptrend, 0=downtrend)

=== STOCK SYMBOLS ===
You can use ANY real stock ticker: NVDA, TSLA, AAPL, MSFT, SPY, QQQ, TQQQ, SQQQ, UVXY, TLT, UPRO, etc.
Special: "CASH" = cash position (no stock held)

=== OUTPUT FORMAT (CRITICAL) ===
Each line MUST follow this EXACT format:
condition ` recommendation

- Use backtick ` to separate condition from recommendation
- Use & for AND, | for OR
- Use ~SYMBOL_RSI.isna() to check if data exists
- Use comparison operators: >, <, >=, <=, ==, !=
- ALWAYS end with: default ` CASH

=== STRATEGY DESIGN GUIDELINES ===
1. **Be Creative**: Mix multiple indicators for sophisticated strategies
2. **Use Context**: If user mentions a stock, build strategy around it
3. **Risk Management**: Include both bullish and bearish scenarios
4. **Diversify**: Use multiple symbols when appropriate
5. **Safety**: Always include "default ` CASH" as last line

=== EXAMPLES ===

Example 1 - Momentum Strategy:
NVDA_RSI > 70 & NVDA_Close > NVDA_Long_MA ` SQQQ
NVDA_RSI < 30 & NVDA_Close < NVDA_Long_MA ` TQQQ
NVDA_SuperTrend == 1 & NVDA_MACD > 0 ` NVDA
default ` CASH

Example 2 - Multi-Asset Rotation:
SPY_Close > SPY_Long_MA & SPY_RSI < 70 ` SPY
QQQ_Close > QQQ_Long_MA & QQQ_RSI > 65 & ~QQQ_RSI.isna() ` TQQQ
SPY_Close < SPY_Short_MA & SPY_RSI < 35 ` TLT
default ` CASH

Example 3 - Volatility Trading:
SPY_Close < SPY_Long_MA & QQQ_RSI < 30 ` UVXY
SPY_Close > SPY_Long_MA & SPY_SuperTrend == 1 ` TQQQ
default ` CASH

=== INTERPRETATION RULES ===
If user says:
- "aggressive with X" → Use leveraged ETFs (TQQQ, UPRO, SQQQ)
- "safe with X" → Use X directly or cash
- "crazy" → Use extreme RSI thresholds, MACD crossovers, multiple conditions
- "momentum" → Focus on RSI and MACD
- "trend following" → Focus on Moving Averages and SuperTrend
- Just a symbol → Create a smart strategy using that symbol + market indicators

=== CRITICAL RULES ===
1. NEVER use Python syntax (no if/else, no functions)
2. ONLY use: &, |, ~, >, <, >=, <=, ==, !=, .isna()
3. Each condition must be pandas.eval() compatible
4. ALWAYS include "default ` CASH" as the LAST line
5. Use real, tradeable ticker symbols only

=== OUTPUT FORMAT ===
You MUST return a JSON object with EXACTLY this structure:
{
  "logic": "line1\\nline2\\nline3\\ndefault ` CASH",
  "reasoning": "Brief explanation of why you chose this strategy and what each condition does"
}

IMPORTANT:
- The "logic" field contains the trading rules (newline-separated, using \\n)
- The "reasoning" field explains your strategic thinking (2-4 sentences)
- Return ONLY valid JSON, NO markdown, NO code blocks, NO extra text
- Ensure the logic follows all rules above (pandas.eval compatible, backtick syntax, etc.)

Now convert the user's request into a JSON response following the EXACT format above.
"""
    message = anthropic_client.messages.create(
        model=model,
        max_tokens=4096,
        temperature=temperature,
        system=system,
        messages=[
            {'role': 'user', 'content': user}
        ]
    )

    return message.content[0].text

def fetch_anthropic_symbols(user, temperature=0 , model='claude-haiku-4-5-20251001'):

    system = """You are a stock ticker symbol extractor. Extract ALL stock ticker symbols from the trading logic provided.

=== YOUR TASK ===
1. Read the trading logic conditions
2. Identify EVERY unique stock ticker symbol mentioned (before _Close, _RSI, _Long_MA, etc.)
3. Return them as a comma-separated list

=== RULES ===
- Extract symbols from patterns like: NVDA_Close, SPY_RSI, TSLA_Long_MA, etc.
- DO NOT include "CASH" (it's not a real ticker)
- DO NOT include "default"
- ONLY return valid, real stock ticker symbols
- Output format: SYMBOL1,SYMBOL2,SYMBOL3 (comma-separated, no spaces)
- NO explanations, NO extra text, JUST the comma-separated symbols

=== EXAMPLES ===

Input: "NVDA_RSI > 70 ` SQQQ\nNVDA_Close > NVDA_Long_MA ` TQQQ\ndefault ` CASH"
Output: NVDA,SQQQ,TQQQ

Input: "SPY_Close > SPY_Long_MA & QQQ_RSI < 30 ` UVXY\ndefault ` CASH"
Output: SPY,QQQ,UVXY

Input: "AAPL_SuperTrend == 1 ` AAPL\nAAPL_RSI < 30 ` TQQQ\ndefault ` CASH"
Output: AAPL,TQQQ

Now extract all symbols from the user's trading logic:
"""
    message = anthropic_client.messages.create(
        model=model,
        max_tokens=4096,
        temperature=temperature,
        system=system,
        messages=[
            {'role': 'user', 'content': user}
        ]
    )

    return message.content[0].text




def parse_custom_logic(logic_text):
    import json
    import re

    response_text = fetch_anthropic_response(user=logic_text, temperature=0)
    print("Raw response from Claude:", response_text)

    # Try to extract JSON from response (handle cases where Claude adds markdown or extra text)
    try:
        # First try direct JSON parse
        response_json = json.loads(response_text)
    except json.JSONDecodeError:
        # Try to extract JSON from markdown code blocks or other wrapping
        json_match = re.search(r'\{[\s\S]*"logic"[\s\S]*"reasoning"[\s\S]*\}', response_text)
        if json_match:
            response_json = json.loads(json_match.group(0))
        else:
            # Fallback: treat as plain text logic (backward compatibility)
            print("Warning: Could not parse JSON, treating as plain text")
            response_json = {"logic": response_text, "reasoning": ""}

    logic_text = response_json.get("logic", "")
    reasoning = response_json.get("reasoning", "")

    print("Extracted logic:", logic_text)
    print("Extracted reasoning:", reasoning)

    lines = logic_text.strip().split('\n')
    conditions = []
    for line in lines:
        if '`' in line:
            # Split only on the first backtick to handle cases with multiple backticks
            parts = line.split('`', 1)
            if len(parts) == 2:
                condition, result = parts
                conditions.append((condition.strip(), result.strip()))

    # Return both conditions and reasoning
    return conditions, reasoning

def apply_custom_logic(df, conditions):
    def evaluate_condition(condition):
        return df.eval(condition.replace('!', '~'))

    result = pd.Series([''] * len(df), index=df.index)
    for condition, value in conditions[:-1]:  # All but the last (default) condition
        if '?' in value:  # Ternary operation
            true_value, false_value = value.split('?')
            mask = evaluate_condition(condition)
            result = result.mask(mask & (result == ''), true_value.strip())
            result = result.mask(mask & (result == ''), false_value.strip())
        else:
            result = result.mask(evaluate_condition(condition) & (result == ''), value)

    # Apply default value
    result = result.mask(result == '', conditions[-1][1])
    return result


def fetch_historical_data(symbol, start_date, end_date):
    data = yf.download(symbol, start=start_date, end=end_date)
    # Flatten MultiIndex columns if present
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    return data

def true_range(df):
    high_low = df['High'] - df['Low']
    high_close = np.abs(df['High'] - df['Close'].shift())
    low_close = np.abs(df['Low'] - df['Close'].shift())
    true_range = np.maximum(high_low, high_close, low_close)
    return true_range

def average_true_range(df, period=10):
    df['tr'] = true_range(df)
    df['atr'] = df['tr'].rolling(period).mean()
    df.drop(columns=['tr'], inplace=True)
    return df

def supertrend(df, period=10, multiplier=3):
    df = average_true_range(df, period)
    hl2 = (df['High'] + df['Low']) / 2
    # Ensure hl2 is a Series, not DataFrame
    if isinstance(hl2, pd.DataFrame):
        hl2 = hl2.iloc[:, 0]
    df['upperband'] = hl2 + (multiplier * df['atr'])
    df['lowerband'] = hl2 - (multiplier * df['atr'])
    df['SuperTrend'] = True  # Changed from 'in_uptrend' to 'SuperTrend'

    for current in range(1, len(df.index)):
        previous = current - 1

        if df['Close'].iloc[current] > df['upperband'].iloc[previous]:
            df.loc[df.index[current], 'SuperTrend'] = True
        elif df['Close'].iloc[current] < df['lowerband'].iloc[previous]:
            df.loc[df.index[current], 'SuperTrend'] = False
        else:
            df.loc[df.index[current], 'SuperTrend'] = df['SuperTrend'].iloc[previous]

            if df['SuperTrend'].iloc[current] and df['lowerband'].iloc[current] < df['lowerband'].iloc[previous]:
                df.loc[df.index[current], 'lowerband'] = df['lowerband'].iloc[previous]
            if not df['SuperTrend'].iloc[current] and df['upperband'].iloc[current] > df['upperband'].iloc[previous]:
                df.loc[df.index[current], 'upperband'] = df['upperband'].iloc[previous]

    return df



def calculate_rsi(data, window=10):
    delta = data['Close'].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.ewm(com=window-1, min_periods=window).mean()
    avg_loss = loss.ewm(com=window-1, min_periods=window).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def calculate_macd(df, short_window=12, long_window=26, signal_window=9):
    df['EMA_short'] = df['Close'].ewm(span=short_window, adjust=False).mean()
    df['EMA_long'] = df['Close'].ewm(span=long_window, adjust=False).mean()
    df['MACD'] = df['EMA_short'] - df['EMA_long']
    df['Signal_Line'] = df['MACD'].ewm(span=signal_window, adjust=False).mean()
    return df


def calculate_technical_indicators(df, long_ma, short_ma, rsi, short_window=12, long_window=26, signal_window=9):
    df['Long_MA'] = df['Close'].rolling(window=long_ma).mean()
    df['Short_MA'] = df['Close'].rolling(window=short_ma).mean()
    df['RSI'] = calculate_rsi(df, window=rsi)
    df = supertrend(df)
    df = calculate_macd(df, short_window=short_window, long_window=long_window, signal_window=signal_window)
    return df


def process_data(symbols, long_ma, short_ma, rsi, custom_logic):
    all_data_frames = []
    conditions, reasoning = parse_custom_logic(custom_logic)
    symbols = fetch_anthropic_symbols(user=str(conditions),temperature=0).split(',')
    print(symbols)
    print("Strategy Reasoning:", reasoning)

    for symbol in symbols:
        end_date1 = datetime.datetime.today()
        start_date1 = end_date1 - datetime.timedelta(days=10*365)
        data = fetch_historical_data(symbol, start_date1, end_date1)
        data_with_indicators = calculate_technical_indicators(data, long_ma, short_ma, rsi)
        data_with_indicators['Symbol'] = symbol
        all_data_frames.append(data_with_indicators)

    final_df = pd.concat(all_data_frames)
    final_df.reset_index(inplace=True)
    final_df = final_df[['Date', 'Symbol', 'Open', 'Close', 'Long_MA', 'Short_MA', 'RSI', 'MACD', 'Signal_Line', 'upperband', 'lowerband', 'SuperTrend']]

    # Create CASH data
    unique_dates = final_df['Date'].unique()
    cash_data = pd.DataFrame({
        'Date': unique_dates,
        'Symbol': 'CASH',
        'Open': 1,
        'Close': 1,
        'Long_MA': 1,
        'Short_MA': 1,
        'RSI': 1,
        'MACD': 1,
        'Signal_Line': 1,
        'upperband': 1,
        'lowerband': 1,
        'SuperTrend': 1
    })

    # Append CASH data to final_df
    final_df = pd.concat([final_df, cash_data], ignore_index=True)

    pivoted_df = final_df.pivot_table(index='Date', columns='Symbol', 
                                      values=['Open', 'Close', 'Long_MA', 'Short_MA', 'RSI', 'MACD', 'Signal_Line', 'upperband', 'lowerband', 'SuperTrend'])
    pivoted_df.columns = [f'{symbol}_{metric}' for metric, symbol in pivoted_df.columns]
    pivoted_df.reset_index(inplace=True)

    predicted_df = pivoted_df.copy()

    predicted_df['Rec_High_Risk'] = apply_custom_logic(pivoted_df, conditions)

    return final_df, predicted_df, reasoning


def calculate_benchmark_performance(start_date, end_date, initial_amount=100):
    """Calculate buy-and-hold performance for benchmark symbols: VOO, NVDA, TQQQ"""
    benchmarks = ['VOO', 'NVDA', 'TQQQ']
    benchmark_results = {}

    for symbol in benchmarks:
        try:
            # Fetch historical data
            data = fetch_historical_data(symbol, start_date, end_date)

            if len(data) == 0:
                benchmark_results[symbol] = {'roi': 0, 'final_value': initial_amount, 'error': 'No data'}
                continue

            # Get first and last prices
            first_price = data['Close'].iloc[0]
            last_price = data['Close'].iloc[-1]

            # Calculate shares bought with initial amount
            shares = initial_amount / first_price

            # Calculate final value
            final_value = shares * last_price
            roi = ((final_value - initial_amount) / initial_amount) * 100

            benchmark_results[symbol] = {
                'roi': roi,
                'final_value': final_value,
                'first_price': first_price,
                'last_price': last_price
            }
        except Exception as e:
            benchmark_results[symbol] = {'roi': 0, 'final_value': initial_amount, 'error': str(e)}

    return benchmark_results

def perform_backtesting(predicted_df, final_df, start_date, end_date, initial_amount=100):
    predicted_df = predicted_df[(predicted_df['Date'] >= start_date) & (predicted_df['Date'] <= end_date)]
    final_df = final_df[(final_df['Date'] >= start_date) & (final_df['Date'] <= end_date)]

    rec_df = predicted_df[['Date', 'Rec_High_Risk']].rename(columns={'Rec_High_Risk': 'Rec'})
    rec_df['Prev_Rec'] = rec_df['Rec'].shift(1)
    merged_df = rec_df.merge(final_df[['Date', 'Symbol', 'Close']],
                             left_on=['Date', 'Rec'],
                             right_on=['Date', 'Symbol'],
                             how='left').rename(columns={'Close': 'Close_New'})
    merged_df = merged_df.merge(final_df[['Date', 'Symbol', 'Close']],
                                left_on=['Date', 'Prev_Rec'],
                                right_on=['Date', 'Symbol'],
                                how='left').rename(columns={'Close': 'Close_Prev'})
    merged_df = merged_df[['Date', 'Rec', 'Prev_Rec', 'Close_New', 'Close_Prev']]
    merged_df['rownum'] = range(1, len(merged_df) + 1)

    current_amount = 0
    current_rec = None
    portfolio_value = np.zeros(len(merged_df))
    current_amount_track = np.zeros(len(merged_df))

    for i in range(len(merged_df)):
        row = merged_df.iloc[i]
        if i == 0:
            current_rec = row['Rec']
            current_amount = initial_amount / row['Close_New']
        elif pd.notna(row['Prev_Rec']) and row['Rec'] != row['Prev_Rec']:
            current_amount *= row['Close_Prev']
            current_rec = row['Rec']
            current_amount /= row['Close_New']
        portfolio_value[i] = current_amount * row['Close_New']
        current_amount_track[i] = current_amount

    final_value = portfolio_value[-1]
    roi = (final_value - initial_amount) / initial_amount * 100

    merged_df['Portfolio_Value'] = portfolio_value
    merged_df['Current_Amount'] = current_amount_track

    # Calculate quarterly and yearly performance
    merged_df['Year'] = merged_df['Date'].dt.year
    merged_df['Quarter'] = merged_df['Date'].dt.quarter

    # Yearly performance - calculate return from start to end of each year
    yearly_data = merged_df.groupby('Year').agg({
        'Portfolio_Value': ['first', 'last']
    }).reset_index()
    yearly_data.columns = ['Year', 'Start_Value', 'End_Value']
    yearly_data['YearlyReturn'] = ((yearly_data['End_Value'] - yearly_data['Start_Value']) / yearly_data['Start_Value']) * 100

    yearly_performance = yearly_data[['Year', 'YearlyReturn']].copy()
    yearly_performance['Portfolio_Value'] = yearly_performance['YearlyReturn'] / 100  # Keep for compatibility

    # Quarterly performance - calculate return from start to end of each quarter
    quarterly_data = merged_df.groupby(['Year', 'Quarter']).agg({
        'Portfolio_Value': ['first', 'last'],
        'Date': ['min', 'max', 'count']
    }).reset_index()
    quarterly_data.columns = ['Year', 'Quarter', 'Start_Value', 'End_Value', 'Start_Date', 'End_Date', 'Days_Count']
    quarterly_data['Return'] = ((quarterly_data['End_Value'] - quarterly_data['Start_Value']) / quarterly_data['Start_Value']) * 100

    # Check if quarter is complete (has close to full trading days)
    # A full quarter typically has 60-65 trading days
    quarterly_data['IsComplete'] = quarterly_data['Days_Count'] >= 50

    # Check if it's the current quarter (last quarter in the dataset)
    last_quarter_idx = quarterly_data.index[-1]
    quarterly_data.loc[last_quarter_idx, 'IsComplete'] = False

    # Create labels with QTD for incomplete quarters
    quarterly_data['YearQuarter'] = quarterly_data.apply(
        lambda row: f"{int(row['Year'])}Q{int(row['Quarter'])}" + ("" if row['IsComplete'] else " (QTD)"),
        axis=1
    )

    quarterly_performance = quarterly_data[['Year', 'Quarter', 'YearQuarter', 'Return']].copy()
    quarterly_performance['Portfolio_Value'] = quarterly_performance['Return'] / 100  # Keep for compatibility

    return merged_df, final_value, roi, quarterly_performance, yearly_performance


def analyze_performance(merged_df):
    #filtered_df = merged_df[merged_df['Rec'] != merged_df['Prev_Rec']].copy()
    filtered_df = merged_df.copy()
    filtered_df['ROI'] = (filtered_df['Portfolio_Value'] - filtered_df['Portfolio_Value'].shift(1)) * 100 / filtered_df['Portfolio_Value'].shift(1)
    filtered_df['days_diff'] = filtered_df['Date'] - filtered_df['Date'].shift(1)
    filtered_df = filtered_df.sort_values(by='Date', ascending=False)
    summary = filtered_df.groupby('Prev_Rec').agg(
        Trade_Count=('Prev_Rec', 'size'),
        Average_ROI=('ROI', lambda x: x.mean(skipna=True)),
        Total_ROI=('ROI', lambda x: x.sum(skipna=True)),
        Maximum_Roi=('ROI', lambda x: x.max(skipna=True)),
        Minimum_ROI = ('ROI', lambda x: x.min(skipna=True)),
        Median_Holding_Period=('days_diff', lambda x: x.median(skipna=True))
    ).reset_index()
    summary.rename(columns={'Prev_Rec': 'Recommendation'}, inplace=True)

    # Format numeric columns to two decimal places
    numeric_columns = ['Average_ROI', 'Total_ROI']
    for col in numeric_columns:
        summary[col] = summary[col].apply(lambda x: f'{x:.2f}')

    # Convert Median_Holding_Period to days as an integer
    summary['Median_Holding_Period'] = summary['Median_Holding_Period'].dt.days.astype(int)

    return summary


def generate_color():
    """Generate a random color in RGBA format."""
    r = random.randint(0, 255)
    g = random.randint(0, 255)
    b = random.randint(0, 255)
    return f'rgba({r},{g},{b},0.3)'

def create_portfolio_value_chart(merged_df):
    fig = go.Figure()

    # Generate colors for each unique stock with better terminal colors
    unique_stocks = merged_df['Rec'].unique()
    terminal_colors = ['rgba(0, 212, 255, 0.15)', 'rgba(0, 255, 136, 0.15)', 'rgba(255, 187, 0, 0.15)',
                       'rgba(255, 51, 102, 0.15)', 'rgba(255, 102, 0, 0.15)', 'rgba(153, 102, 255, 0.15)']
    colors = {stock: terminal_colors[i % len(terminal_colors)] for i, stock in enumerate(unique_stocks)}

    # Add shaded regions for each stock holding period
    last_rec = None
    start_date = None
    for i, row in merged_df.iterrows():
        current_rec = row['Rec']
        if current_rec != last_rec:
            if last_rec is not None and start_date is not None:
                fig.add_trace(go.Scatter(
                    x=[start_date, row['Date'], row['Date'], start_date],
                    y=[0, 0, max(merged_df['Portfolio_Value']), max(merged_df['Portfolio_Value'])],
                    fill='toself',
                    fillcolor=colors[last_rec],
                    line=dict(color='rgba(255,255,255,0)'),
                    showlegend=False,
                    hoverinfo='skip'
                ))
            start_date = row['Date']
        last_rec = current_rec

    # Add the final shaded region
    if last_rec is not None and start_date is not None:
        fig.add_trace(go.Scatter(
            x=[start_date, merged_df.iloc[-1]['Date'], merged_df.iloc[-1]['Date'], start_date],
            y=[0, 0, max(merged_df['Portfolio_Value']), max(merged_df['Portfolio_Value'])],
            fill='toself',
            fillcolor=colors[last_rec],
            line=dict(color='rgba(255,255,255,0)'),
            showlegend=False,
            hoverinfo='skip'
        ))

    # Add the line chart for portfolio value on top
    fig.add_trace(go.Scatter(
        x=merged_df['Date'],
        y=merged_df['Portfolio_Value'],
        mode='lines',
        name='Portfolio Value',
        line=dict(color='#00d4ff', width=2.5),
        text=[f"Date: {date.strftime('%Y-%m-%d')}<br>Value: ${value:.2f}<br>Holding: {stock}"
              for date, value, stock in zip(merged_df['Date'], merged_df['Portfolio_Value'], merged_df['Rec'])],
        hoverinfo='text',
        showlegend=True
    ))

    # Add hover info for each shaded region by creating invisible lines for the legend
    for stock, color in colors.items():
        solid_color = color.replace('0.15', '0.8')  # Make legend colors more visible
        fig.add_trace(go.Scatter(
            x=[None],
            y=[None],
            mode='lines',
            line=dict(color=solid_color, width=8),
            name=f'{stock}',
            showlegend=True
        ))

    fig.update_layout(
        title='',
        xaxis_title='',
        yaxis_title='Portfolio Value ($)',
        hovermode='x unified',
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1,
            bgcolor='rgba(10, 10, 10, 0.8)',
            bordercolor='#2a2a2a',
            borderwidth=1,
            font=dict(size=10)
        ),
        margin=dict(l=60, r=20, t=60, b=40)
    )

    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    # To visualize the function update, call it after running your backtesting
    # merged_df = <result from perform_backtesting>
    # chart_json = create_portfolio_value_chart(merged_df)
# print(chart_json)  # or render it in your HTML template as required  



def create_yearly_performance_chart(yearly_performance):
    """Create a clean, terminal-style yearly performance bar chart"""
    # Filter out NaN values
    yearly_performance_clean = yearly_performance.dropna(subset=['YearlyReturn']).copy()

    if len(yearly_performance_clean) == 0:
        yearly_performance_clean = yearly_performance.copy()
        yearly_performance_clean['YearlyReturn'] = 0

    # Convert Year to string for categorical x-axis
    year_labels = [str(int(y)) for y in yearly_performance_clean['Year']]
    returns = yearly_performance_clean['YearlyReturn'].tolist()

    # Terminal color scheme: green for gains, red for losses
    colors = ['#00ff88' if val >= 0 else '#ff3366' for val in returns]

    fig = go.Figure()

    # Add main bar trace
    fig.add_trace(go.Bar(
        x=year_labels,
        y=returns,
        marker=dict(
            color=colors,
            line=dict(color='#1a1a1a', width=2),
            opacity=0.9
        ),
        text=[f"{val:+.1f}%" for val in returns],
        textposition='outside',
        textfont=dict(
            size=12,
            color='#e0e0e0',
            family='IBM Plex Mono, monospace'
        ),
        hovertemplate='<b>%{x}</b><br>Return: %{y:.2f}%<extra></extra>'
    ))

    # Configure layout with terminal aesthetic
    fig.update_layout(
        title='',
        xaxis=dict(
            title='',
            type='category',
            showgrid=False,
            zeroline=False,
            tickfont=dict(size=14, family='IBM Plex Mono, monospace'),
            linecolor='#2a2a2a'
        ),
        yaxis=dict(
            title='',
            tickformat='+.0f',
            ticksuffix='%',
            showgrid=True,
            gridcolor='#1a1a1a',
            gridwidth=1,
            zeroline=True,
            zerolinecolor='#00d4ff',
            zerolinewidth=2,
            tickfont=dict(size=11, family='IBM Plex Mono, monospace')
        ),
        showlegend=False,
        margin=dict(l=60, r=20, t=20, b=40),
        height=400,
        bargap=0.3,
        plot_bgcolor='#000000',
        paper_bgcolor='#0a0a0a'
    )

    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)


def create_quarterly_performance_chart(quarterly_performance):
    """Create a clean, terminal-style quarterly performance bar chart"""
    # The data has 'Return' column already calculated
    quarterly_performance_clean = quarterly_performance.dropna(subset=['Return']).copy()

    if len(quarterly_performance_clean) == 0:
        quarterly_performance_clean = quarterly_performance.copy()
        if 'Return' not in quarterly_performance_clean.columns:
            quarterly_performance_clean['Return'] = 0
        if 'YearQuarter' not in quarterly_performance_clean.columns:
            quarterly_performance_clean['YearQuarter'] = '2025Q1'

    quarter_labels = quarterly_performance_clean['YearQuarter'].tolist()
    returns = quarterly_performance_clean['Return'].tolist()

    # Debug: Print data to console
    print(f"DEBUG - Quarterly data length: {len(quarterly_performance_clean)}")
    print(f"DEBUG - Quarter labels: {quarter_labels}")
    print(f"DEBUG - Returns: {returns}")

    # Terminal color scheme: cyan for QTD (incomplete), green/red for complete
    colors = []
    for i, label in enumerate(quarter_labels):
        if '(QTD)' in label:
            # Use cyan for incomplete quarters
            colors.append('#00d4ff' if returns[i] >= 0 else '#ff6600')
        else:
            # Use green/red for complete quarters
            colors.append('#00ff88' if returns[i] >= 0 else '#ff3366')

    fig = go.Figure()

    # Add main bar trace
    fig.add_trace(go.Bar(
        x=quarter_labels,
        y=returns,
        marker=dict(
            color=colors,
            line=dict(color='#1a1a1a', width=2),
            opacity=0.9
        ),
        text=[f"{val:+.1f}%" for val in returns],
        textposition='outside',
        textfont=dict(
            size=11,
            color='#e0e0e0',
            family='IBM Plex Mono, monospace'
        ),
        hovertemplate='<b>%{x}</b><br>Return: %{y:.2f}%<extra></extra>'
    ))

    # Configure layout with terminal aesthetic
    fig.update_layout(
        title='',
        xaxis=dict(
            title='',
            type='category',
            showgrid=False,
            zeroline=False,
            tickfont=dict(size=11, family='IBM Plex Mono, monospace'),
            tickangle=-45,
            linecolor='#2a2a2a'
        ),
        yaxis=dict(
            title='',
            tickformat='+.0f',
            ticksuffix='%',
            showgrid=True,
            gridcolor='#1a1a1a',
            gridwidth=1,
            zeroline=True,
            zerolinecolor='#00d4ff',
            zerolinewidth=2,
            tickfont=dict(size=11, family='IBM Plex Mono, monospace')
        ),
        showlegend=False,
        margin=dict(l=60, r=20, t=20, b=80),
        height=400,
        bargap=0.2,
        plot_bgcolor='#000000',
        paper_bgcolor='#0a0a0a'
    )

    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)



def prepare_portfolio_data(merged_df):
    """Prepare portfolio value data for D3.js line chart with benchmark data"""
    data = merged_df[['Date', 'Portfolio_Value', 'Rec']].copy()

    # Get benchmark data for the same date range
    start_date = data['Date'].min()
    end_date = data['Date'].max()

    benchmarks_overtime = {}
    for symbol in ['VOO', 'TQQQ', 'NVDA']:
        try:
            bench_data = yf.download(symbol, start=start_date, end=end_date, progress=False)
            if not bench_data.empty:
                # Normalize to start at 100 like portfolio
                bench_data = bench_data[['Close']].copy()
                bench_data.columns = ['Price']
                bench_data['Value'] = (bench_data['Price'] / bench_data['Price'].iloc[0]) * 100
                bench_data = bench_data.reset_index()
                bench_data['Date'] = bench_data['Date'].dt.strftime('%Y-%m-%d')
                benchmarks_overtime[symbol] = {
                    'dates': bench_data['Date'].tolist(),
                    'values': bench_data['Value'].tolist()
                }
        except:
            pass

    # Get holdings data for unique tickers (excluding CASH)
    unique_holdings = [rec for rec in data['Rec'].unique() if rec != 'CASH']
    holdings_overtime = {}
    for symbol in unique_holdings:
        try:
            hold_data = yf.download(symbol, start=start_date, end=end_date, progress=False)
            if not hold_data.empty:
                # Normalize to start at 100 like portfolio
                hold_data = hold_data[['Close']].copy()
                hold_data.columns = ['Price']
                hold_data['Value'] = (hold_data['Price'] / hold_data['Price'].iloc[0]) * 100
                hold_data = hold_data.reset_index()
                hold_data['Date'] = hold_data['Date'].dt.strftime('%Y-%m-%d')
                holdings_overtime[symbol] = {
                    'dates': hold_data['Date'].tolist(),
                    'values': hold_data['Value'].tolist()
                }
        except:
            pass

    data['Date'] = data['Date'].dt.strftime('%Y-%m-%d')

    result = {
        'dates': data['Date'].tolist(),
        'portfolio_values': data['Portfolio_Value'].tolist(),
        'recommendations': data['Rec'].tolist(),
        'benchmarks': benchmarks_overtime,
        'holdings': holdings_overtime
    }
    return result

def prepare_yearly_data(yearly_performance):
    """Prepare yearly performance data for D3.js bar chart"""
    yearly_clean = yearly_performance.dropna(subset=['YearlyReturn']).copy()

    if len(yearly_clean) == 0:
        return {'labels': [], 'values': []}

    return {
        'labels': [str(int(y)) for y in yearly_clean['Year'].tolist()],
        'values': yearly_clean['YearlyReturn'].tolist()
    }

def prepare_quarterly_data(quarterly_performance):
    """Prepare quarterly performance data for D3.js bar chart"""
    quarterly_clean = quarterly_performance.dropna(subset=['Return']).copy()

    if len(quarterly_clean) == 0:
        return {'labels': [], 'values': []}

    return {
        'labels': quarterly_clean['YearQuarter'].tolist(),
        'values': quarterly_clean['Return'].tolist()
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/backtest', methods=['POST'])
def api_backtest():
    try:
        data = request.get_json()
        start_date = data['start_date']
        end_date = data['end_date']
        symbols = []
        long_ma = int(data['long_ma'])
        short_ma = int(data['short_ma'])
        rsi = int(data['rsi'])
        custom_logic = data['custom_logic']

        final_df, predicted_df, reasoning = process_data(symbols, long_ma, short_ma, rsi, custom_logic)
        merged_df, final_value, roi, quarterly_performance, yearly_performance = perform_backtesting(predicted_df, final_df, start_date, end_date)
        summary_df = analyze_performance(merged_df)

        # Convert summary to JSON for D3.js rendering
        summary_data = summary_df.to_dict('records')

        # Calculate benchmark performance
        benchmarks = calculate_benchmark_performance(start_date, end_date)

        # Prepare data for D3.js charts
        portfolio_data = prepare_portfolio_data(merged_df)
        yearly_data = prepare_yearly_data(yearly_performance)
        quarterly_data = prepare_quarterly_data(quarterly_performance)
        conditions, _ = parse_custom_logic(custom_logic)  # Re-parse to get conditions for display

        return jsonify({
            'success': True,
            'final_value': final_value,
            'roi': roi,
            'summary_data': summary_data,
            'portfolio_data': portfolio_data,
            'yearly_data': yearly_data,
            'quarterly_data': quarterly_data,
            'conditions': conditions,
            'reasoning': reasoning,
            'benchmarks': benchmarks,
            'start_date': start_date,
            'end_date': end_date
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)