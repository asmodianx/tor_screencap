from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from playwright.async_api import async_playwright
import base64
import re
from urllib.parse import urlparse

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

# Regex patterns
IPV4_PATTERN = re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b')
EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')

@app.get("/api/screenshot")
async def take_screenshot(url: str):
    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                proxy={"server": "socks5://127.0.0.1:9050"}
            )
            
            context = await browser.new_context(
                java_script_enabled=False, 
                ignore_https_errors=True 
            )
            
            page = await context.new_page()
            
            # 1. Passive network sniffing
            network_requests = []
            page.on("request", lambda request: network_requests.append(request.url))
            
            try:
                await page.goto(url, timeout=45000, wait_until="load")
            except Exception as e:
                print(f"Load timeout/error: {e}")
            
            # 2. Capture screenshot
            # Generate a native WebP image for better compatibility and smaller size
            #screenshot_bytes = await page.screenshot(type="webp", quality=60, full_page=False)
            # Playwright uses 'jpeg', not 'jpg' or 'webp' in older versions
            screenshot_bytes = await page.screenshot(type="jpeg", quality=60, full_page=False)            
            base64_image = base64.b64encode(screenshot_bytes).decode('utf-8')

            # 3. Get raw HTML string
            content = await page.content()
            await browser.close()
            
            # 4. Parse artifacts entirely in Python (No JS required)
            found_emails = list(set(re.findall(EMAIL_PATTERN, content)))
            found_ips = list(set(re.findall(IPV4_PATTERN, content)))
            
            # Find all linked resources via Regex
            hrefs = re.findall(r'href=[\'"]([^\'"]+)[\'"]', content, re.IGNORECASE)
            srcs = re.findall(r'src=[\'"]([^\'"]+)[\'"]', content, re.IGNORECASE)
            
            # Combine all URLs to extract unique domains
            all_urls = set(network_requests + hrefs + srcs)
            unique_domains = set()
            
            for u in all_urls:
                try:
                    parsed = urlparse(u)
                    if parsed.netloc:
                        domain = parsed.netloc.split(':')[0]
                        unique_domains.add(domain)
                except:
                    continue

            # 5. Package and return
            iocs = {
                "extracted_domains": list(unique_domains),
                "extracted_ipv4": found_ips,
                "extracted_emails": found_emails,
                "network_requests": list(set(network_requests)),
                "html_href_links": list(set(hrefs)),
                "html_src_links": list(set(srcs))
            }
            
            return {
                "screenshot_base64": base64_image,
                "iocs": iocs
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
