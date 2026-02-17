#!/usr/bin/env python3
"""
Script to populate the Carpet AI Search System with sample carpet data
"""
import requests
import os
from pathlib import Path

BACKEND_URL = "http://localhost:8001"
UPLOAD_API = f"{BACKEND_URL}/api/upload"

# Sample carpet data with actual images
SAMPLE_CARPETS = [
    {
        "name": "Royal Persian Dark Floral",
        "category": "Persian",
        "price": 1299.99,
        "image_url": "https://images.unsplash.com/photo-1759509369852-9f6f6d7d0dee?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
        "name": "Traditional Red Oriental",
        "category": "Oriental",
        "price": 899.50,
        "image_url": "https://images.unsplash.com/photo-1761152006885-c30a627bff18?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
        "name": "Vintage Floral Pattern",
        "category": "Traditional",
        "price": 749.99,
        "image_url": "https://images.unsplash.com/photo-1768411471062-022bc8d7fa6d?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
        "name": "Modern Blue Texture",
        "category": "Modern",
        "price": 599.00,
        "image_url": "https://images.unsplash.com/photo-1685702422390-29335da2c9c3?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
        "name": "Contemporary Blue Pattern",
        "category": "Contemporary",
        "price": 849.00,
        "image_url": "https://images.unsplash.com/photo-1702628909111-86464af7de5d?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
]

# Additional carpets with varied styles
MORE_CARPETS = [
    {
        "name": "Cream Wool Classic",
        "category": "Wool",
        "price": 549.99,
        "image_url": "https://images.unsplash.com/photo-1646092646509-ae149674f158?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
        "name": "Burgundy Medallion Persian",
        "category": "Persian",
        "price": 1499.00,
        "image_url": "https://images.unsplash.com/photo-1768411471087-11ddf35141de?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
    {
        "name": "Navy Blue Geometric",
        "category": "Modern",
        "price": 699.99,
        "image_url": "https://images.unsplash.com/photo-1763356844645-dbfd9244fa20?crop=entropy&cs=srgb&fm=jpg&q=85"
    },
]

def download_image(url, temp_path):
    """Download image from URL to temporary path"""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        with open(temp_path, 'wb') as f:
            f.write(response.content)
        return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False

def upload_carpet(name, category, price, image_path):
    """Upload a carpet to the backend"""
    try:
        with open(image_path, 'rb') as img_file:
            files = {'file': (os.path.basename(image_path), img_file, 'image/jpeg')}
            data = {
                'name': name,
                'category': category,
                'price': price
            }
            response = requests.post(UPLOAD_API, files=files, data=data, timeout=60)
            response.raise_for_status()
            print(f"✓ Uploaded: {name} (${price})")
            return True
    except Exception as e:
        print(f"✗ Failed to upload {name}: {e}")
        return False

def main():
    print("=" * 60)
    print("Carpet AI Search System - Sample Data Population")
    print("=" * 60)
    print()
    
    # Create temp directory for downloaded images
    temp_dir = Path("/tmp/carpet_images")
    temp_dir.mkdir(exist_ok=True)
    
    all_carpets = SAMPLE_CARPETS + MORE_CARPETS
    success_count = 0
    
    for i, carpet in enumerate(all_carpets, 1):
        print(f"[{i}/{len(all_carpets)}] Processing: {carpet['name']}")
        
        # Download image
        temp_path = temp_dir / f"carpet_{i}.jpg"
        if download_image(carpet['image_url'], temp_path):
            # Upload to backend
            if upload_carpet(
                carpet['name'],
                carpet['category'],
                carpet['price'],
                temp_path
            ):
                success_count += 1
            # Clean up temp file
            temp_path.unlink(missing_ok=True)
        
        print()
    
    print("=" * 60)
    print(f"✓ Successfully uploaded {success_count}/{len(all_carpets)} carpets")
    print("=" * 60)
    print()
    print("You can now:")
    print("  1. Visit the search page to test text search")
    print("  2. Upload your own images for visual search")
    print("  3. Add more carpets via the admin panel")

if __name__ == "__main__":
    main()
