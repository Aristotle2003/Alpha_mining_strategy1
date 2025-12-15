import csv
import datetime
import os
import time
import pandas as pd
from config import RECORDS_PATH
from machine_lib import login

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 1000)
pd.set_option('display.max_colwidth', 100)


def submit_alpha(s, alpha_id):
    submit_url = f"https://api.worldquantbrain.com/alphas/{alpha_id}/submit"
    attempts = 0
    while attempts < 5:
        attempts += 1
        print(f"Attempt {attempts} to submit {alpha_id}.")
        # 第一轮提交
        while True:
            res = s.post(submit_url)
            if res.status_code == 201:
                print(f"Alpha {alpha_id} POST Status 201. Start submitting...")
                break
            elif res.status_code == 400:
                print(f"Alpha {alpha_id} POST Status {res.status_code}.")
                print(f"Alpha {alpha_id} Already POST.")
                print(res.content)
                break
            elif res.status_code == 403:
                print(f"Alpha {alpha_id} POST Status {res.status_code}.")
                print(pd.DataFrame(res.json()["is"]["checks"])[['name', 'value', 'result']])
                return res.status_code
            else:
                print(f"Alpha {alpha_id} POST Status {res.status_code}.")
                print(res.content)
                time.sleep(3)
        # 第二轮提交
        count = 0
        s_t = datetime.datetime.now()
        while True:
            res = s.get(submit_url)
            if res.status_code == 200:
                retry = res.headers.get('Retry-After', 0)
                if retry:
                    count += 1
                    time.sleep(float(retry))
                    if count % 75 == 0:
                        print(f"Alpha {alpha_id} GET Status 200. Waiting... {datetime.datetime.now() - s_t}.")
                else:
                    print(f"Alpha {alpha_id} was submitted successfully.")
                    return res.status_code
            elif res.status_code == 403:
                print(f"Alpha {alpha_id} GET Status {res.status_code}.")
                print(f"Alpha {alpha_id} submit failed. Need Improvement.")
                print(pd.DataFrame(res.json()["is"]["checks"])[['name', 'value', 'result']])
                return res.status_code
            elif res.status_code == 404:
                print(f"Alpha {alpha_id} GET Status {res.status_code}.")
                print(f"Alpha {alpha_id} submit failed. Time Out.")
                break
            else:
                print(f"Alpha {alpha_id} GET Status {res.status_code}.")
                print(f"Alpha {alpha_id} submit failed. Time Out.")
                print(res.headers)
                print(res.content)
                break
    return 404


if __name__ == '__main__':
    s = login()

    failed_alphas = set()

    # Path to CSV file with alpha IDs to submit
    submitable_alpha_file = os.path.join(RECORDS_PATH, '1.csv')

    failed_alphas_file = os.path.join(RECORDS_PATH, 'failed_alphas.csv')

    with open(failed_alphas_file) as f:
        reader = csv.DictReader(f)
        for row in reader:
            failed_alphas.add(row['id'])  # Add each ID to the set

    # Read the CSV file and get the list of alpha IDs in order
    df = pd.read_csv(submitable_alpha_file)

    # Get the list of alpha IDs in the order they appear in the CSV
    id_list = df['id'].tolist()

    print(f"Found {len(id_list)} alphas to submit. Will attempt to submit in order until one succeeds.")
    print("Alpha IDs to try:", id_list)

    successful_submission = False

    for alpha_id in id_list:
        print(f"\nAttempting to submit alpha with ID: {alpha_id}")
        if alpha_id not in failed_alphas:
            status_code = submit_alpha(s, alpha_id)

            if status_code == 200:
                print(f"Successfully submitted alpha {alpha_id}. Stopping the submission process.")
                successful_submission = True

                break
            elif status_code == 403:
                print(f"Alpha {alpha_id} failed checks. Moving to next alpha.")

            else:
                print(f"Failed to submit alpha {alpha_id} with status code {status_code}. Moving to next alpha.")

    if not successful_submission:
        print("\nAttempted all alphas in the list but none were successfully submitted.")
    else:
        print("\nSubmission process completed successfully with one alpha submitted.")