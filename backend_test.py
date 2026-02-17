import requests
import sys
import json
import os
import time
from pathlib import Path
from datetime import datetime
from io import BytesIO
from PIL import Image

class CarpetAPITester:
    def __init__(self, base_url="https://fabric-finder-17.preview.emergentagent.com"):
        self.base_url = base_url
        self.api = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.errors = []

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None, timeout=30):
        """Run a single API test"""
        url = f"{self.api}/{endpoint}"
        headers = {}
        
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                if files:
                    response = requests.post(url, data=data, files=files, timeout=timeout)
                else:
                    headers['Content-Type'] = 'application/json'
                    response = requests.post(url, json=data, headers=headers, timeout=timeout)

            print(f"   Status: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                
                # Try to parse JSON response
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                    return success, response_data
                except:
                    return success, {"text": response.text[:200]}
            else:
                error_msg = f"Expected {expected_status}, got {response.status_code}"
                print(f"❌ Failed - {error_msg}")
                print(f"   Response: {response.text[:300]}")
                self.errors.append({"test": name, "error": error_msg, "response": response.text[:200]})
                return False, {}

        except requests.exceptions.Timeout:
            error_msg = f"Request timeout after {timeout} seconds"
            print(f"❌ Failed - {error_msg}")
            self.errors.append({"test": name, "error": error_msg})
            return False, {}
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Failed - Error: {error_msg}")
            self.errors.append({"test": name, "error": error_msg})
            return False, {}

    def test_health_check(self):
        """Test health check endpoint"""
        print("\n📋 Testing Health Check...")
        success, response = self.run_test(
            "Health Check",
            "GET",
            "health",
            200
        )
        return success

    def test_get_all_carpets(self):
        """Test getting all carpets"""
        print("\n📋 Testing Get All Carpets...")
        success, response = self.run_test(
            "Get All Carpets",
            "GET", 
            "carpets",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} carpets in database")
            return success, response
        return success, []

    def create_sample_image(self):
        """Create a sample carpet image for testing"""
        # Create a simple test image
        img = Image.new('RGB', (300, 300), color=(200, 150, 100))  # Brown carpet color
        
        # Add some pattern
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img)
        for i in range(0, 300, 20):
            for j in range(0, 300, 20):
                if (i + j) % 40 == 0:
                    draw.rectangle([i, j, i+10, j+10], fill=(180, 130, 80))
        
        # Save to bytes
        img_bytes = BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        return img_bytes.getvalue()

    def test_upload_carpet(self):
        """Test carpet upload functionality"""
        print("\n📋 Testing Carpet Upload...")
        
        # Create sample image
        image_data = self.create_sample_image()
        
        # Prepare form data
        data = {
            'name': 'Test Carpet - API Test',
            'category': 'Modern',
            'price': '299.99'
        }
        
        files = {
            'file': ('test_carpet.png', image_data, 'image/png')
        }
        
        success, response = self.run_test(
            "Upload Carpet",
            "POST",
            "upload",
            200,
            data=data,
            files=files,
            timeout=60  # Longer timeout for CLIP processing
        )
        
        if success and response.get('id'):
            print(f"   Uploaded carpet with ID: {response.get('id')}")
            return success, response.get('id')
        return success, None

    def test_text_search(self, search_query="blue floral carpet"):
        """Test text search functionality"""
        print(f"\n📋 Testing Text Search for: '{search_query}'...")
        
        # Prepare form data for text search
        data = {
            'text_query': search_query
        }
        
        success, response = self.run_test(
            f"Text Search - '{search_query}'",
            "POST",
            "search",
            200,
            data=data,
            files={},  # Empty files dict for form-data
            timeout=30
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} matching carpets")
            for i, carpet in enumerate(response[:3]):  # Show first 3 results
                similarity = carpet.get('similarity', 'N/A')
                print(f"   Result {i+1}: {carpet.get('name')} (Similarity: {similarity}%)")
            return success, response
        return success, []

    def test_image_search(self):
        """Test image search functionality"""
        print("\n📋 Testing Image Search...")
        
        # Create sample query image
        query_image = self.create_sample_image()
        
        files = {
            'image_query': ('query_image.png', query_image, 'image/png')
        }
        
        success, response = self.run_test(
            "Image Search",
            "POST", 
            "search",
            200,
            data={},
            files=files,
            timeout=30
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} similar carpets")
            return success, response
        return success, []

    def test_static_image_serving(self, sample_image_path=None):
        """Test static image serving"""
        print("\n📋 Testing Static Image Serving...")
        
        if sample_image_path:
            # Test with a known image path
            url = f"{self.base_url}/static/{Path(sample_image_path).name}"
            
            try:
                response = requests.get(url, timeout=10)
                success = response.status_code == 200
                
                if success:
                    print(f"✅ Static image served successfully")
                    print(f"   Image URL: {url}")
                    print(f"   Content-Type: {response.headers.get('content-type', 'Unknown')}")
                    print(f"   Content-Length: {response.headers.get('content-length', 'Unknown')} bytes")
                    self.tests_passed += 1
                else:
                    print(f"❌ Failed - Status: {response.status_code}")
                    self.errors.append({"test": "Static Image Serving", "error": f"Got status {response.status_code}"})
                
                self.tests_run += 1
                return success
                
            except Exception as e:
                print(f"❌ Failed - Error: {str(e)}")
                self.errors.append({"test": "Static Image Serving", "error": str(e)})
                self.tests_run += 1
                return False
        else:
            print("   No sample image path provided, skipping static file test")
            return True

def main():
    print("🚀 Starting Carpet AI Search System API Tests\n")
    print("=" * 60)
    
    tester = CarpetAPITester()
    
    # Test 1: Health Check
    health_ok = tester.test_health_check()
    if not health_ok:
        print("\n❌ Health check failed. Backend may not be running properly.")
        print("📊 Final Results:")
        print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
        return 1
    
    # Test 2: Get existing carpets
    carpets_ok, existing_carpets = tester.test_get_all_carpets()
    
    # Test 3: Upload a new carpet
    upload_ok, uploaded_id = tester.test_upload_carpet()
    
    # Test 4: Text search 
    text_search_ok, text_results = tester.test_text_search()
    
    # Test 5: Image search
    image_search_ok, image_results = tester.test_image_search()
    
    # Test 6: Static image serving (if we have images)
    static_ok = True
    if existing_carpets and len(existing_carpets) > 0:
        # Extract image path from first carpet
        first_carpet = existing_carpets[0]
        image_url = first_carpet.get('image_url', '')
        if image_url.startswith('/static/'):
            image_filename = image_url.replace('/static/', '')
            static_ok = tester.test_static_image_serving(image_filename)
    
    # Print final results
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.errors:
        print(f"\n❌ Errors encountered:")
        for i, error in enumerate(tester.errors, 1):
            print(f"   {i}. {error['test']}: {error['error']}")
    
    # Test specifics
    print(f"\n🎯 Feature Test Results:")
    print(f"   ✅ Health Check: {'PASS' if health_ok else 'FAIL'}")
    print(f"   ✅ Get All Carpets: {'PASS' if carpets_ok else 'FAIL'}")
    print(f"   ✅ Upload Carpet: {'PASS' if upload_ok else 'FAIL'}")
    print(f"   ✅ Text Search: {'PASS' if text_search_ok else 'FAIL'}")
    print(f"   ✅ Image Search: {'PASS' if image_search_ok else 'FAIL'}")
    print(f"   ✅ Static Images: {'PASS' if static_ok else 'FAIL'}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())