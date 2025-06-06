import pandas as pd

# Load CSV files
csv_paths = [
    "/Users/arnav/Desktop/vt-fusion/utils/vlat_materials/generated_python/item1_table.csv",
    "/Users/arnav/Desktop/vt-fusion/utils/vlat_materials/generated_python/item6_table.csv",
    "/Users/arnav/Desktop/vt-fusion/utils/vlat_materials/generated_python/item10_table.csv",
    "/Users/arnav/Desktop/vt-fusion/utils/vlat_materials/generated_python/item19_table.csv"
]

# Load the prompt template from file
with open("/Users/arnav/Desktop/vt-fusion/utils/prompts/compare_data_table_prompt_with_space.txt", "r") as f:
    prompt_template = f.read()


data_tables = []
for i, path in enumerate(csv_paths):
    df = pd.read_csv(path)
    table_str = f"Data Table {i+1}:" + "\n" + df.to_csv(index=False)
    data_tables.append(table_str)

prompt_template

# Combine data tables into the prompt
full_prompt = prompt_template.format(tables="\n\n".join(data_tables))
