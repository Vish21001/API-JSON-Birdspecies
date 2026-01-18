import requests
import csv

# ------------------------------
# 1. Get user input
# ------------------------------
bird_input = input("Please enter a bird species: ").strip().lower()
bird_input = bird_input.replace("’", "'").replace("’", "'")  # fix smart quotes

# ------------------------------
# 2. iNaturalist API request
# ------------------------------
url = "https://api.inaturalist.org/v1/taxa"
params = {
    "q": bird_input,  # search query
    "rank": "species",
    "per_page": 10  # get multiple results to match partially
}

try:
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
except requests.exceptions.RequestException as e:
    print("Error accessing iNaturalist API:", e)
    exit()

# ------------------------------
# 3. Find matching species (partial + case-insensitive)
# ------------------------------
results = data.get("results", [])

match = None
for bird in results:
    common_name = bird.get("preferred_common_name", "").lower()
    if bird_input.replace("'", "") in common_name.replace("'", ""):  # remove apostrophes for safety
        match = bird
        break

if not match:
    print(f"No species found matching '{bird_input}'.")
    exit()

# ------------------------------
# 4. Extract fields
# ------------------------------
common_name = match.get("preferred_common_name", "Unknown")
scientific_name = match.get("name", "Unknown")
taxon_id = match.get("id", "Unknown")
family = match.get("family", {}).get("name", "Unknown")
order = match.get("order", {}).get("name", "Unknown")
conservation_status = match.get("conservation_status", [{}])[0].get("status_name", "Not listed")

# ------------------------------
# 5. Display info
# ------------------------------
print("\nSpecies Found:")
print(f"Common name: {common_name}")
print(f"Scientific name: {scientific_name}")
print(f"Taxon ID: {taxon_id}")
print(f"Family: {family}")
print(f"Order: {order}")
print(f"Conservation status: {conservation_status}")

# ------------------------------
# 6. Save to CSV
# ------------------------------
csv_file = "bird_species_data.csv"
try:
    with open(csv_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if f.tell() == 0:
            writer.writerow(["common_name", "scientific_name", "taxon_id", "family", "order", "conservation_status"])
        writer.writerow([common_name, scientific_name, taxon_id, family, order, conservation_status])
    print(f"\nSuccess! Data saved to {csv_file}")
except Exception as e:
    print("Error saving CSV file:", e)
