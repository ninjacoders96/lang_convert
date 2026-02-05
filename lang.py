import pandas as pd
import GoogleTranslator
import time
import os
from multiprocessing import Pool, cpu_count

INPUT_FILE = "output.xlsx"
OUTPUT_FOLDER = "outputxlsx"
BATCH_SIZE = 100000

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

translator = GoogleTranslator(source="en", target="es")

def translate_row(args):
    row_number, text = args
    for attempt in range(3):
        try:
            result = translator.translate(text)
            print(f"Row {row_number} done")
            return result
        except:
            time.sleep(1)
    print(f"Row {row_number} ERROR")
    return "error"


def main():
    df = pd.read_excel(INPUT_FILE)
    total_rows = len(df)

    file_no = 1
    workers = cpu_count()  # use all cores
    print(f"Using {workers} CPU cores for fast translation")

    for start in range(0, total_rows, BATCH_SIZE):

        end = min(start + BATCH_SIZE, total_rows)
        print(f"\nProcessing file {file_no}: rows {start} → {end}")

        df_batch = df.iloc[start:end].copy()

        input_data = [(start + i + 1, text) for i, text in enumerate(df_batch["desc"])]

        with Pool(workers) as p:
            results = p.map(translate_row, input_data)

        df_batch["spanish"] = results

        output_file = f"{OUTPUT_FOLDER}/translated_{file_no}.xlsx"
        df_batch.to_excel(output_file, index=False)

        print(f"✔ File saved: {output_file}")
        file_no += 1
        time.sleep(0.3)

    print("\n🔥 All files completed FAST!")

if __name__ == "__main__":
    main()