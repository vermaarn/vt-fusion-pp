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
    print(image_path)
    local_image_path = image_path.replace(".svg", '.png')
    local_image_path = "/Users/arnav/Desktop/vt-fusion/analysis/data_processing/images/" + local_image_path
    # response = requests.get(image_path)
    # image = Image.open(BytesIO(response.content))
    image = Image.open(local_image_path)
    return image

df = create_item_df()
model = SentenceTransformer("all-mpnet-base-v2")

questions = df['question'].to_list()
question_embeddings = model.encode(questions)
torch.save(question_embeddings, "./embeddings_pt/question_embeddings.pt")

    # image = load_and_preprocess_image(row['image_file'])
    # text =

# 

# # The sentences to encode
# sentences = [
#     "The weather is lovely today.",
#     "It's so sunny outside!",
#     "He drove to the stadium.",
# ]

# # 2. Calculate embeddings by calling model.encode()
# embeddings = model.encode(sentences)


# model = SentenceTransformer("clip-ViT-L-14")
