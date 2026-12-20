import pytest

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

from communication.crypto import AudioCipher


def test_correct_key():
    key = AESGCM.generate_key(bit_length=256)
    sender = AudioCipher(key)
    receiver = AudioCipher(key)

    audio = bytes(1024)
    packet = sender.encrypt(audio)

    assert receiver.decrypt(packet) == audio


def test_wrong_key():
    sender = AudioCipher(AESGCM.generate_key(bit_length=256))
    receiver = AudioCipher(AESGCM.generate_key(bit_length=256))

    packet = sender.encrypt(bytes(1024))

    with pytest.raises(InvalidTag):
        receiver.decrypt(packet)


def test_tampered_packet():
    key = AESGCM.generate_key(bit_length=256)
    sender = AudioCipher(key)
    receiver = AudioCipher(key)

    packet = bytearray(sender.encrypt(bytes(1024)))
    packet[-1] ^= 1

    with pytest.raises(InvalidTag):
        receiver.decrypt(bytes(packet))


def test_duplicate_packet():
    key = AESGCM.generate_key(bit_length=256)
    sender = AudioCipher(key)
    receiver = AudioCipher(key)

    packet = sender.encrypt(bytes(1024))

    receiver.decrypt(packet)

    with pytest.raises(ValueError):
        receiver.decrypt(packet)


def test_invalid_packet_size():
    key = AESGCM.generate_key(bit_length=256)
    receiver = AudioCipher(key)

    with pytest.raises(ValueError):
        receiver.decrypt(b"invalid")
