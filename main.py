import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import uvicorn
import random

app = FastAPI(title="Instagram Scraper API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0"
]

def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

def scrape_imginn_posts(username: str):
    url = f"https://imginn.com/{username}/"
    try:
        response = requests.get(url, headers=get_headers(), timeout=15)
        if response.status_code != 200:
            return []
        
        soup = BeautifulSoup(response.text, "html.parser")
        items = soup.find_all("div", class_="item")
        
        posts = []
        for item in items:
            try:
                link_tag = item.find("a", class_="img")
                if not link_tag: continue
                
                post_id = link_tag["href"].strip("/").split("/")[-1]
                img_tag = item.find("img")
                
                # Imginn uses lazy loading, check data-src first
                image_url = img_tag.get("data-src") or img_tag.get("src")
                caption = img_tag.get("alt", "")
                
                # Check for video icon
                is_video = item.find("i", class_="icon-video") is not None
                
                video_url = None
                # Imginn often has a direct download link for videos on the profile page
                download_btn = item.find("a", string="Download")
                if download_btn and is_video:
                    video_url = download_btn["href"]

                posts.append({
                    "id": post_id,
                    "caption": caption,
                    "media_type": 2 if is_video else 1,
                    "image_url": image_url,
                    "video_url": video_url
                })
            except Exception:
                continue
        return posts
    except Exception:
        return []

def scrape_imginn_profile(username: str):
    url = f"https://imginn.com/{username}/"
    try:
        response = requests.get(url, headers=get_headers(), timeout=15)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, "html.parser")
        info_div = soup.find("div", class_="info")
        if not info_div:
            return None
            
        name = info_div.find("h1").text.strip() if info_div.find("h1") else ""
        bio = info_div.find("div", class_="description").text.strip() if info_div.find("div", class_="description") else ""
        
        stats = info_div.find_all("span", class_="num")
        posts_count = stats[0].text.strip() if len(stats) > 0 else "0"
        followers = stats[1].text.strip() if len(stats) > 1 else "0"
        following = stats[2].text.strip() if len(stats) > 2 else "0"
        
        avatar_img = soup.find("div", class_="avatar").find("img") if soup.find("div", class_="avatar") else None
        avatar = avatar_img["src"] if avatar_img else ""

        return {
            "username": username,
            "name": name,
            "bio": bio,
            "posts_count": posts_count,
            "followers": followers,
            "following": following,
            "profile_pic": avatar
        }
    except Exception:
        return None

@app.get("/")
async def root():
    return {"message": "Instagram Scraper API is running. Use /posts?username=... or /info?username=..."}

@app.get("/posts")
async def get_posts(username: str):
    posts = scrape_imginn_posts(username)
    if not posts:
        return {
            "posts": [], 
            "status": "error",
            "message": "Could not fetch posts. The source might be blocking the request or the user has no posts."
        }
    return {"posts": posts}

@app.get("/info")
async def get_info(username: str):
    info = scrape_imginn_profile(username)
    if not info:
        raise HTTPException(status_code=404, detail="User not found or scraping blocked")
    return info

@app.get("/stories")
async def get_stories(username: str):
    return {"stories": [], "message": "Stories endpoint is currently under maintenance."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
