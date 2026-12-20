import io
import secrets
from typing import Tuple

from captcha.image import ImageCaptcha

def generate_captcha(size: int = 4) -> Tuple[io.BytesIO, str]:
    """Generate a captcha image and return it as a BytesIO object along with the text."""
    random_hex = secrets.token_hex(size)
    image = ImageCaptcha(width=300, height=200)
    image_data = io.BytesIO()
    image.write(random_hex, image_data)
    image_data.seek(0)
    return image_data, random_hex

if __name__ == "__main__":
    # Example usage
    captcha_image, captcha_text = generate_captcha()
    with open("captcha.png", "wb") as f:
        f.write(captcha_image.getvalue())
    print(f"Captcha text: {captcha_text}")