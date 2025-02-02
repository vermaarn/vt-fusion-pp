import requests
import pandas as pd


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

for i, row in create_item_df().iterrows():
    image_url = row['image_link']
    image_file = row['image_file']
    output_folder = "/Users/arnav/Desktop/vt-fusion/data/item_images/"

    img_data = requests.get(image_url).content
    with open(output_folder + image_file, 'wb') as handler:
        handler.write(img_data)

