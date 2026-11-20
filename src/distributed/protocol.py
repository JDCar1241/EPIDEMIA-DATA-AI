"""Protocolo Master<->Worker: mensajes JSON con prefijo de longitud (8 bytes, big-endian)."""
import json
import struct


def enviar(sock, obj):
    datos = json.dumps(obj).encode("utf-8")
    sock.sendall(struct.pack(">Q", len(datos)) + datos)


def _recibir_exacto(sock, n):
    buf = bytearray()
    while len(buf) < n:
        trozo = sock.recv(min(1 << 20, n - len(buf)))
        if not trozo:
            raise ConnectionError("Conexión cerrada")
        buf.extend(trozo)
    return bytes(buf)


def recibir(sock):
    (n,) = struct.unpack(">Q", _recibir_exacto(sock, 8))
    return json.loads(_recibir_exacto(sock, n).decode("utf-8"))
