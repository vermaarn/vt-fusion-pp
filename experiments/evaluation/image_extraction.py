import os
import json
import pandas as pd
import requests
from pathlib import Path
from openai import OpenAI
from tqdm import tqdm
import base64
from typing import List, Dict, Any
import time

# Initialize OpenAI client
client = OpenAI()

def encode_image_to_base64(image_path: str) -> str:
    """Encode an image to base64 string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def extract_data_table_from_image(image_path: str) -> List[Dict[str, Any]]:
    """
    Extract data table from a visualization image using GPT-4V.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        List of dictionaries containing the extracted data
    """
    # Example prompt with sample data
    example_prompt = """
    Here's an example of a data visualization and its corresponding data table:
    
    Image: [Example visualization showing monthly prices]
    Extracted data table in JSON array format:
    [
      { "month": "January", "price": 48.5 },
      { "month": "February", "price": 50.2 },
      { "month": "March", "price": 48.0 },
      { "month": "April", "price": 59.7 },
      { "month": "May", "price": 61.3 },
      { "month": "June", "price": 59.0 },
      { "month": "July", "price": 46.3 },
      { "month": "August", "price": 45.1 },
      { "month": "September", "price": 44.5 },
      { "month": "October", "price": 42.8 },
      { "month": "November", "price": 41.0 },
      { "month": "December", "price": 36.5 }
    ]
    
    Please analyze the provided visualization image and extract the data table in the same JSON array format.
    Make sure to:
    1. Identify all data points accurately
    2. Maintain the correct data types (numbers as numbers, strings as strings)
    3. Use appropriate column names based on the visualization
    4. Return only the JSON array, no additional text
    """
    
    try:
        # Encode the image
        base64_image = encode_image_to_base64(image_path)
        
        # Call GPT-4V
        response = client.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": example_prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=1000
        )
        
        # Extract and parse the JSON response
        response_text = response.choices[0].message.content
        # Find the JSON array in the response
        start_idx = response_text.find('[')
        end_idx = response_text.rfind(']') + 1
        if start_idx == -1 or end_idx == 0:
            raise ValueError("No JSON array found in response")
        
        json_str = response_text[start_idx:end_idx]
        return json.loads(json_str)
    
    except Exception as e:
        print(f"Error processing image {image_path}: {str(e)}")
        return []

def process_batch(image_paths: List[str], output_dir: str) -> None:
    """
    Process a batch of images.
    
    Args:
        image_paths: List of image paths to process
        output_dir: Directory to save the JSONL files
    """
    for image_path in image_paths:
        try:
            if not os.path.exists(image_path):
                print(f"Image file not found: {image_path}")
                continue
            
            # Extract data table
            data_table = extract_data_table_from_image(image_path)
            
            # Save to JSONL file
            output_file = os.path.join(output_dir, f"{os.path.basename(image_path)}.jsonl")
            with open(output_file, 'w') as f:
                json.dump(data_table, f)
                
            # Add a small delay between API calls to respect rate limits
            time.sleep(1)
            
        except Exception as e:
            print(f"Error processing image {image_path}: {str(e)}")

def process_csv_in_batches(csv_path: str, output_dir: str, batch_size: int = 10) -> None:
    """
    Process the CSV file in batches.
    
    Args:
        csv_path: Path to the CSV file
        output_dir: Directory to save the JSONL files
        batch_size: Number of images to process in each batch
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Read CSV file
    df = pd.read_csv(csv_path, low_memory=False).head(5)
    
    # Get list of image paths
    image_paths = df['image_link'].replace('.svg', '.png').tolist()
    
    # Process in batches
    for i in tqdm(range(0, len(image_paths), batch_size), desc="Processing batches"):
        batch = image_paths[i:i + batch_size]
        process_batch(batch, output_dir)
        
        # Add a longer delay between batches to respect rate limits
        if i + batch_size < len(image_paths):
            time.sleep(5)

if __name__ == "__main__":
    # Configuration
    CSV_PATH = "/Users/arnav/Desktop/vt-fusion/analysis/responses.csv"
    OUTPUT_DIR = "extracted_data_tables"
    BATCH_SIZE = 10  # Process 10 images per batch
    
    # # Process the CSV file in batches
    process_csv_in_batches(CSV_PATH, OUTPUT_DIR, BATCH_SIZE)