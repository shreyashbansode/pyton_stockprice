import yfinance as yf
import json
def get_stock_price(ticker_symbol:str)->str:
    """fetch the current price of a stock given it's ticker symbol"""
    try:
        stock = yf.Ticker(ticker_symbol.upper())
        # current_price = stock.fast_info('last')
        price = stock.fast_info['lastPrice']
        curency = stock.fast_info['currency']
        return json.dumps({
             "ticker":ticker_symbol.upper(),
             "price":price,
             "curency":curency
                     
                             })

    except Exception as e:
            print(f"Error fetching")
            return json.dumps({
                 "error":str(e)
            })

if __name__=='__main__':
     print(get_stock_price('TSLA'))