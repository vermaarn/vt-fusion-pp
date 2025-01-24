from sentence_transformers import SentenceTransformer
import torch
import clip
from PIL import Image
import numpy as np
import pandas as pd
from io import BytesIO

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

def load_and_preprocess_image(image_path):
    local_image_path = image_path.replace(".svg", '.png')
    local_image_path = "/Users/arnav/Desktop/vt-fusion/analysis/data_processing/images/" + local_image_path
    # response = requests.get(image_path)
    # image = Image.open(BytesIO(response.content))
    image = Image.open(local_image_path)
    return image

df = create_item_df()


# questions = df['question'].to_list()
# model = SentenceTransformer("all-mpnet-base-v2")
# question_embeddings = model.encode(questions)
# print(question_embeddings.shape)
# torch.save(question_embeddings, "./embeddings_pt/question_embeddings.pt")

# image_paths = df['image_file'].to_list()
# images = [load_and_preprocess_image(image_path) for image_path in image_paths]
# model = SentenceTransformer("clip-ViT-L-14")
# image_embeddings = model.encode(images)
# print(image_embeddings.shape)
# torch.save(image_embeddings, "./embeddings_pt/image_embeddings.pt")


# question_embeddings = torch.load("./embeddings_pt/question_embeddings.pt", weights_only=False) 
# image_embeddings = torch.load("./embeddings_pt/image_embeddings.pt", weights_only=False) 

# combined_embeddings = np.concatenate([question_embeddings, image_embeddings], axis=1)
# print(f"Combined Embeddings Shape (Concatenation): {combined_embeddings.shape}")
# torch.save(combined_embeddings, "./embeddings_pt/combined_embeddings.pt")