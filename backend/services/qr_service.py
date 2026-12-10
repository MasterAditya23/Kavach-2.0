from typing import Optional

import cv2
import numpy as np


def decode_qr_image(image_bytes: bytes) -> Optional[str]:
    """Return the text hidden in a QR image, or None if no QR is found."""
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        return None

    detector = cv2.QRCodeDetector()
    data, _, _ = detector.detectAndDecode(image)
    return data if data else None