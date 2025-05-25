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

# load_dotenv(dotenv_path="./.env")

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
        image_urls,
        questions,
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

        vocab_list = ['first', 'second', 'third', 'fourth','fifth', 'sixth', 'seventh', 'eighth']
        for q, url, vocab_num in zip(questions, image_urls, vocab_list):
            image_url = self.create_image_message(url)
            messages[0]['content'].append(image_url)

            text_message = self.create_text_message(f"Question about {vocab_num} image: {q}")
            messages[0]['content'].append(text_message)

        
        response = self.client.responses.create(
            model="gpt-4o",
            input=messages,
        )
        print(response)
        
        return response.output_text

class ImageQuestionComparator:
    def __init__(self, api_key: str):
        """Initialize the comparator with GPT-4V wrapper."""
        self.gpt4v = GPT4VWrapper(api_key)
    
    def compare_images_and_questions(
        self,
        image_urls: List[str],
        questions: List[str],
        prompt: str
    ) -> List[str]:
        """Compare images based on specific questions to find differences."""
        
        # Get analysis from GPT-4V
        response = self.gpt4v.analyze_images_and_questions(
            image_urls=image_urls,
            questions=questions,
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
    items = items.drop_duplicates(subset=['image_file'])

    num_samples = 8
    num_images = "eight"

    row_idx_samples = rng.choice(range(0, len(items)), size=num_samples, replace=False)
    rows = items.iloc[row_idx_samples]

    prompt = """ 
    You are a cognitive scientist. Your goal is to derive a *minimal visual grammar* used by humans to answer multiple-choice questions about charts.

    You are given 8 data visualizations (e.g., bar and pie charts) with their corresponding multiple-choice questions and answers.

    TASK:
    - Look for **visual patterns** that consistently appear across these charts.
    - Focus on **structural**, **perceptual**, or **semantic** patterns that likely help humans answer correctly.
    - Avoid listing unique details; extract **only the common grammar rules** that explain reasoning.
    - Express your answer as a set of 3-6 grammar rules, either in symbolic or natural language form.

    Respond in this format:

    [VISUAL GRAMMAR RULES]
    1. ...
    2. ...
    3. ...

    (Optional) Add any hypotheses about why these patterns help humans answer correctly.
    """

    # common_path = "./common_properties/grammars"
    # common_path = "./common_properties/scene_graph"
    common_path = "./common_properties/grammar_rules"

    difference_objects = []
    for _ in range(50):
        questions = rows['question'].to_list()
        image_links = rows['image_link'].to_list()
        image_paths = []
        for img_link in image_links:
            img = img_link
            if img.endswith('.svg'):
                img = img.replace('.svg', '.png')
            image_paths.append(img)
        try:
            differences = comparator.compare_images_and_questions(
                image_urls=image_paths,
                questions=questions,
                prompt=prompt
            )

            print(differences)
            diff_object = {
                'prompt': prompt,
                'image_paths': image_paths,
                'questions': questions,
                'response': differences
            }

            difference_objects.append(diff_object)
            timestamp = int(time.time())

            with open(f"{common_path}/{timestamp}.txt", "w") as file:
                for key, value in diff_object.items():
                    file.write(f"{key}: {value}\n")

            with open(f"{common_path}/{timestamp}_response.txt", "w") as file:
                for key, value in diff_object.items():
                    if key == "response":
                        file.write(f"{value}")
                
        except Exception as e:
            print(f"Error: {str(e)}")

        time.sleep(1)

    pd.DataFrame(difference_objects).to_csv(f"{common_path}/difference_objects.csv")

if __name__ == "__main__":
    main() 