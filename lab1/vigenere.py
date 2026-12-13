def encrypt(plaintext: str, keyword: str) -> str:
    """шифрует текст с помощью Виженера"""
    shifts = []

    for char in keyword:
        if 'A' <= char <= 'Z':
            shifts.append(ord(char) - ord('A'))
        elif 'a' <= char <= 'z':
            shifts.append(ord(char) - ord('a'))


    if not shifts:
        raise ValueError("Ключ должен содержать английские буквы")

    result = ""
    index = 0

    for char in plaintext:
        code = ord(char)

        if 32 <= code <= 126:
            shift = shifts[index % len(shifts)]
            new_code = 32 + (code - 32 + shift) % 95
            result += chr(new_code)
            index += 1
        else:
            result += char

    return result

def decrypt(ciphertext: str, keyword: str) -> str:
    """расшифровывает текст с помощью шифра Виженера"""
    shifts = []

    for char in keyword:
        if 'A' <= char <= 'Z':
            shifts.append(ord(char) - ord('A'))
        elif 'a' <= char <= 'z':
            shifts.append(ord(char) - ord('a'))

    if not shifts:
        raise ValueError("ключ должен содержать латинские буквы")

    result = ""
    index = 0

    for char in ciphertext:
        code = ord(char)

        if 32 <= code <= 126:
            shift = shifts[index % len(shifts)]
            new_code = 32 + (code - shift - 32) % 95
            result += chr(new_code)
            index += 1
        else:
            result += char

    return result

if __name__ == "__main__":
    text = "attack at dawn"
    keyword = "LEMON"

    encrypted = encrypt(text, keyword)
    decrypted = decrypt(encrypted, keyword)

    print("исходный текст:", text)
    print("зашифрованный текст", encrypted)
    print("расшифрованный:", decrypted)