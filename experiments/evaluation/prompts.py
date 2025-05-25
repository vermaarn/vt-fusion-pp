# high level prompts

num_images = 0
high_level_prompt = f"""
You are a data visualization researcher conducting computer science research.
I will provide you with {num_images} images and specific questions about each image.
Your task is to analyze all the images and their questions to identify 10 specific similarities or differences between them.
The differences can be in terms of:
- How the images answer their respective questions differently
- Visual elements that contribute to these different answers
- Any contradictions or complementary information between the images

Please list exactly 10 features, being as specific as possible.
Format each item as a clear, concise statement.
For example, the number of variables encoded in each data visualization (e.g. 2, 3, 4, 5, 6, 7, 8, 9).
"""

grammar_prompt = f"""
You are a data visualization researcher conducting computer science research.
I will provide you with {num_images} data visualizations and associated questions.
Your task is to analyze these visualizations as a set, with the goal of deriving a high-level *grammar of graphics* that explains how these visualizations are constructed.

Instead of focusing only on individual images, examine the group as a whole and extract the visual rules, components, and design choices that are consistently used or meaningfully varied across them.

Please identify exactly 10 core principles, features, or patterns that form the foundation of this visual grammar.
These can include (but are not limited to):
- Types of visual encodings used (e.g., position, color, size, shape)
- Structural elements (e.g., axes, legends, faceting, layering)
- Mapping of data types to marks
- Repetition or variation in layout or framing
- Techniques used to emphasize or contrast information
- Relationships between visual elements and the questions they are answering

For each of the 10 features you identify, clearly define the variable and then provide the specific value for that variable for each of the {num_images} images.
Present your answer in the following format:

Feature 1: [Name of feature]
Description: [Concise explanation of what the feature captures]
Image 1: [Value]
Image 2: [Value]
...
Image {num_images}: [Value]

Be precise, consistent, and concise. Each feature should contribute to a generalized understanding of how these visualizations are built and interpreted.
"""

prompt = f"""
You are a data visualization researcher analyzing visual representations using scene-graph semantics, similar to methods in computer vision.

I will provide you with {num_images} data visualizations and their associated questions.

Your task is to describe each image at the **scene-graph level**, identifying:
- **Objects**: Visual elements or components in the image (e.g., bars, axes, lines, dots, legends, titles, labels).
- **Attributes**: Properties of each object (e.g., color, position, size, orientation, encoding type, scale).
- **Relationships**: Spatial or semantic relations between objects (e.g., “bar to the left of axis,” “label describes legend,” “dot encodes income via size”).

For each image, produce a structured list of:
1. Objects and their attributes
2. Relationships between the objects

Use the following format for each image:

### Image X
**Objects & Attributes:**
- Object 1: [Type] with [attribute=value, ...]
- Object 2: [Type] with [attribute=value, ...]
...

**Relationships:**
- Object A is [relation] to Object B
- Object C [describes|encodes|aligns with|overlaps] Object D
...

Be as specific as possible. Include both low-level spatial relations and high-level semantic mappings. Your goal is to create a structured representation that could be used to reconstruct the image or interpret it algorithmically.
"""

prompt = f"""
You are a data visualization researcher analyzing visual representations using scene-graph semantics, similar to methods in computer vision.

I will provide you with {num_images} data visualizations and their associated questions.

Your task is to describe each image at the **scene-graph level**, identifying:
- **Objects**: Visual elements or components in the image (e.g., bars, axes, lines, dots, legends, titles, labels).
- **Attributes**: Properties of each object (e.g., color, position, size, orientation, encoding type, scale).
- **Relationships**: Spatial or semantic relations between objects (e.g., “bar to the left of axis,” “label describes legend,” “dot encodes income via size”).

For each image, produce a structured list of:
1. Objects and their attributes
2. Relationships between the objects

Use the following format for each image:

### Image X
**Objects & Attributes:**
- Object 1: [Type] with [attribute=value, ...]
- Object 2: [Type] with [attribute=value, ...]
...

**Relationships:**
- Object A is [relation] to Object B
- Object C [describes|encodes|aligns with|overlaps] Object D
...

After analyzing all images, include a final section summarizing the **commonalities across all {num_images} images**:

### Common Elements Across All Images
**Shared Objects:**
- Object types that appear in most or all images (e.g., axes, bars, legends)

**Shared Attributes:**
- Common attribute values or ranges across objects (e.g., consistent color coding, use of x-axis for time)

**Shared Relationships:**
- Frequently observed relationships between objects (e.g., “label describes bar,” “axis encodes time,” “dots are positioned above x-axis”)

Be as specific as possible. Include both low-level spatial relations and high-level semantic mappings. Your goal is to create a structured representation that could be used to reconstruct the image or interpret it algorithmically.
"""

prompt = f"""
You are a data visualization researcher analyzing visual representations using scene-graph semantics, similar to methods in computer vision.

I will provide you with {num_images} data visualizations and their associated questions.

Your task is to describe each image at the **scene-graph level**, identifying:
- **Objects**: Visual elements or components in the image (e.g., bars, axes, lines, dots, legends, titles, labels).
- **Attributes**: Properties of each object (e.g., color, position, size, orientation, encoding type, scale).
- **Relationships**: Spatial or semantic relations between objects (e.g., “bar to the left of axis,” “label describes legend,” “dot encodes income via size”).

For each image, produce a structured list of:
1. Objects and their attributes
2. Relationships between the objects

Use the following format for each image:

### Image X
**Objects & Attributes:**
- Object 1: [Type] with [attribute=value, ...]
- Object 2: [Type] with [attribute=value, ...]
...

**Relationships:**
- Object A is [relation] to Object B
- Object C [describes|encodes|aligns with|overlaps] Object D
...

After analyzing all images, include a final section summarizing the **commonalities across all {num_images} images**:

### Common Elements Across All Images
Identify at least 10 commonly occurring elements, grouped by type. For example:

**Shared Objects:**
- Axes (X and Y)
- Bars (in bar/column charts)
- Lines (in line charts or trend indicators)
- Dots/Points (in scatter or dot plots)
- Legends (for encoding mappings)
- Titles and subtitles
- Labels (axis labels, tick labels, data point labels)
- Grids or tick marks
- Color encodings (e.g., categorical color for groups)
- Reference lines (e.g., zero lines, thresholds)

**Shared Attributes:**
- Position used to encode quantitative values (e.g., x-position for time)
- Color used to distinguish categories
- Size used to encode magnitude (e.g., bubble size)
- Orientation (horizontal vs. vertical layout)
- Scale types (linear, logarithmic)
- Consistent use of left-to-right or bottom-to-top mapping

**Shared Relationships:**
- Bars aligned to axis baselines
- Labels describe axes or bars
- Dots plotted above or along gridlines
- Legend explains color or shape encoding
- Title contextualizes entire chart
- Axis encodes time or quantity
- Bars are grouped by category or stacked
- Lines connect sequential data points
- Labels positioned adjacent to data marks
- Tick marks correspond to numeric or categorical steps

Be as specific as possible. Include both low-level spatial relations and high-level semantic mappings. Your goal is to create a structured representation that could be used to reconstruct the image or interpret it algorithmically.
"""