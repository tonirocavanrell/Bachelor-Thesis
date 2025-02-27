from huggingface_hub import HfApi
import psycopg2
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed


se_activities = [
    "Requirements engineering",
    "Software design",
    "Software development",
    "Software quality assurance",
    "Software maintenance",
    "Software management",
]

se_tasks = [
    ["Anaphoric ambiguity treatment", "Requirements classification", "Requirement analysis and evaluation"],
    ["GUI retrieval", "Rapid prototyping", "Software specification synthesis", "System design"],
    ["Code generation", "Code completion", "Code summarization", "Code search"],
    ["Vulnerability detection", "Test generation", "Bug localization", "Verification"],
    ["Program repair", "Code clone detection", "Code review", "Debugging"],
    ["Effort estimation", "Software tool configuration"]
]

session = requests.Session()

# Hugging Face API
api = HfApi()

# Database Connection
DB_HOST = "db"
DB_NAME = "dbrepofinder"
DB_USER = "dbrepofinder"
DB_PASSWORD = "dbrepofinder"
DB_PORT = "5432"

def connect_db():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    
def insert_into_db(dataset):
    try:
        conn = connect_db()
        cur = conn.cursor()
        
        insert_query = """
        INSERT INTO Dataset (
            dataset_id, author, sha, created_at, last_modified, downloads, likes, popularity, 
            is_private, is_gated, is_disabled
        ) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (dataset_id) DO NOTHING;
        """
        
        cur.execute(insert_query, (
            dataset["id"], dataset.get("author", None), dataset.get("sha", None),
            dataset.get("created_at", None), dataset.get("last_modified", None),
            dataset.get("downloads", 0), dataset.get("likes", 0), dataset.get("popularity", 0),
            dataset.get("private", False), dataset.get("gated", False), dataset.get("disabled", False)
        ))
        
        conn.commit()
        cur.close()
        conn.close()
        print(f"Dataset {dataset['id']} inserted successfully!")

    except Exception as e:
        print(f"Error inserting dataset {dataset['id']}: {e}")

def get_datasets(limit, skip, retries=3):
    url = f"https://huggingface.co/api/datasets?limit={limit}&skip={skip}"
    
    for _ in range(retries):
        try:
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = session.get(url, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to retrieve datasets. Status: {response.status_code}")
        except requests.RequestException as e:
            print(f"Request failed: {e}")
            time.sleep(1)
    return None  

def get_readme(dataset_id):
    url = f"https://huggingface.co/datasets/{dataset_id}/raw/main/README.md"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            if response.text.strip():  # Ensure README is not empty
                return response.text
            else:
                return None
        else:
            print(f"Failed to retrieve README.md for {dataset_id}. Status: {response.status_code}")
            return None
    except requests.RequestException as e:
        print(f"Request failed for {dataset_id}: {e}")
        return None
    
def check_se_activities_tasks(readme_content):
    found_tasks = []

    # Search for SE tasks
    for activity_tasks in se_tasks:
        for task in activity_tasks:
            if task.lower() in readme_content.lower():
                found_tasks.append(task)

    return found_tasks if found_tasks else None

def process_dataset(dataset):
    readme_content = get_readme(dataset["id"])
    if readme_content:
        found_tasks = check_se_activities_tasks(readme_content)
        if found_tasks:
            return dataset
    return None

def main():
    limit = 1000
    skip = 0
                     
    while True:  
        datasets = get_datasets(limit, skip)
        
        if not datasets:
            print("No more datasets to retrieve or API request failed.")
            break

        if datasets and len(datasets) > 0:
            print(f"Retrieved {len(datasets)} datasets (page {skip // limit + 1}). SKIP: {skip}.")

            # Parallel processing to speed up README checking
            with ThreadPoolExecutor(max_workers=10) as executor:
                future_to_dataset = {executor.submit(process_dataset, dataset): dataset for dataset in datasets}

                for future in as_completed(future_to_dataset):
                    dataset = future.result()
                    if dataset:
                        insert_into_db(dataset)  # Insert only relevant datasets

            skip += limit  # Move to the next page
            time.sleep(1)  # Delay to avoid rate limiting
            
main()
