import cv2

def extract_qr_data(image_path):
    """
    Extracts QR code data using OpenCV's QRCodeDetector.
    
    Args:
        image_path (str): Path to the image containing the QR code.
    
    Returns:
        str: Decoded QR text data or None if not found.
    """
    try:
        image = cv2.imread(image_path)
        detector = cv2.QRCodeDetector()
        data, bbox, _ = detector.detectAndDecode(image)

        if data:
            return data.strip()
        else:
            print(f"❌ No QR code detected in: {image_path}")
            return None
    except Exception as e:
        print(f"❌ Error decoding QR code: {e}")
        return None

def compare_qr(uploaded_qr_path, saved_qr_path):
    """
    Compares two QR code images by decoding and checking if content matches.
    
    Args:
        uploaded_qr_path (str): Path to uploaded QR image (user input).
        saved_qr_path (str): Path to original stored QR image.
    
    Returns:
        bool: True if both QR codes contain the same data.
    """
    uploaded_data = extract_qr_data(uploaded_qr_path)
    saved_data = extract_qr_data(saved_qr_path)

    if uploaded_data is None or saved_data is None:
        return False

    return uploaded_data == saved_data
