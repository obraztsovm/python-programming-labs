def encrypt(plaintext: str, shift: int) -> str:
    """шифрует текст с помощью шифра Цезаря"""
    result = ""

    for char in plaintext:
        code = ord(char)

        if 32 <= code <= 126:
            new_code = 32 + (code - 32 + shift) % 95
            result += chr(new_code)
        else:
            result += chr(code)

    return result

def decrypt(ciphertext: str, shift: int) -> str:
    """расшифровывает текст с помощью шифра цезаря"""
    return encrypt(ciphertext, -shift)

if __name__ == '__main__':
    text = "Hello World!"
    shift = 3

    encrypted = encrypt(text, shift)
    decrypted = decrypt(encrypted, shift)

    print("исходный текст:", text)
    print("зашифрованный:", encrypted)
    print("расшифрованный:", decrypted)
