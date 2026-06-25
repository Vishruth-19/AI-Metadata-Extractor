import os
import requests
import json
from dotenv import load_dotenv
from processor import extract_text_from_docx, encode_image_to_base64, extract_text_from_pdf

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def extract_metadata(file_path):
    _, ext = os.path.splitext(file_path)
    
    system_prompt = """
    You are an expert legal document analyzer. Extract the following metadata from the provided document.
    Return ONLY a valid JSON object with the exact following keys. If a value is not found, use null.
    
    CRITICAL RULES FOR EXTRACTION:
    1. Agreement Value: This refers STRICTLY to the regular MONTHLY rent amount. Do NOT extract the security deposit or advance rent amount.
    2. Dates: Extract dates EXACTLY as written in the text. For "Agreement Start Date", use the date the lease term actually commences (e.g., if it says "commencing from 1st April 2010", output "2010-04-01"). Do not hallucinate days. If the "Agreement End Date" is explicitly written, extract that exact date. ONLY perform date math (subtracting one day) if a duration is given but the end date is missing. All dates must be YYYY-MM-DD.
    3. Renewal Notice: Convert any notice period given in months into the equivalent number of days by multiplying by 30 (e.g., "one month" = 30, "two months" = 60). Output strictly as an integer.
    4. Names: Extract names CHARACTER-FOR-CHARACTER exactly as they appear in the text. DO NOT autocorrect spelling or assume common names (e.g., if it says 'Kian', do not change to 'Kumar'). Remove honorifics like "Sri", "Shri", "Mr.".
    
    {
        "Agreement Value": "value or null",
        "Agreement Start Date": "YYYY-MM-DD or null",
        "Agreement End Date": "YYYY-MM-DD or null",
        "Renewal Notice (Days)": "integer or null",
        "Party One": "name or null",
        "Party Two": "name or null"
    }
    Do not include markdown blocks like ```json or any other text.
    """

    messages = [{"role": "system", "content": system_prompt}]

    if ext.lower() == '.docx':
        text_content = extract_text_from_docx(file_path)
        messages.append({"role": "user", "content": f"Document text:\n{text_content}"})
        
    elif ext.lower() == '.pdf':
        text_content = extract_text_from_pdf(file_path)
        messages.append({"role": "user", "content": f"Document text:\n{text_content}"})
        
    elif ext.lower() == '.png':
        base64_img = encode_image_to_base64(file_path)
        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": "Extract metadata from this document image."},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_img}"}}
            ]
        })
    else:
        raise ValueError(f"Unsupported file format: {ext}")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    
    payload = {
        "model":"openai/gpt-4o-mini",
        "messages": messages,
        "temperature": 0.0 
    }

    response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
    
    
    if response.status_code != 200:
        print(f"\n--- API ERROR ---")
        print(f"Status Code: {response.status_code}")
        print(f"Message: {response.text}\n")
        return {"error": f"API Failed with status {response.status_code}"}

    response_json = response.json()
    
    if 'choices' not in response_json:
        print(f"\n--- UNEXPECTED JSON ---")
        print(response_json)
        return {"error": "Missing 'choices' in response"}

    result_text = response_json['choices'][0]['message']['content']
    
    try:
        return json.loads(result_text)
    except json.JSONDecodeError:
        return {"error": "Failed to parse JSON", "raw_output": result_text}