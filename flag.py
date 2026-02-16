"""
Flag Obfuscation Module
=======================
Stores and reconstructs the CTF flag.
Flag is XOR'd and split - reconstruction happens ONLY after verified win.
"""

# The flag is stored in obfuscated form - XOR'd with a key and split into parts
# Reconstruction happens ONLY after win condition is verified

_FLAG_PARTS = [
    bytes([0x1b, 0x11, 0x13, 0x08, 0x1b, 0x21, 0x19, 0x6e, 0x14, 0x05, 0x03, 0x6a, 0x0f, 0x05, 0x0d,
     0x6b, 0x14, 0x65, 0x27])
]
_XOR_KEY = 0x5A # XOR key for deobfuscation


def xor_decode(data: bytearray, key: int) -> None:
    """XOR decode function - modifies data in-place."""
    for i in range(len(data)):
        data[i] ^= key


def reconstruct_flag(verified_win: bool) -> str:
    """
    Reconstruct flag ONLY if win condition is legitimately verified.
    
    Args:
        verified_win: Must be True from GameEngine.get_verified_win_state()
        
    Returns:
        The decoded flag string, or empty string if not verified
    """
    if not verified_win:
        return ""
    
    combined = bytearray(b''.join(_FLAG_PARTS))
    xor_decode(combined, _XOR_KEY)
    return combined.decode('utf-8', errors='replace')


def encode_flag(plaintext_flag: str) -> list:
    """
    Utility function to encode a new flag for storage.
    Use this to generate new _FLAG_PARTS values.
    
    Args:
        plaintext_flag: The flag in plaintext (e.g., "CTF{my_flag}")
        
    Returns:
        List of encoded bytes that can be split into _FLAG_PARTS
    """
    encoded = [b ^ _XOR_KEY for b in plaintext_flag.encode()]
    return encoded


if __name__ == "__main__":
    # Utility: encode a new flag
    import sys
    if len(sys.argv) > 1:
        new_flag = sys.argv[1]
        encoded = encode_flag(new_flag)
        print(f"Encoded bytes for '{new_flag}':")
        print(encoded)
        print(f"\nAs hex: {[hex(b) for b in encoded]}")
    else:
        print("Usage: python flag.py 'YOUR_FLAG_HERE'")
        print("This will output the XOR-encoded bytes to use in _FLAG_PARTS")
