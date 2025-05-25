import os
from openai import OpenAI
from typing import List, Dict, Any
import base64
from pathlib import Path
import pandas as pd
import time
from dotenv import load_dotenv
import numpy as np

rng = np.random.default_rng()

load_dotenv(dotenv_path="./.env")

class GPT4VWrapper:
    def __init__(self, api_key: str):
        """Initialize the GPT-4V wrapper with OpenAI API key."""
        self.client = OpenAI(api_key=api_key)
    
    def encode_image(self, image_path: str) -> str:
        """Encode image to base64 string."""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def create_image_message(self, image_url) -> Dict[str, Any]:
        """Create a message containing an image."""
        return {
            "type": "input_image",
            "image_url": image_url
        }
    
    def create_text_message(self, text: str) -> Dict[str, Any]:
        """Create a message containing text."""
        return {"type": "input_text", "text": text}
    
    def analyze_images_and_questions(
        self,
        image_url,
        prompt: str,
    ) -> str:
        """Send images and questions to GPT-4V for analysis."""

        messages = [
            {
                "role": "user",
                "content": [
                    self.create_text_message(prompt),
                ]
            }
        ]

        image_url = self.create_image_message(image_url)
        messages[0]['content'].append(image_url)

        # text_message = self.create_text_message(f"Question about image: {question}")
        # messages[0]['content'].append(text_message)
        
        response = self.client.responses.create(
            model="gpt-4o",
            # model="o3-2025-04-16",
            input=messages,
        )
        
        return response.output_text

class ImageQuestionComparator:
    def __init__(self, api_key: str):
        """Initialize the comparator with GPT-4V wrapper."""
        self.gpt4v = GPT4VWrapper(api_key)
    
    def extract_item_features(
        self,
        image_url: str,
        question: str,
        prompt: str
    ) -> List[str]:
        """Compare images based on specific questions to find differences."""
        
        response = self.gpt4v.analyze_images_and_questions(
            image_url=image_url,
            prompt=prompt
        )
        
        # Extract and format the differences
        differences = response #.split('\n')
        # differences = [diff.strip() for diff in differences if diff.strip()]
        
        return differences  # Ensure we return exactly 10 differences
    

def create_prompt(item):
    chart_type = item['chart_type']

    chart_sentence = f"Analyze the data visualization of the {chart_type.lower()} chart provided and extract the complete underlying dataset used to create it. "

    data_table_prompt = """Your task is to reconstruct the data table in **JSON list format**.

    Each object in the list should represent one data point (e.g., one row in the table). Keys should correspond to the x-variable, y-variable, and color/grouping/series. Include any additional relevant variables visible in the visualization.

    **For each variable, infer the appropriate data type (e.g., string, number, boolean) and represent it accurately in the JSON.** If a value is clearly missing or ambiguous in the visualization, represent it as `null`.

    Format your output like this:
    ```json
    [
        { "month": "Dec", "value": 99, "country": "Canada" },
        { "month": "Jan", "value": 110, "country": "Canada" },
        { "month": "Feb", "value": 75, "country": "United States" }
    ]
    """

    return chart_sentence + data_table_prompt



def main():
    # Get API key from environment variable
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Please set the OPENAI_API_KEY environment variable")
    
    # Initialize the comparator
    comparator = ImageQuestionComparator(api_key)
    responses = pd.read_csv("/Users/arnav/Desktop/vt-fusion/analysis/responses.csv", low_memory=False)
    items = responses.drop_duplicates(subset=['image_file']).reset_index(drop=True)
    prop_path = "./properties/data_table"

    item_features = []
    for i, item in items.iterrows():
        print(i)
        question = item['question']
        image_link = item['image_link'].replace('.svg', '.png')
        data_table_prompt = create_prompt(item)

        try:
            differences = comparator.extract_item_features(
                image_url=image_link,
                question=question,
                prompt=data_table_prompt
            )

            diff_object = {
                'prompt': data_table_prompt,
                'image_paths': image_link,
                'question': question,
                'response': differences
            }

            item_features.append(diff_object)

            timestamp = int(time.time())

            

            with open(f"{prop_path}/item_{i}.txt", "w") as file:
                for key, value in diff_object.items():
                    file.write(f"{key}: {value}\n")

            with open(f"{prop_path}/{timestamp}_response.txt", "w") as file:
                for key, value in diff_object.items():
                    if key == "response":
                        file.write(f"{value}")
            
        except Exception as e:
            print(f"Error: {str(e)}")

        print("test grammar")
        time.sleep(1)

    pd.DataFrame(item_features).to_csv(f"{prop_path}/item_features.csv")

if __name__ == "__main__":
    main() 