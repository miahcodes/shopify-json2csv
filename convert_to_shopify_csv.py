#!/usr/bin/env python3
"""
Convert products.json to Shopify CSV import format
"""

import json
import csv
import os
import re
from datetime import datetime
from urllib.request import urlopen
from urllib.parse import urlparse
from urllib.error import URLError, HTTPError

def is_url(string):
    """Check if string is a URL"""
    return string.startswith(('http://', 'https://'))

def normalize_collection_url(url):
    """Normalize collection URLs to include products.json endpoint"""
    # Parse the URL
    parsed = urlparse(url)
    path = parsed.path.rstrip('/')

    # Check if it already ends with .json
    if path.endswith('.json'):
        return url

    # Check if it's a Shopify collection URL pattern
    collection_patterns = [
        '/collections/',
        '/collection/',
        '/products'
    ]

    # If it matches a collection pattern, append products.json
    for pattern in collection_patterns:
        if pattern in path.lower():
            # Build the new URL with products.json
            if parsed.query:
                # Preserve query parameters
                new_url = f"{parsed.scheme}://{parsed.netloc}{path}/products.json?{parsed.query}"
            else:
                new_url = f"{parsed.scheme}://{parsed.netloc}{path}/products.json"

            print(f"🔄 Detected collection URL, converting to: {new_url}")
            return new_url

    # For other URLs, try to detect if it's a base domain
    if path == '' or path == '/':
        # Try common endpoints
        new_url = f"{parsed.scheme}://{parsed.netloc}/products.json"
        print(f"🔄 Attempting to fetch products from: {new_url}")
        return new_url

    # Return original URL if no pattern matches
    return url

def load_products_from_url(url, retry_with_pagination=True):
    """Load products from a URL"""
    # Normalize collection URLs
    normalized_url = normalize_collection_url(url)

    try:
        print(f"📥 Fetching data from URL: {normalized_url}")
        with urlopen(normalized_url) as response:
            content = response.read().decode('utf-8')
            if not content.strip():
                print(f"Error: URL returned empty content")
                return []
            data = json.loads(content)
            products = data.get('products', [])

            # Check if we should try pagination
            if retry_with_pagination and len(products) == 0 and '?' not in normalized_url:
                # Try with page parameter
                print(f"🔄 No products found, trying with pagination...")
                paginated_url = f"{normalized_url}?page=1"
                return load_products_from_url(paginated_url, retry_with_pagination=False)

            return products
    except HTTPError as e:
        if e.code == 404 and retry_with_pagination:
            # Try alternative endpoints
            print(f"⚠️  404 error, trying alternative endpoints...")

            # Try without products.json if it was added
            if normalized_url.endswith('/products.json'):
                alt_url = normalized_url.replace('/products.json', '.json')
                print(f"🔄 Trying: {alt_url}")
                try:
                    with urlopen(alt_url) as response:
                        content = response.read().decode('utf-8')
                        data = json.loads(content)
                        return data.get('products', [])
                except:
                    pass

        print(f"Error: HTTP error {e.code}: {e.reason}")
        return []
    except URLError as e:
        print(f"Error: Failed to reach URL: {e.reason}")
        return []
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON from URL: {e}")
        return []
    except Exception as e:
        print(f"Error loading from URL: {e}")
        return []

def load_products(source):
    """Load products from JSON file or URL"""
    if is_url(source):
        return load_products_from_url(source)

    # Load from file
    try:
        with open(source, 'r', encoding='utf-8') as f:
            content = f.read()
            if not content.strip():
                print(f"Error: {source} is empty")
                return []
            data = json.loads(content)
            return data.get('products', [])
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {source}: {e}")
        return []
    except FileNotFoundError:
        print(f"Error: File {source} not found")
        return []
    except Exception as e:
        print(f"Error loading {source}: {e}")
        return []

def format_tags(tags_list):
    """Convert list of tags to comma-separated string"""
    if not tags_list:
        return ""
    return ", ".join(tags_list)

def determine_status(published_at):
    """Determine product status based on published_at field"""
    if published_at:
        return "active"
    return "draft"

def convert_to_shopify_csv(products, output_filename):
    """Convert products to Shopify CSV format"""

    # Define CSV headers (from the example file)
    headers = [
        'Handle', 'Title', 'Body (HTML)', 'Vendor', 'Product Category', 'Type', 'Tags', 'Published',
        'Option1 Name', 'Option1 Value', 'Option2 Name', 'Option2 Value', 'Option3 Name', 'Option3 Value',
        'Variant SKU', 'Variant Grams', 'Variant Inventory Tracker', 'Variant Inventory Qty',
        'Variant Inventory Policy', 'Variant Fulfillment Service', 'Variant Price', 'Variant Compare At Price',
        'Variant Requires Shipping', 'Variant Taxable', 'Variant Barcode', 'Image Src', 'Image Position',
        'Image Alt Text', 'Gift Card', 'SEO Title', 'SEO Description', 'Google Shopping / Google Product Category',
        'Google Shopping / Gender', 'Google Shopping / Age Group', 'Google Shopping / MPN',
        'Google Shopping / Condition', 'Google Shopping / Custom Product', 'Variant Image',
        'Variant Weight Unit', 'Variant Tax Code', 'Cost per item', 'Included / United States',
        'Price / United States', 'Compare At Price / United States', 'Included / International',
        'Price / International', 'Compare At Price / International', 'Status'
    ]

    rows = []

    for product in products:
        # Get product basic info
        handle = product.get('handle', '')
        title = product.get('title', '')
        body_html = product.get('body_html', '')
        vendor = product.get('vendor', '')
        product_type = product.get('product_type', '')
        tags = format_tags(product.get('tags', []))
        published = 'TRUE' if product.get('published_at') else 'FALSE'
        status = determine_status(product.get('published_at'))

        # Get options
        options = product.get('options', [])
        option1_name = options[0]['name'] if len(options) > 0 else ''
        option2_name = options[1]['name'] if len(options) > 1 else ''
        option3_name = options[2]['name'] if len(options) > 2 else ''

        # Get images
        images = product.get('images', [])

        # Process variants
        variants = product.get('variants', [])

        for variant_index, variant in enumerate(variants):
            # Create row for each variant
            row = [''] * len(headers)

            # Only fill product-level info for the first variant
            if variant_index == 0:
                row[headers.index('Handle')] = handle
                row[headers.index('Title')] = title
                row[headers.index('Body (HTML)')] = body_html
                row[headers.index('Vendor')] = vendor
                row[headers.index('Product Category')] = ''  # Not in source data
                row[headers.index('Type')] = product_type
                row[headers.index('Tags')] = tags
                row[headers.index('Published')] = published
                row[headers.index('Option1 Name')] = option1_name
                row[headers.index('Option2 Name')] = option2_name
                row[headers.index('Option3 Name')] = option3_name
                row[headers.index('Gift Card')] = 'FALSE'
                row[headers.index('SEO Title')] = f"{title} | India D Store"
                row[headers.index('SEO Description')] = f"{product_type} from {vendor}."
                row[headers.index('Google Shopping / Condition')] = 'new'
                row[headers.index('Status')] = status
            else:
                # For subsequent variants, only fill handle
                row[headers.index('Handle')] = handle

            # Variant-specific data
            row[headers.index('Option1 Value')] = variant.get('option1', '')
            row[headers.index('Option2 Value')] = variant.get('option2', '')
            row[headers.index('Option3 Value')] = variant.get('option3', '')
            row[headers.index('Variant SKU')] = variant.get('sku', '')
            row[headers.index('Variant Grams')] = variant.get('grams', 0)
            row[headers.index('Variant Inventory Tracker')] = 'shopify'
            row[headers.index('Variant Inventory Qty')] = 10 if variant.get('available') else 0
            row[headers.index('Variant Inventory Policy')] = 'deny'
            row[headers.index('Variant Fulfillment Service')] = 'manual'
            row[headers.index('Variant Price')] = variant.get('price', '')
            row[headers.index('Variant Compare At Price')] = variant.get('compare_at_price', '')
            row[headers.index('Variant Requires Shipping')] = 'TRUE' if variant.get('requires_shipping') else 'FALSE'
            row[headers.index('Variant Taxable')] = 'TRUE' if variant.get('taxable') else 'FALSE'
            row[headers.index('Variant Barcode')] = ''  # Not in source data
            row[headers.index('Variant Weight Unit')] = 'g'

            # Handle variant image if exists
            if variant.get('featured_image'):
                row[headers.index('Variant Image')] = variant['featured_image']

            # Add row
            rows.append(row)

        # Add image rows (for images not assigned to specific variants)
        for img_index, image in enumerate(images):
            if img_index == 0 and len(variants) > 0:
                # First image is already included with first variant, update that row
                if rows:
                    rows[-len(variants)][headers.index('Image Src')] = image.get('src', '')
                    rows[-len(variants)][headers.index('Image Position')] = image.get('position', img_index + 1)
                    rows[-len(variants)][headers.index('Image Alt Text')] = title
            else:
                # Additional images get their own rows
                row = [''] * len(headers)
                row[headers.index('Handle')] = handle
                row[headers.index('Image Src')] = image.get('src', '')
                row[headers.index('Image Position')] = image.get('position', img_index + 1)
                row[headers.index('Image Alt Text')] = title
                rows.append(row)

    # Write to CSV
    with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(headers)
        writer.writerows(rows)

    return len(rows)

def get_unique_filename(base_filename):
    """Generate a unique filename by adding a number if file exists"""
    if not os.path.exists(base_filename):
        return base_filename

    # Split filename and extension
    name, ext = os.path.splitext(base_filename)

    # Remove existing number suffix if present (e.g., "file_2" -> "file")
    name = re.sub(r'_\d+$', '', name)

    # Find the next available number
    counter = 1
    while True:
        new_filename = f"{name}_{counter}{ext}"
        if not os.path.exists(new_filename):
            return new_filename
        counter += 1

def main():
    import sys

    # Determine input source (file or URL)
    if len(sys.argv) > 1:
        input_source = sys.argv[1]
    else:
        # Default to products.json
        input_source = 'products.json'
        print(f"No input specified. Using default: {input_source}")
        print("\n📖 Usage:")
        print("  python3 convert_to_shopify_csv.py [input] [output.csv]")
        print("\n  Where [input] can be:")
        print("    - A JSON file: products.json")
        print("    - A products API URL: https://api.example.com/products.json")
        print("    - A collection URL: https://store.com/collections/shoes")
        print("         (automatically converts to /products.json endpoint)")
        print("\n  If [output.csv] is omitted, auto-generates filename")
        print("  If output file exists, auto-increments (e.g., output_1.csv, output_2.csv)")
        print("\n  💡 Tip: For URLs with query params, use quotes:")
        print("     python3 convert_to_shopify_csv.py \"https://store.com/collections/new?page=1\"")

    if len(sys.argv) > 2:
        output_file = sys.argv[2]
        # Check if file exists and auto-increment if needed
        output_file = get_unique_filename(output_file)
    else:
        # Generate output filename based on input
        if is_url(input_source):
            # For URLs, use a generic name or extract from URL path
            url_path = urlparse(input_source).path
            if url_path and url_path != '/':
                base_name = os.path.basename(url_path).replace('.json', '').replace('/', '_')
                if not base_name:
                    base_name = 'url_products'
            else:
                base_name = 'url_products'
        else:
            base_name = os.path.splitext(os.path.basename(input_source))[0]

        output_file = f'{base_name}_shopify_import.csv'
        output_file = get_unique_filename(output_file)

    # Load products
    source_type = "URL" if is_url(input_source) else "file"
    print(f"\n🔄 Loading products from {source_type}: {input_source}")
    products = load_products(input_source)

    if not products:
        print(f"❌ No products found in {input_source}.")
        if is_url(input_source):
            print("Please check the URL is accessible and returns valid JSON.")
        else:
            print("The file might be empty or have invalid JSON format.")
        return

    print(f"✅ Loaded {len(products)} products from {source_type}")

    # Convert to CSV
    row_count = convert_to_shopify_csv(products, output_file)

    print(f"\n✅ Successfully created {output_file} with {row_count} rows")
    print(f"Products processed: {len(products)}")

    # Show summary
    total_variants = sum(len(p.get('variants', [])) for p in products)
    total_images = sum(len(p.get('images', [])) for p in products)
    print(f"Total variants: {total_variants}")
    print(f"Total images: {total_images}")

if __name__ == "__main__":
    main()
