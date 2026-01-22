import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler

def create_labels(df, window_minutes=30, target_return=0.015):
    """
    Crea la columna 'target'. 
    1 si el precio sube un target_return en los próximos window_minutes.
    0 en caso contrario.
    """
    # Calculamos cuántas filas representan los minutos deseados
    # Si cada vela es de 5min, 30min son 6 velas.
    candles_to_look_ahead = window_minutes // 5 
    
    df['target'] = 0
    for i in range(len(df) - candles_to_look_ahead):
        # Buscamos el precio máximo en la ventana futura
        future_max = df['high'].iloc[i + 1 : i + 1 + candles_to_look_ahead].max()
        current_close = df['close'].iloc[i]
        
        if (future_max - current_close) / current_close >= target_return:
            df.at[i, 'target'] = 1
            
    return df

def prepare_data(file_path):
    df = pd.read_csv(file_path)
    
    # 1. Etiquetado
    df = create_labels(df)
    
    # 2. Selección de características (Features)
    # Por ahora solo usaremos el precio y volumen
    features = ['open', 'high', 'low', 'close', 'volume']
    
    # 3. Normalización (Escalar entre 0 y 1)
    scaler = MinMaxScaler()
    df[features] = scaler.fit_transform(df[features])
    
    return df, scaler

# En src/preprocessing.py
if __name__ == "__main__":
    df_ready, scaler = prepare_data('data/eth_coinbase_5m.csv') 
    
    print("--- Análisis de Etiquetas ---")
    counts = df_ready['target'].value_counts()
    print(f"Clase 0 (No sube): {counts[0]}")
    print(f"Clase 1 (Sube 1.5%): {counts[1]}")
    print(f"Ratio de éxito: {100 * counts[1] / len(df_ready):.2f}%")
    
    df_ready.to_csv('data/eth_processed.csv', index=False)