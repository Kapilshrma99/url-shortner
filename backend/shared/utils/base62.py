ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode_base62(number: int) -> str:
    if number == 0:
        return ALPHABET[0]
    base = len(ALPHABET)
    encoded = []
    while number > 0:
        number, remainder = divmod(number, base)
        encoded.append(ALPHABET[remainder])
    return "".join(reversed(encoded))
