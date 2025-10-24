from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
import requests
from bs4 import BeautifulSoup
import uvicorn

app = FastAPI(title="Country Wikipedia Outline API")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["GET"],  # Only allow GET requests
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "message": "Country Wikipedia Outline API is running!",
        "usage": "Visit /api/outline?country=YourCountryName"
    }

@app.get("/api/outline", response_class=PlainTextResponse)
def get_country_outline(country: str = Query(..., description="Name of the country")):
    """
    Fetch Wikipedia page for a country and extract headings as a Markdown outline.
    """
    try:
        # Construct Wikipedia URL
        country_formatted = country.replace(" ", "_")
        wiki_url = f"https://en.wikipedia.org/wiki/{country_formatted}"
        
        # Fetch Wikipedia page
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(wiki_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return f"Error: Unable to fetch Wikipedia page for '{country}'"
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        content = soup.find('div', {'id': 'mw-content-text'})
        
        # Extract all headings
        headings = []
        
        # Get page title (h1)
        title = soup.find('h1', {'id': 'firstHeading'})
        if title:
            headings.append(('h1', title.get_text().strip()))
        
        # Get all other headings
        for tag in content.find_all(['h2', 'h3', 'h4', 'h5', 'h6']):
            headline = tag.find('span', class_='mw-headline')
            if headline:
                heading_text = headline.get_text().strip()
                headings.append((tag.name, heading_text))
        
        # Generate Markdown outline
        markdown_lines = ["## Contents", ""]
        
        for tag_name, text in headings:
            level = int(tag_name[1])
            markdown_prefix = "#" * level
            markdown_lines.append(f"{markdown_prefix} {text}")
        
        return "\n".join(markdown_lines)
        
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
