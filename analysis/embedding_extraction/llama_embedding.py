from transformers import MllamaForConditionalGeneration, MllamaForCausalLM, AutoProcessor
from PIL import Image
import torch
import pandas as pd
import requests

model_id = "meta-llama/Llama-3.2-11B-Vision"

model = MllamaForConditionalGeneration.from_pretrained(
    model_id,
    torch_dtype=torch.bfloat16,
    device_map="auto",
)
processor = AutoProcessor.from_pretrained(model_id)


def create_item_df():
    tests = ['wainer', 'brbf', 'ggr-mc', 'vlat', 'calvi']
    item_df = []
    for test in tests:
        idf = pd.read_csv(f'https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/{test}/questions.csv')
        idf['test_type'] = test
        item_df.append(idf)

    item_df = pd.concat(item_df)
    item_df['question_image'] = item_df['question'] + " + " + item_df['image_file']
    return item_df

def load_and_preprocess_image(image_path):
    image = Image.open(requests.get(image_path, stream=True).raw)
    return image

df = create_item_df()

for i, row in df.iterrows():
    image = load_and_preprocess_image(row['image_link'])
    image_inputs = processor(images=image, return_tensors="pt")

    text = "<|begin_of_text|>"  + row['question']
    text_inputs = processor(text=text, return_tensors="pt")

    image_text = "<|image|>" + text
    image_text_inputs = processor(text=text, return_tensors="pt")

    inputs = processor(images=image, text=image_text_inputs, return_tensors="pt", padding=True)

    # Extract embeddings
    with torch.no_grad():
        visual_outputs = model.vision_model(inputs["pixel_values"])
        visual_features = visual_outputs.last_hidden_state


    # Optional: Normalize embeddings
    # vision_embeddings = vision_embeddings / vision_embeddings.norm(dim=-1, keepdim=True)
    # text_embeddings = text_embeddings / text_embeddings.norm(dim=-1, keepdim=True)

    # print("Vision Embeddings:", vision_embeddings)
    # print("Text Embeddings:", text_embeddings)

    