with open("profile.txt", encoding="utf-8") as f:
    profile = f.read().lower()

with open("posting1.txt", encoding="utf-8") as f:
    posting = f.read().lower()

print(len(profile.split()), "words in profile")
print(len(posting.split()), "words in posting")

keywords = ["sap", "excel", "project management", "english", "finnish", "teamwork", "employee training", "operations", "data", "automation"]
print(len(keywords), "keywords")

matches = []

for word in keywords:
    if word in profile and word in posting:
        matches.append(word)

print("Matching keywords:", ", ".join(matches))
print(f"Score: {len(matches)}/{len(keywords)} keywords match")

percent = round(len(matches) / len(keywords) * 100)
print(f"Match: {percent}%")
