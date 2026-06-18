"""
Modul AHP (Analytical Hierarchy Process)
Menghitung bobot kriteria berdasarkan matriks perbandingan berpasangan.
"""

import numpy as np


def buat_matriks_perbandingan(nilai_perbandingan: dict, kriteria: list) -> np.ndarray:
    """
    Membuat matriks perbandingan berpasangan dari input user.
    
    Parameters:
        nilai_perbandingan: dict dengan key tuple (i, j) dan value skala AHP (1-9)
        kriteria: list nama kriteria
        
    Returns:
        Matriks perbandingan berpasangan (numpy array)
    """
    n = len(kriteria)
    matriks = np.ones((n, n))
    
    for (i, j), nilai in nilai_perbandingan.items():
        matriks[i][j] = nilai
        matriks[j][i] = 1.0 / nilai
    
    return matriks


def hitung_bobot_ahp(matriks: np.ndarray) -> np.ndarray:
    """
    Menghitung bobot prioritas dari matriks perbandingan berpasangan
    menggunakan metode geometric mean (rata-rata geometris per baris).
    
    Parameters:
        matriks: Matriks perbandingan berpasangan
        
    Returns:
        Array bobot yang sudah dinormalisasi
    """
    n = matriks.shape[0]
    
    # Geometric mean per baris
    geo_mean = np.prod(matriks, axis=1) ** (1.0 / n)
    
    # Normalisasi
    bobot = geo_mean / geo_mean.sum()
    
    return bobot


def hitung_konsistensi(matriks: np.ndarray, bobot: np.ndarray) -> dict:
    """
    Menghitung rasio konsistensi (CR) dari matriks AHP.
    CR < 0.1 berarti matriks konsisten dan dapat diterima.
    
    Parameters:
        matriks: Matriks perbandingan berpasangan
        bobot: Bobot hasil perhitungan AHP
        
    Returns:
        dict berisi lambda_max, CI, RI, CR, dan status konsistensi
    """
    n = matriks.shape[0]
    
    # Random Index (Saaty, 1980)
    RI_TABLE = {
        1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
        6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49
    }
    
    # Hitung lambda max
    weighted_sum = matriks @ bobot
    lambda_values = weighted_sum / bobot
    lambda_max = np.mean(lambda_values)
    
    # Consistency Index
    CI = (lambda_max - n) / (n - 1) if n > 1 else 0
    
    # Random Index
    RI = RI_TABLE.get(n, 1.49)
    
    # Consistency Ratio
    CR = CI / RI if RI != 0 else 0
    
    return {
        'lambda_max': round(lambda_max, 4),
        'CI': round(CI, 4),
        'RI': round(RI, 4),
        'CR': round(CR, 4),
        'konsisten': CR < 0.1,
        'status': '✅ Konsisten (CR < 0.1)' if CR < 0.1 else '❌ Tidak Konsisten (CR ≥ 0.1)'
    }


# Label skala AHP
SKALA_AHP = {
    1: "Sama Penting",
    2: "Mendekati Sedikit Lebih Penting",
    3: "Sedikit Lebih Penting",
    4: "Mendekati Lebih Penting",
    5: "Lebih Penting",
    6: "Mendekati Sangat Penting",
    7: "Sangat Penting",
    8: "Mendekati Mutlak Penting",
    9: "Mutlak Penting"
}
