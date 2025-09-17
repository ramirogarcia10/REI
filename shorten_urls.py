#!/usr/bin/env python3
"""
URL Shortener using is.gd API
Reads URLs from urls.txt and shortens them using the is.gd API
"""

import requests
import sys
from urllib.parse import urlparse


def shorten_url(url):
    """
    Shorten a URL using the is.gd API
    
    Args:
        url (str): The URL to shorten
        
    Returns:
        str: The shortened URL or None if failed
    """
    # Validate URL format
    if not url or not url.strip():
        return None
        
    # Ensure URL has a scheme
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    try:
        api_url = 'https://is.gd/create.php'
        params = {
            'format': 'simple',
            'url': url
        }
        
        response = requests.get(api_url, params=params, timeout=10)
        
        if response.status_code == 200:
            shortened = response.text.strip()
            # Validate that we got a proper shortened URL
            if shortened.startswith('https://is.gd/'):
                return shortened
            else:
                print(f"Warning: Unexpected response format for {url}: {shortened}", file=sys.stderr)
                return None
        else:
            print(f"Error: HTTP {response.status_code} for {url}", file=sys.stderr)
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error shortening {url}: {e}", file=sys.stderr)
        return None


def read_urls_from_file(filename):
    """
    Read URLs from a text file
    
    Args:
        filename (str): Path to the file containing URLs
        
    Returns:
        list: List of URLs (may contain duplicates)
    """
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            urls = []
            for line_num, line in enumerate(file, 1):
                url = line.strip()
                if url:  # Skip empty lines
                    urls.append(url)
            return urls
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        return []
    except Exception as e:
        print(f"Error reading file '{filename}': {e}", file=sys.stderr)
        return []


def main():
    """Main function to process URLs and output shortened versions"""
    input_file = 'urls.txt'
    
    # Read URLs from file
    urls = read_urls_from_file(input_file)
    
    if not urls:
        print("No URLs found in the input file.", file=sys.stderr)
        sys.exit(1)
    
    # Get unique URLs while preserving order
    unique_urls = []
    seen = set()
    for url in urls:
        if url not in seen:
            unique_urls.append(url)
            seen.add(url)
    
    # Process each unique URL
    successful_shortens = 0
    for url in unique_urls:
        short_url = shorten_url(url)
        if short_url:
            print(f"{short_url}, {url}")
            successful_shortens += 1
        else:
            print(f"Failed to shorten: {url}", file=sys.stderr)
    
    # Summary
    print(f"\nProcessed {len(unique_urls)} unique URLs, successfully shortened {successful_shortens}", file=sys.stderr)


if __name__ == "__main__":
    main()
