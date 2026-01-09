import qrcode

def generate_qr(username, save_path):
    """
    Generates a QR code containing the given username and saves it as an image.
    
    Args:
        username (str): The username to encode in the QR.
        save_path (str): Path to save the generated QR code image.
    """
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )

        # You can store more data here if needed (e.g., JSON)
        qr.add_data(username)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        img.save(save_path)

        print(f"✅ QR code generated and saved to: {save_path}")
    except Exception as e:
        print(f"❌ Error generating QR code: {e}")
