import altair as alt
import pandas as pd
import json

def read_json_file(file_path):
    try:
        with open(file_path, 'r') as file:
            data = json.load(file)
            return data
    except FileNotFoundError:
        return f"Error: File not found at path: {file_path}"
    except json.JSONDecodeError:
        return f"Error: Invalid JSON format in file: {file_path}"
    except Exception as e:
        return f"An unexpected error occurred: {e}"
    
base_path = "/Users/arnav/Desktop/vt-fusion/utils/vlat_materials/source_materials/"
item = "item1"
data = read_json_file(base_path + f"{item}_vega.json")
alt.Chart.from_dict(data).save(base_path + f"{item}.png")