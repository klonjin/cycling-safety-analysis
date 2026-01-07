"""
Explore BRON data structure
"""
import zipfile
import pandas as pd
from pathlib import Path

zip_path = Path(r'c:\Users\deniz\Desktop\project_last\cycling-safety-analysis\data\raw\bron_2023.zip')

with zipfile.ZipFile(zip_path, 'r') as z:
    # Ongevallen (kaza) verisini oku
    ongevallen_file = '01-01-2023_31-12-2023/Ongevallengegevens/ongevallen.txt'
    
    print('=== ONGEVALLEN (Kaza Verisi) ===')
    with z.open(ongevallen_file) as f:
        df = pd.read_csv(f, nrows=5, sep=',', encoding='latin-1', quotechar='"')
        print(f'Kolon sayisi: {len(df.columns)}')
        print(f'\nKolon isimleri:')
        for i, col in enumerate(df.columns):
            print(f'  {i+1}. {col}')
        print(f'\nOrnek degerler (ilk satir):')
        for col in df.columns[:20]:
            print(f'  {col}: {df[col].iloc[0]}')
    
    # Partijen (taraflar) verisini oku
    partijen_file = '01-01-2023_31-12-2023/Ongevallengegevens/partijen.txt'
    
    print('\n\n=== PARTIJEN (Taraflar/Kurbanlar) ===')
    with z.open(partijen_file) as f:
        df_p = pd.read_csv(f, nrows=5, sep=',', encoding='latin-1', quotechar='"')
        print(f'Kolon sayisi: {len(df_p.columns)}')
        print(f'\nKolon isimleri:')
        for i, col in enumerate(df_p.columns):
            print(f'  {i+1}. {col}')
        print(f'\nOrnek degerler (ilk satir):')
        for col in df_p.columns[:15]:
            print(f'  {col}: {df_p[col].iloc[0]}')
