import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def load_data(file_path, sheet_name):
    # Load the data with header=0 to get QIDs as columns
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=0)
    return df

def extract_course_names(text_row, columns):
    course_names = {}
    for col in columns:
        full_text = text_row[col]
        # Split by " - " and take the last part
        if isinstance(full_text, str) and " - " in full_text:
            course_name = full_text.split(" - ")[-1].strip()
        else:
            course_name = str(full_text)
        course_names[col] = course_name
    return course_names

def analyze_core_rankings(df, output_dir):
    # Core Columns: Q35_1 to Q35_10 (Indices 11 to 18)
    core_cols = df.columns[11:19]

    # Extract Human Readable Names from the first row (index 0)
    # The actual data starts from index 2 in the original excel if header=0 is index 1?
    # Wait, pandas read_excel with header=0 means the first row of file is header.
    # The next row (index 0 in df) is the question text.
    # The data starts from index 1 in df.

    question_text_row = df.iloc[0]
    course_names = extract_course_names(question_text_row, core_cols)

    # Filter data: drop the first row (question text) and selected columns
    core_data = df.iloc[1:][core_cols].copy()

    # Convert to numeric, coercing errors to NaN
    for col in core_cols:
        core_data[col] = pd.to_numeric(core_data[col], errors='coerce')

    # Calculate average rank
    avg_rank = core_data.mean().sort_values(ascending=True) # Lower is better for rank

    # Create DataFrame for results
    results = pd.DataFrame({
        'Course': [course_names[col] for col in avg_rank.index],
        'Average Rank': avg_rank.values
    })

    # Save to CSV
    results.to_csv(os.path.join(output_dir, 'core_rankings.csv'), index=False)

    # Visualization
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Average Rank', y='Course', data=results, hue='Course', palette='viridis', legend=False)
    plt.title('Core Course Rankings (Lower Average is Better)')
    plt.xlabel('Average Rank')
    plt.ylabel('Course')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'core_ranking_visual.png'))
    plt.close()

    print("Core rankings analysis complete.")

def analyze_elective_rankings(df, output_dir):
    # Elective Columns: T to AA (Indices 19 to 26)
    elective_cols = df.columns[19:27]

    question_text_row = df.iloc[0]
    course_names = extract_course_names(question_text_row, elective_cols)

    # Filter data: drop the first row
    elective_data = df.iloc[1:][elective_cols].copy()

    # Convert to numeric
    for col in elective_cols:
        elective_data[col] = pd.to_numeric(elective_data[col], errors='coerce')

    # Calculate average rating
    avg_rating = elective_data.mean().sort_values(ascending=False) # Higher is better for rating

    # Create DataFrame for results
    results = pd.DataFrame({
        'Course': [course_names[col] for col in avg_rating.index],
        'Average Rating': avg_rating.values
    })

    # Save to CSV
    results.to_csv(os.path.join(output_dir, 'elective_rankings.csv'), index=False)

    # Visualization
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Average Rating', y='Course', data=results, hue='Course', palette='magma', legend=False)
    plt.title('Elective Course Ratings (Higher Average is Better)')
    plt.xlabel('Average Rating (1-5)')
    plt.ylabel('Course')
    plt.xlim(0, 5) # Scale is 1-5
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'elective_ranking_visual.png'))
    plt.close()

    print("Elective rankings analysis complete.")

def main():
    file_path = 'Grad Program Exit Survey Data 2024.xlsx'
    sheet_name = 'MAcc Exit Survey - April 2024_M'
    output_dir = 'output'

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    df = load_data(file_path, sheet_name)

    analyze_core_rankings(df, output_dir)
    analyze_elective_rankings(df, output_dir)

if __name__ == "__main__":
    main()
