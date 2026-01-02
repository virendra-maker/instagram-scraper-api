# Instagram Scraper API Clone

This project is a Python-based clone of the Instagram Scraper API found at `newinstainfoapi.anshppt19.workers.dev`. It replicates the response format and functionality for fetching Instagram posts for any user.

## Features
- Replicates the exact JSON response format.
- Fetches post ID, caption, media type, image URL, and video URL.
- Built with FastAPI for high performance.

## Response Format
```json
{
  "posts": [
    {
      "id": "post_id_here",
      "caption": "Post caption here",
      "media_type": 2,
      "image_url": "https://...",
      "video_url": "https://..."
    }
  ]
}
```

## Installation

1. Clone the repository or copy the files.
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install fastapi uvicorn requests beautifulsoup4
   ```

## Usage

Run the server:
```bash
python main.py
```

Access the API:
`http://localhost:8000/posts?username=INSTAGRAM_USERNAME`

## Deployment Note
This API uses web scraping to fetch data without an official Instagram API key. For production use, it is recommended to:
1. Use **Rotating Proxies** to avoid IP bans.
2. Deploy on **Cloudflare Workers** or a similar serverless platform for better scalability.
3. Implement caching to reduce the number of requests to source sites.
