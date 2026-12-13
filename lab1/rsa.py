def is_prime(n: int) -> bool:
    """проверяет, является ли число простым"""
    if n < 2:
        return False

    for i in range(2, n):
        if n % i == 0:
            return False

    return True

def gcd(a: int, b: int) -> int:
    """находит нод двух чисел"""
    while b != 0:
        a, b = b, a % b
    return abs(a)

def multiplicative_inverse(e: int, phi: int) -> int:
    """находит обратный элемент числа e по модулю phi"""
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d

    raise ValueError("обратный элемент не найден")

def generate_keypair(p: int, q: int) -> tuple[tuple[int, int], tuple[int, int]]:
    """генерирует открытый и закрытый ключи RSA"""
    if not is_prime(p) or not is_prime(q):
        raise ValueError("p и q должны быть простыми числами")

    if p == q:
        raise ValueError("p и q должны быть разными")

    n = p * q
    phi = (p - 1) * (q - 1)

    e = 2

    while e < phi:
        if gcd(e, phi) == 1:
            break
        e += 1

    d = multiplicative_inverse(e, phi)

    public_key = (e, n)
    private_key = (d, n)

    return public_key, private_key

def encrypt(public_key: tuple[int, int], text: str)  -> list[int]:
    """шифрует текст с помощью открытого ключа RSA"""
    e, n = public_key
    result = []

    for char in text:
        code = ord(char)

        if code >= n:
            raise ValueError("код символа должен быть меньше n")

        encrypted = pow(code, e, n)
        result.append(encrypted)

    return result

def decrypt(public_key: tuple[int, int], cipher_list: list[int]) -> str:
    """расшифровывет список чисел с помощью закрытого ключа RSA"""
    d, n = public_key
    result = ""

    for number in cipher_list:
        decrypted = pow(number, d, n)
        result += chr(decrypted)

    return result

if __name__ == "__main__":
    public_key, private_key = generate_keypair(11, 17)

    text = "Hello!"

    encrypted = encrypt(public_key, text)
    decrypted = decrypt(private_key, encrypted)

    print("открытый ключ: ", public_key)
    print("закрытый ключ: ", private_key)
    print("исходный текст: ", text)
    print("зашифрованный текст: ", encrypted)
    print("расшифрованный текст: ", decrypted)

