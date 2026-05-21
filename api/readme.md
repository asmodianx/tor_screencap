# Webpage Screenshot and IOC Extraction API

This project provides a FastAPI-based API that takes a URL as input, captures a screenshot of the webpage using Playwright (through Tor), and extracts Indicators of Compromise (IOCs) from the page's HTML content.

## Prerequisites

*   **Python 3.9 or higher:**  Ensure you have a compatible Python version installed.
*   **Tor Proxy:** You need to have Tor running and accessible on `127.0.0.1:9050`.  This script uses a SOCKS5 proxy for anonymized browsing.
*   **Playwright Browsers:** Playwright will automatically download the necessary browser binaries (Chromium, Firefox, WebKit) when you first run the script.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd <your_project_directory>
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python3 -m venv .venv  # Create the virtual environment
    source .venv/bin/activate # Activate on Linux/macOS
    # OR
    .venv\Scripts\activate  # Activate on Windows
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Run the FastAPI application:**
    ```bash
    uvicorn main:app --reload
    ```
    This will start the API server on `http://127.0.0.1:8000`.  The `--reload` flag enables automatic reloading when you make changes to the code.

2.  **Access the API endpoint:**
    Send a GET request to `http://127.0.0.1:8000/api/screenshot` with the URL you want to capture in the query parameter. For example:

    ```bash
    curl "http://127.0.0.1:8000/api/screenshot?url=https://www.example.com"
    ```

3.  **Response:** The API will return a JSON response containing:

    *   `screenshot_base64`: A base64-encoded representation of the webpage screenshot (JPEG format).
    *   `iocs`: A dictionary containing extracted IOCs:
        *   `extracted_domains`: A list of unique domains found on the page.
        *   `extracted_ipv4`: A list of IPv4 addresses found on the page.
        *   `extracted_emails`: A list of email addresses found on the page.
        *   `network_requests`: A list of URLs requested by the browser during navigation.
        *   `html_href_links`: A list of `href` links found in the HTML.
        *   `html_src_links`: A list of `src` links found in the HTML.

## Code Structure

*   **main.py**: Contains the FastAPI application logic, including:
    *   API endpoint definition (`/api/screenshot`).
    *   Screenshot capture using Playwright.
    *   IOC extraction (email addresses, IP addresses, domains) from the HTML content using regular expressions.
    *   Tor proxy configuration (SOCKS5).

## Configuration

The script currently uses a hardcoded Tor proxy address (`127.0.0.1:9050`).  For more flexibility, you can use environment variables to configure the proxy.

## Disclaimer

This project is provided for educational and research purposes only.  Use it responsibly and in compliance with all applicable laws and regulations. The IOC extraction is based on regular expressions, which may not be perfect and could result in false positives or missed detections.  Always verify the extracted information before taking any action.
