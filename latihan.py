def determinan_2x2(K):
    return K[0][0] * K[1][1] - K[0][1] * K[1][0]

def kali_matriks_mod(A, B, m):
    if len(A[0]) != len(B):
        raise ValueError("Ordo matriks tidak sesuai.")
    C = []
    for i in range(len(A)):
        baris = []
        for j in range(len(B[0])):
            total = 0
            for k in range(len(B)):
                total += A[i][k] * B[k][j]
            baris.append(total % m)
        C.append(baris)
    return C

print(determinan_2x2([[4, 1], [3, 2]]))
print(kali_matriks_mod([[4, 1], [3, 2]], [[72], [97]], 256))