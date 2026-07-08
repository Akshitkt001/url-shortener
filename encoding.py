BASE62_ALPHABET="0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def encode_base62(number: int)-> str:
    if number ==0:
        return BASE62_ALPHABET[0]
    encoded =""
    base=len(BASE62_ALPHABET)
    while number>0:
        number, remainder= divmod(number, base)
        encoded= BASE62_ALPHABET[remainder]+encoded
    return encoded

def decoded_base62(short_code: str)->int:
    base =len(BASE62_ALPHABET)
    number=0
    for char in short_code:
        number=number*base+BASE62_ALPHABET.index(char)
    return number    


    
