# Short code generator (Base62)

import string

ALPHABET = string.digits + string.ascii_letters  # 0-9 + A-Z + a-z (Base62)

def encode_base62(num: int) -> str:
    if num == 0:
        return ALPHABET[0]
    base62 = ""
    while num > 0:
        num, rem = divmod(num, 62)
        base62 = ALPHABET[rem] + base62
    return base62