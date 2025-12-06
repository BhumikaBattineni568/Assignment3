import pandas as pd
import networkx as nx
import json
from networkx.readwrite import json_graph

# --- CONFIGURATION ---
INPUT_CSV = 'data_scopus.csv'
OUTPUT_JSON = 'authors_network_data.json'

print("--- Starting Data Preparation ---")

try:
    # 1. Load Data
    df = pd.read_csv(INPUT_CSV)
    print(f"Data loaded. Rows: {len(df)}")
except FileNotFoundError:
    print(f"Error: Could not find {INPUT_CSV}. Make sure the file is in this folder.")
    exit()

# 2. Filter Rows (Senior's Logic)
df = df.dropna(subset=['Author(s) ID']).copy()
df = df.fillna(0)

# 3. Country Extraction Function
def get_first_author_country(affiliations):
    try:
        return affiliations.split(";")[0].split(",")[-1].strip()
    except Exception:
        return "Unknown"

if 'Authors with affiliations' in df.columns:
    df['First_author_Country'] = df['Authors with affiliations'].apply(get_first_author_country)
else:
    df['First_author_Country'] = "Unknown"

# 4. Build the Graph
G = nx.Graph()

for index, row in df.iterrows():
    try:
        authors = row['Authors'].split(', ')
        author_ids = str(row['Author(s) ID']).split(';')
        author_ids = [aid.strip() for aid in author_ids if aid.strip()]
        
        country = row['First_author_Country']
        citations = row.get('Cited by', 0)
        title = row.get('Title', 'No Title')
        publisher = row.get('Publisher', 'Unknown')

        # Add Nodes
        for i, author_id in enumerate(author_ids):
            author_name = authors[i] if i < len(authors) else "Unknown"
            node_data = {
                'id': author_id,
                'name': author_name,
                'country': country,
                'citations': citations,
                'title': title,
                'publisher': publisher
            }
            G.add_node(author_id, **node_data)

        # Add Edges
        for i in range(len(author_ids)):
            for j in range(i + 1, len(author_ids)):
                G.add_edge(author_ids[i], author_ids[j])
                
    except Exception:
        continue 

# 5. Export to JSON (With Key Fix)
data = json_graph.node_link_data(G)

# FIX: NetworkX might return 'edges' instead of 'links'. D3 needs 'links'.
if 'links' not in data and 'edges' in data:
    data['links'] = data['edges']
    del data['edges']

# Save file
with open(OUTPUT_JSON, 'w') as f:
    json.dump(data, f, indent=2)

# Safe printing (using .get to avoid crashes)
node_count = len(data.get('nodes', []))
link_count = len(data.get('links', []))

print(f"Success! Generated {OUTPUT_JSON}")
print(f"Nodes: {node_count}, Links: {link_count}")