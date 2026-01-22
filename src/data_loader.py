import ccxt
import pandas as pd
import os
import time

def fetch_historical_data_coinbase(symbol='ETH/USDT', timeframe='5m', days=60):
    # Cambiamos la instancia a Coinbase
    exchange = ccxt.coinbaseexchange() 
    
    # Calculamos el tiempo de inicio
    since = exchange.milliseconds() - (days * 24 * 60 * 60 * 1000)
    all_ohlcv = []
    
    print(f"Iniciando descarga de {days} días desde COINBASE para {symbol}...")

    while since < exchange.milliseconds():
        try:
            # Descarga de velas
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since, limit=1000)
            if not ohlcv:
                break
                
            since = ohlcv[-1][0] + 1
            all_ohlcv.extend(ohlcv)
            
            print(f"Descargadas {len(all_ohlcv)} velas...")
            
            # Coinbase es estricto con el rate limit
            time.sleep(exchange.rateLimit / 1000) 
            
        except Exception as e:
            print(f"Error durante la descarga: {e}")
            break

    df = pd.DataFrame(all_ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    
    # Guardamos indicando que es de Coinbase
    if not os.path.exists('data'): os.makedirs('data')
    file_path = f'data/eth_coinbase_{timeframe}.csv'
    df.to_csv(file_path, index=False)
    
    print(f"¡Éxito! Archivo guardado en {file_path}")
    return df

if __name__ == "__main__":
    fetch_historical_data_coinbase(days=60)