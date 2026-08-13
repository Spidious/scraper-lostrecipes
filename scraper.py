# Recipe Scraper
# Scraping recipes from lostrecipes.com


import os
import re
import requests
# from xhtml2pdf import pisa # <-- converts recipes into PDF format (Images don't work) Requires: `pip install xhtml2pdf`

out_dir = os.getcwd() + "\\output"
base_url = "http://lostdishes.com/"

# Regex callback function
# used for correcting images in recipe HTML file
def re_add_prefix(match, restaurant):
    captured = match.group(1)
    return match.group(0).replace(f'"{captured}"', f'"{base_url}{restaurant}/{captured}"')

if __name__ == "__main__":
    # Check if output folder exists, if it does not... create it.
    if not os.path.isdir(out_dir):
       os.mkdir(out_dir)

    # Modify my user-agent
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
    }

    # Get main page HTML
    response = requests.get(base_url + "index.htm", headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch page :: {response.status_code}")
    page = response.text

    # Retrieve a list of category names from the 
    re_pattern = r"href=\"((?:main\.)?(.*?))\.htm\".+?img.+?src=\"images\/(?:\2)\.jpg"
    categories = []
    for match in re.finditer(re_pattern, page, re.DOTALL):
        categories.append(match.group(1))
        
    # Probe each category for it's recipes. 
    for category in categories:
        print(f"#### Searching Category: {category}")

        work_dir = out_dir + "\\" + category

        # Check if working dir for this category exists
        if not os.path.isdir(work_dir):
            os.mkdir(work_dir)

        # Get category page HTML
        response = requests.get(base_url + category + ".htm", headers=headers)
        if response.status_code != 200:
            print(f"Failed to fetch page :: {response.status_code}")
        page = response.text

        # Parse with regex
        re_pattern = r"<p><a href=\"((.*?)/(.*?)(?:.htm))\">(.*?)<\/a>.*?<font.*?>(.*?)</font></p>"
        for match in re.finditer(re_pattern, page, re.DOTALL):
            # Check if restaurant sub-folder exists
            restaurant_dir = work_dir + "\\" + match.group(2)
            if not os.path.isdir(restaurant_dir):
                os.mkdir(restaurant_dir)

            # Check if recipe sub-folder exists
            recipe_dir = restaurant_dir + "\\" + match.group(3)
            if not os.path.isdir(recipe_dir):
                os.mkdir(recipe_dir)

            # Create basic info file
            with open(recipe_dir + "\\info.txt", 'a', encoding='utf-8') as fp:
                fp.write(f"{match.group(5)} - {match.group(4)}\n")
                fp.write(f"URL: {base_url}/{match.group(1)}\n")

            # Grab recipe page
            recipe_response = requests.get(base_url + "/" + match.group(1), headers=headers)
            if recipe_response.status_code != 200:
                print(f"Failed to fetch page :: {recipe_response.status_code}")
            recipe = recipe_response.text

            # Find all local image calls and turn them into full url calls.
            re_recipe_pattern = r"<img.*?src=\"(?<!http)(.*?)\".*?>"
            page = re.sub(re_recipe_pattern, lambda m: re_add_prefix(m, match.group(2)), recipe)

            # # Write to a local PDF file (Requires xhtml2pdf)
            # with open(f"{recipe_dir}\\recipe.pdf", "wb") as f:
            #     pisa.CreatePDF(page, dest=f)
            
            # Write to a local html file. 
            with open(f"{recipe_dir}\\recipe.html", "a", encoding='utf-8') as f:
                f.write(page)