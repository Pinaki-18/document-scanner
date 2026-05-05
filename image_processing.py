import google.generativeai as genai
import easyocr
import cv2
import numpy as np

def convert_grayscale(image):
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

def deskew_image(image):
    orig = image.copy()
    ratio = image.shape[0] / 500.0
    resized = cv2.resize(image, (int(image.shape[1] / ratio), 500))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edged = cv2.Canny(blur, 50, 150)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    dilated = cv2.dilate(edged, kernel, iterations=2)
    contours, _ = cv2.findContours(dilated.copy(), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]
    doc_contour = None
    for c in contours:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4:
            doc_contour = approx
            break
    if doc_contour is None:
        return orig
    doc_contour = doc_contour.reshape(4, 2) * ratio
    pts = doc_contour.astype("float32")
    s = pts.sum(axis=1)
    rect = np.zeros((4, 2), dtype="float32")
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    (tl, tr, br, bl) = rect
    maxWidth = max(int(np.linalg.norm(br - bl)), int(np.linalg.norm(tr - tl)))
    maxHeight = max(int(np.linalg.norm(tr - br)), int(np.linalg.norm(tl - bl)))
    dst = np.array([[0, 0], [maxWidth - 1, 0], [maxWidth - 1, maxHeight - 1], [0, maxHeight - 1]], dtype="float32")
    M = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(orig, M, (maxWidth, maxHeight))

def apply_threshold(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

def extract_text(image_path):
    reader = easyocr.Reader(['en'])
    results = reader.readtext(image_path)
    text = " ".join([res[1] for res in results])
    return text


import re

def extract_structured_data(text):
    data = {}
    
    name_match = re.search(r'Name[:\s]+([A-Za-z\s]+)', text, re.IGNORECASE)
    if name_match:
        data['name'] = name_match.group(1).strip()

    id_match = re.search(r'(ID|Roll|No)[:\s]+([A-Z0-9]+)', text, re.IGNORECASE)
    if id_match:
        data['id'] = id_match.group(2).strip()

    date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
    if date_match:
        data['date'] = date_match.group(1).strip()

    email_match = re.search(r'[\w.-]+@[\w.-]+\.\w+', text)
    if email_match:
        data['email'] = email_match.group(0).strip()

    phone_match = re.search(r'(\+?\d[\d\s\-]{9,})', text)
    if phone_match:
        data['phone'] = phone_match.group(1).strip()

    return data

    import google.generativeai as genai

from groq import Groq

def refine_with_gemini(raw_text, api_key):
    client = Groq(api_key=api_key)
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": f"""Extract and clean the following OCR text and return a JSON object with these fields:
                name, id, date_of_birth, email, phone, country.
                If a field is not found return null for that field.
                Only return valid JSON, nothing else.
                
                OCR Text: {raw_text}"""
            }
        ],
        model="llama-3.3-70b-versatile",
    )
    return chat_completion.choices[0].message.content