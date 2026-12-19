from encryption import open_packet

def receive_frame(sock,key):
    packet,peer=sock.recvfrom(2048)
    pcm=open_packet(key,packet)
    if len(pcm)!=1024: raise ValueError('Invalid frame')
    return pcm,peer
