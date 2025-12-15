import time
import os
import csv
from datetime import datetime
from config import *
from machine_lib import login


def get_comparison_data(s, alpha_id):
    url = f"https://api.worldquantbrain.com/competitions/IQC2025S3/alphas/{alpha_id}/before-and-after-performance"

    while True:
        res = s.get(url, headers={"priority": "u=1, i"})
        headers = res.headers
        sleep_time = float(headers.get('Retry-After', 0))

        if sleep_time > 0:
            print(f"Alpha {alpha_id} GET Status {res.status_code}. Waiting... {sleep_time}.")
            time.sleep(float(sleep_time))
        else:
            comparison_data = res.json()
            return comparison_data['score']


def process_alpha_ids(s, submitable_alpha_file, score_file):
    existing_ids = set()
    if os.path.exists(score_file):
        with open(score_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_ids.add(row['id'])

    # Process new alpha IDs
    with open(submitable_alpha_file, 'r') as input_file, \
            open(score_file, 'a', newline='') as output_file:

        reader = csv.DictReader(input_file)
        fieldnames = ['id', 'before', 'after', 'updatetime']
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)

        if output_file.tell() == 0:
            writer.writeheader()

        for row in reader:
            alpha_id = row['id']
            if alpha_id not in existing_ids:
                try:
                    print(f"Processing alpha ID: {alpha_id}")
                    scores = get_comparison_data(s, alpha_id)
                    writer.writerow({
                        'id': alpha_id,
                        'before': scores['before'],
                        'after': scores['after'],
                        'updatetime': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                    print(f"Saved scores for {alpha_id}")
                except Exception as e:
                    print(f"Error processing {alpha_id}: {str(e)}")


if __name__ == '__main__':
    submitable_alpha_file = os.path.join(RECORDS_PATH, 'submitable_alpha_not_rep.csv')
    score_file = os.path.join(RECORDS_PATH, 'score_of_iqc_1.csv')

    s = login()
    process_alpha_ids(s, submitable_alpha_file, score_file)
