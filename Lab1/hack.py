from caesar import decrypt

def hack(ciphertext: str) -> str:
    """взлом шифра цезаря перебором ключей"""
    for  shift in range(1, 26):
        text = decrypt(ciphertext, shift)
        print(shift, text)

    return "", 0



from caesar import decrypt


def hack(ciphertext: str) -> tuple[str, int]:
    """Взламывает шифр Цезаря с помощью частотного анализа."""

    frequencies = {
        'a': 8.17, 'b': 1.49, 'c': 2.78, 'd': 4.25,
        'e': 12.70, 'f': 2.23, 'g': 2.02, 'h': 6.09,
        'i': 6.97, 'j': 0.15, 'k': 0.77, 'l': 4.03,
        'm': 2.41, 'n': 6.75, 'o': 7.51, 'p': 1.93,
        'q': 0.10, 'r': 5.99, 's': 6.33, 't': 9.06,
        'u': 2.76, 'v': 0.98, 'w': 2.36, 'x': 0.15,
        'y': 1.97, 'z': 0.07
    }

    best_score = float('inf')
    best_text = ""
    best_shift = 0

    for shift in range(1, 26):
        text = decrypt(ciphertext, shift).lower()

        letters = []
        for char in text:
            if 'a' <= char <= 'z':
                letters.append(char)

        if len(letters) == 0:
            continue

        score = 0

        for letter in frequencies:
            observed = letters.count(letter)
            expected = len(letters) * frequencies[letter] / 100
            score += (observed - expected) ** 2 / expected


        allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,!?;:'\"()-"

        for char in text:
            if char not in allowed:
                score += 10


        if score < best_score:
            best_score = score
            best_text = decrypt(ciphertext, shift)
            best_shift = shift

    return best_text, best_shift


if __name__ == "__main__":
    encrypted = "Khoor/#Zruog$"

    text, shift = hack(encrypted)

    print("Расшифрованный текст:", text)
    print("Найденный ключ:", shift)
