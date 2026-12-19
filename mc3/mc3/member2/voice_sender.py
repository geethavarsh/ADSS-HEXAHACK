import socket
from encryption import seal

def send_frame(sock, peer, key, pcm):
    if len(pcm)!=1024: raise ValueError('Expected 512 PCM16 samples')
    sock.sendto(seal(key,pcm),peer)
