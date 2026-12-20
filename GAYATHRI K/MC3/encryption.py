import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
AAD=b'adss-demo-v1'
def seal(key,pcm):
    nonce=os.urandom(12)
    return nonce+AESGCM(key).encrypt(nonce,pcm,AAD)
def open_packet(key,packet):
    if len(packet)<28: raise ValueError('Truncated packet')
    return AESGCM(key).decrypt(packet[:12],packet[12:],AAD)
