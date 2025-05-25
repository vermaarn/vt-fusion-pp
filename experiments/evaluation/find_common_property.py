prompt = f"""
You are given a multiple-choice item on a data visualization task, which consists of six parts:
    part 1. the question
    part 2. options
    part 3. the correct answer
    part 4. R code that generated the dataset and the visualization
    part 5. Realized dataset from the R code (no more randomness)
    part 6. Visualization task description
Here are the first three parts: {question} {options} {correct_answer}
Here is the visualization task (part 4): {vis_task}
Here is the dataset: {dataset}
I want you to 
"""