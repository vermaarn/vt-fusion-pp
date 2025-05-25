import re
from pathlib import Path

# --- Configuration ---
rmd_file_path = "/Users/arnav/Desktop/vt-fusion/utils/calvi_materials/vis_construction.Rmd"  # Replace with your Rmd file path
output_dir = "/Users/arnav/Desktop/vt-fusion/utils/calvi_materials/r_code"            # Directory to save R scripts

# --- Setup code to prepend ---
setup_code = """# imports
library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)

# Parameters of Visualizations
map_asp_ratio <- 11/16
bar_asp_ratio <- 16/16
line_asp_ratio <- 10/16
scatter_asp_ratio <- 9/16
x_label_size <- 12
y_label_size <- 12
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
week_labels <- c("Mon","Tue","Wed","Thu","Fri","Sat","Sun")
"""

# --- Read Rmd File ---
with open(rmd_file_path, "r", encoding="utf-8") as file:
    lines = file.readlines()

# --- Parse Rmd Content ---
chunks = []
current_md = []
current_code = []
inside_code = False

for line in lines:
    if re.match(r"^```{r.*}", line.strip()):
        inside_code = True
        md_text = "\n".join(current_md).strip() if current_md else ""
        current_code = []
    elif line.strip() == "```" and inside_code:
        inside_code = False
        chunks.append({
            "markdown": md_text,
            "code": "\n".join(current_code).strip()
        })
        current_md = []
    elif inside_code:
        current_code.append(line.rstrip())
    else:
        current_md.append("# " + line.strip() if line.strip() else "#")

# --- Write to R Script Files ---
output_path = Path(output_dir)
output_path.mkdir(exist_ok=True)

for i, chunk in enumerate(chunks):
    if i < 3:
        continue
    script_filename = output_path / f"item_{i-2:02}.R"
    script_content = setup_code + "\n\n" + chunk["markdown"] + "\n\n" + chunk["code"]
    with open(script_filename, "w", encoding="utf-8") as f:
        f.write(script_content)

print(f"{len(chunks)} script files created with setup code in: {output_path.resolve()}")
