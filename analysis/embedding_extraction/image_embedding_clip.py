import torch
import clip
from PIL import Image
import numpy as np
import pandas as pd
import requests
from io import BytesIO

from transformers import CLIPProcessor, CLIPModel
device = "cuda" if torch.cuda.is_available() else "cpu"
torch_dtype = torch.float16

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

# metadata = pd.read_csv("/Users/arnav/Desktop/early-cave-sketching/analysis/sketch_metadata.csv")
metadata = create_item_df()

# for backbone in ['RN50', 'RN50x4', 'RN50x16', 'RN50x64', 'RN101', 'ViT-B/32', 'ViT-B/16', 'ViT-L/14', 'ViT-L/14@336px']:
backbone = 'ViT-L/14'
model, preprocess = clip.load(backbone, device=device)

def load_and_preprocess_image(image_path):
    print(image_path)
    local_image_path = image_path.replace(".svg", '.png')
    local_image_path = "/Users/arnav/Desktop/vt-fusion/analysis/data_processing/images/" + local_image_path
    # response = requests.get(image_path)
    # image = Image.open(BytesIO(response.content))
    image = Image.open(local_image_path)
    return preprocess(image).unsqueeze(0).to(device)

image_paths = metadata['image_file'].to_numpy()
images = [load_and_preprocess_image(path) for path in image_paths]

def extract_image_embedding(image):
    with torch.no_grad():
        image_features = model.encode_image(image)
    return image_features / image_features.norm(dim=-1, keepdim=True)

embeddings = torch.cat([extract_image_embedding(img) for img in images], dim=0)
backbone_formatted = backbone.replace("/", '_')
torch.save(embeddings, f'./embeddings_pt/clip_{backbone_formatted}_embeddings.pt')

print("Embedding shape:", embeddings.shape)