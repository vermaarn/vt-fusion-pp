import pandas as pd

parition_length = 56
def process_dataframe(data):
    df = []
    for participant in data:
        session = participant['parsed_params']['SESSION_ID']

        for qi in range(1, parition_length+1):
            item = participant['order'][f'order{qi}']

            if qi != 0:
                test_type = item['test_type'].split("_")[1]
                image_file = item['image_file']
                if test_type == 'calvi':
                    if image_file[0] == "T":
                        test_type = "calvi-trick"
                    else:
                        test_type = "calvi-standard"
                row = {
                    'question': item['question'],
                    'answer': item['answer'],
                    'image_file': image_file,
                    'test_type': test_type,
                    'image_link': item['image_link'],
                    'correct_answer': item['correct_answer'],
                    'chart_type': item['chart_type'],
                    'participant_id': session,
                    'time_spent': (item['timestamp_end'] - item['timestamp_start']) / 1000,
                    # 'is_correct': int(item['answer'] == item['correct_answer'])
                    
                }
                df.append(row)
            else:
                test_type = 'practice'
                image_file = item['image_link'].split("/")[-1]
                correct_answer = 2.22
                chart_type = "practice_pie"

    
    return pd.DataFrame(df)


def process_vt_fusion(data):
    df = process_dataframe(data)
    df['question_image'] = df['question'] + " + " + df['image_file']

    ## reformate correct answers
    orig_questions = []
    for test in ['ggr-mc', 'wainer', 'calvi-trick', 'calvi-standard', 'brbf', 'vlat']:
        questions = pd.read_csv(f'https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/{test}/questions.csv')
        questions = questions.rename(columns={
            'task_category': 'task_type'
        })
        questions['question_image'] = questions['question'] + " + " + questions['image_file']
        questions = questions[['question_image', 'correct_answer', 'task_type']]
        orig_questions.append(questions)
        
    orig_questions = pd.concat(orig_questions)
    df = df.rename(columns={
        'correct_answer': 'raw_correct_answer',
    })
    df = pd.merge(df, orig_questions, on="question_image")
    df['is_correct'] = df.apply(lambda item : int(item['answer'] == item['correct_answer']), axis=1)
    return df
    # df['correct_answer'] = df['correct_answer'].astype(str).replace({
    #     "TRUE": "True",
    #     "FALSE": "False"
    # })
    # def check_correct_answer(r):
    #     if r['answer'] == "More in the spring" and r['correct_answer'] == "Spring":
    #         r['correct_answer'] = 'More in the spring'
    #     return r
    # df = df.apply(check_correct_answer, axis=1)

    