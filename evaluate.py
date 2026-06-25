import pandas as pd
import os
import re
import glob
import difflib
from extractor import extract_metadata

def normalize_text(text):
    """Replaces punctuation with spaces and removes extra spaces for fair comparison."""
    if pd.isna(text) or str(text).strip().lower() == "null":
        return "null"
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', ' ', text) 
    return " ".join(text.split())

def match_dates(true_date, pred_date):
    """Parses dates to compare their actual values, not just their strings."""
    if pd.isna(true_date) or str(true_date).strip().lower() == "null":
        return str(pred_date).strip().lower() == "null"
    try:
        d1 = pd.to_datetime(str(true_date).strip(), dayfirst=True)
        d2 = pd.to_datetime(str(pred_date).strip())
        return d1 == d2
    except:
        return normalize_text(true_date) == normalize_text(pred_date)

def match_text(true_text, pred_text):
    """Checks if text matches, allowing for minor typos (fuzzy matching)."""
    true_norm = normalize_text(true_text)
    pred_norm = normalize_text(pred_text)
    
    if true_norm == "null" and pred_norm == "null":
        return True
    if true_norm == "null" or pred_norm == "null":
        return False
    if true_norm in pred_norm or pred_norm in true_norm:
        return True
        

    similarity_ratio = difflib.SequenceMatcher(None, true_norm, pred_norm).ratio()
    return similarity_ratio > 0.80

def calculate_recall(ground_truth_csv, test_folder):
    df = pd.read_csv(ground_truth_csv)
    
    field_mapping = {
        "Agreement Value": "Aggrement Value",
        "Agreement Start Date": "Aggrement Start Date",
        "Agreement End Date": "Aggrement End Date",
        "Renewal Notice (Days)": "Renewal Notice (Days)",
        "Party One": "Party One",
        "Party Two": "Party Two"
    }
    
    metrics = {field: {"True": 0, "False": 0} for field in field_mapping.keys()}
    predictions = []

    for index, row in df.iterrows():
        base_name = str(row['File Name']).strip() 
        
        
        search_pattern = os.path.join(test_folder, f"{base_name}*")
        matching_files = glob.glob(search_pattern)
        
        if not matching_files:
            print(f"File not found for {base_name}, skipping...")
            continue
            
        file_path = matching_files[0]
        
            
        print(f"Processing {os.path.basename(file_path)}...")
        extracted_data = extract_metadata(file_path)
        
        pred_row = {"File Name": base_name}
        pred_row.update(extracted_data)
        predictions.append(pred_row)
        
        for correct_key, csv_key in field_mapping.items():
            true_val = row[csv_key]
            pred_val = extracted_data.get(correct_key, "null")
            
            if "Date" in correct_key:
                is_match = match_dates(true_val, pred_val)
            else:
                is_match = match_text(true_val, pred_val)
                
            if is_match:
                metrics[correct_key]["True"] += 1
            else:
                metrics[correct_key]["False"] += 1

    print("\n--- Evaluation Results ---")
    for field in field_mapping.keys():
        t = metrics[field]["True"]
        f = metrics[field]["False"]
        recall = t / (t + f) if (t + f) > 0 else 0
        print(f"{field} Recall: {recall:.2f}")

    pd.DataFrame(predictions).to_csv("predictions.csv", index=False)
    print("\nPredictions saved to predictions.csv")

if __name__ == "__main__":
    calculate_recall("data/test.csv", "data/test/")