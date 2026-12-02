import io
import base64
import hashlib
import hmac
import time

import qrcode
import qrcode.image.svg
from qrcode.constants import ERROR_CORRECT_L

MAX_AGE_SECONDS = 60
SIG_LENGTH = 10


def empty_token(machine):
    if not machine.qr_token:
        raise ValueError(f"Machine {machine} has no QR token")
    return machine.qr_token

def _signature(machine, stamp):
    message = f"{machine.code.upper()}.{stamp}".encode()
    digest = hmac.new(empty_token(machine).encode(), message, hashlib.sha256).digest()
    return base64.b32encode(digest).decode()[:SIG_LENGTH]

def create_token(machine):
    stamp = format(int(time.time()), "X")
    return f"{machine.code.upper()}.{stamp}.{_signature(machine, stamp)}"

def verify_token(machine, token):
    try:
        code, stamp, signature = token.upper().split(".")
        age = int(time.time()) - int(stamp, 16)
    except ValueError:
        return False
    if code != machine.code.upper() or not -5 <= age <= MAX_AGE_SECONDS:
        return False
    return hmac.compare_digest(_signature(machine, stamp), signature)

def qr_code(text):
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_L, border=4)
    qr.add_data(text.upper())
    qr.make(fit=True)
    return qr

def render_svg(text):
    buffer = io.BytesIO()
    qr_code(text).make_image(image_factory=qrcode.image.svg.SvgPathImage).save(buffer)
    return buffer.getvalue()

