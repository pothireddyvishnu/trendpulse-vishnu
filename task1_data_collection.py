# Import necessary libraries
import requests, json, time
from datetime import datetime
import os

# Defining categories and their keywords
categories = {
    "technology": ["AI", "software", "tech","code", "computer", "data", "cloud", "API", "GPU", "LLM"],
    "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
    "sports": ["NFL", "NBA", "FIFA", "sport", "game", "team", "player", "league", "championship"],
    "science": ["research", "study", "space", "physics", "biology", "discovery", "NASA", "genome"],
    "entertainment": ["movie", "film", "music", "Netflix", "game", "book", "show", "award", "streaming"]
}
# Counting the number of stories fetched for each category
fetched_counts = {
    "technology": 0,
    "worldnews": 0,
    "sports": 0,
    "science": 0,
    "entertainment": 0
}

# Base URL & Header for Hacker News API
URL = "https://hacker-news.firebaseio.com/v0/"
headers = {"User-Agent": "TrendPulse/1.0"}

# Fetching top stories IDs
print("Fetching top stories ids")
story_ids = requests.get(f"{URL}topstories.json", headers=headers)
story_ids = story_ids.json()
print(f"story_ids: {len(story_ids)}")

# Function to fetch story details for a given story ID
def get_story_details(story_id):

    # Return None if story_id is empty or none
    if not story_id:
        return None

    # Fetching story details using the story ID
    try:
        # Return the story details if the request is successful
        res = requests.get(f"{URL}item/{story_id}.json", headers=headers)
        # Raise an exception if the status code is not 200
        if res.status_code != 200:
            raise Exception(f"Status code not reachable: {res.status_code}")
        res = res.json()
        return res
    # Return None if there's an error fetching the story details
    except Exception as e:
        print(f"Fail fetching story details for ID({story_id}): {e}")
        time.sleep(2)
        return None

# Function to get the category of a given title
def get_category(title):
    # Return None if title is empty or none
    if not title:
        return None
    # Loop to check if the title matches any category keyword
    for category, keywords in categories.items():
        # Return the category if the title matches any keyword
        if any(keyword.lower() in title.lower() for keyword in keywords):
            return category
    return None

# List Data Structure to store all story IDs
all_stories = []
print("Fetching story details for top stories ids")

# Loops to fetch story IDs & their details

# Loop to fetch story IDs
for i in story_ids[:500]:
    story_details = get_story_details(i)
    # Appending story IDs to the all_stories variable if story details are available
    if story_details:
        all_stories.append(story_details)

# List Data Structure to store extracted stories
extracted_stories = []

# Loop to categorie stories based on categories using the keywords
for category in categories:
    # Skip this category if we've already collected 25 stories per category
    if fetched_counts[category] >= 25:
        continue
    # Break the loop if we've collected 25 stories in all categories
    if all(count >=25 for count in fetched_counts.values()):
        break
    # Loop to categorize stories based on keywords
    for story in all_stories:
        title = story.get("title", "")      # Getting the title of the story
        title_category = get_category(title)

        # Skip this story if it doesn't have a title or no category
        if not title or not title_category:
            continue

        # Skip this story if we've already collected 25 stories in this category
        if fetched_counts[title_category] >= 25:
            continue

        # If the title matches the category, append the story to the extracted_stories list
        if title_category == category:

            fetched_counts[category] += 1

            post_id = story.get("id")           # Getting the post ID of the story
            score = story.get("score", 0)           # Getting the score of the story, If score is not available, then 0
            author = story.get("by")            # Getting the author of the story
            num_comments = story.get("descendants", 0)          # Getting the number of comments of the story, If comments are not available, then 0
            collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")         # Getting the current date and time
            extracted_stories.append({          # Appending extracted data to the list
                "post_id": post_id,
                "title": title,
                "category": category,
                "score": score,
                "num_comments": num_comments,
                "author": author,
                "collected_at": collected_at
            })

# Writing extracted stories to a JSON file
path = "data/"
date_now = datetime.now().strftime("%Y%m%d")            # Getting the current date
os.makedirs(path, exist_ok=True)            # Creating the directory if it doesn't exist

# Opening the file in write mode and writing the extracted stories to it
with open(f"{path}trends_{date_now}.json", "w") as file:
    json.dump(extracted_stories, file, indent=4)

print(f"Collected {len(extracted_stories)} stories. Saved to {path}trends_{date_now}.json")
