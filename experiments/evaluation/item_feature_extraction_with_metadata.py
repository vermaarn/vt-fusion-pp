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
        question,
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
        
        # Get analysis from GPT-4V
        response = self.gpt4v.analyze_images_and_questions(
            image_url=image_url,
            question=question,
            prompt=prompt
        )
        
        # Extract and format the differences
        differences = response #.split('\n')
        # differences = [diff.strip() for diff in differences if diff.strip()]
        
        return differences  # Ensure we return exactly 10 differences

def main():
    # Get API key from environment variable
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Please set the OPENAI_API_KEY environment variable")
    
    # Initialize the comparator
    comparator = ImageQuestionComparator(api_key)
    responses = pd.read_csv("/Users/arnav/Desktop/vt-fusion/analysis/responses.csv", low_memory=False)
    items = responses.drop_duplicates(subset=['item_id']).reset_index(drop=True)

    task_type_dict = {
        "value identification": "items where participants need to retrieve an individual value appearing in a plot",
        "arithmetic computation": "items where participants are expected to perform arithmetic operations over multiple values displayed in the plot",
        "statistical inference": "items where participants are required to estimate latent parameters based on the values shown (e.g., judge the strength of trends or presence of clusters)"
    }

    def get_choices_from_row(row):
        choices = []
        for i in range(1, 11):
            mc_col = f"mc{i}"
            if mc_col in row.columns and not pd.isna(mc_col):
                choices.append(row[mc_col])
        return ', '.join(choices)
    
    item_features = []
    for i, item in items.iterrows():
        print(i)
        question = item['question']
        image_link = item['image_link'].replace('.svg', '.png')
        task_type = item['task_type_merged']
        task_description = task_type_dict[task_type]
        choices_string = get_choices_from_row(item)
        chart_type = item['chart_type']
        data_table = pd.read_csv(item['image_file'])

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

            with open(f"./properties/vega_grammar/item_{i}.txt", "w") as file:
                for key, value in diff_object.items():
                    file.write(f"{key}: {value}\n")

            with open(f"./properties/vega_grammar/{timestamp}_response.txt", "w") as file:
                for key, value in diff_object.items():
                    if key == "response":
                        file.write(f"{value}")
            
        except Exception as e:
            print(f"Error: {str(e)}")

        print("test grammar")
        time.sleep(1)

    pd.DataFrame(item_features).to_csv("./properties/vega_grammar/item_features.csv")

if __name__ == "__main__":
    main() 