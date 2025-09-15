# Shopify Product Import CSV Converter 🛍️

[![Python](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Shopify](https://img.shields.io/badge/platform-Shopify-96bf48.svg)](https://www.shopify.com)

A powerful Python script that converts JSON product data into Shopify-compatible CSV format for bulk product imports. Supports both local files and remote URLs with automatic filename management.

## ✨ Features

- 📁 **Local File Support**: Convert JSON files from your filesystem
- 🌐 **Smart URL Support**: Automatically detects and converts collection URLs to API endpoints
- 🔗 **Collection URL Detection**: Paste any Shopify collection page URL - auto-converts to `/products.json`
- 🔢 **Auto-increment Filenames**: Prevents overwrites with smart numbering
- 🛡️ **Robust Error Handling**: Graceful handling of network issues and invalid data
- 📊 **Comprehensive Mapping**: Full support for variants, images, and product options
- 🎯 **Shopify Optimized**: Generates CSV perfectly formatted for Shopify's import tool

## 📋 Requirements

- Python 3.6 or higher
- No external dependencies (uses Python standard library only)

## 🚀 Quick Start

### Basic Usage

```bash
# Convert local JSON file (auto-generates output filename)
python3 convert_to_shopify_csv.py products.json

# Convert from collection URL (auto-detects and adds /products.json)
python3 convert_to_shopify_csv.py "https://store.com/collections/shoes"

# Convert from direct API URL
python3 convert_to_shopify_csv.py "https://api.example.com/products.json"

# Specify custom output filename
python3 convert_to_shopify_csv.py products.json my_output.csv
```

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/shopify-csv-converter.git
cd shopify-csv-converter

# No installation needed - just run the script!
python3 convert_to_shopify_csv.py
```

## 📖 Detailed Usage

### Command Line Interface

```bash
python3 convert_to_shopify_csv.py [input] [output.csv]
```

**Parameters:**
- `[input]`: JSON file path or URL (required)
- `[output.csv]`: Output CSV filename (optional, auto-generated if omitted)

### Input Sources

#### Local Files
```bash
python3 convert_to_shopify_csv.py products.json
python3 convert_to_shopify_csv.py /path/to/products.json
```

#### URLs
```bash
# Collection page URL (auto-converts to /products.json)
python3 convert_to_shopify_csv.py "https://www.superkicks.in/collections/footwear"

# Collection with pagination
python3 convert_to_shopify_csv.py "https://store.com/collections/new-arrivals?page=2"

# Direct products.json API endpoint
python3 convert_to_shopify_csv.py "https://api.store.com/products.json"

# URL with query parameters (must be quoted in terminal)
python3 convert_to_shopify_csv.py "https://api.store.com/products.json?page=1&limit=50"
```

**Smart URL Detection**: The script automatically detects Shopify collection URLs and appends `/products.json` to fetch the product data. Supported patterns:
- `/collections/` - Standard Shopify collections
- `/products` - Product listing pages

### Auto-increment Feature

When output file exists, automatically increments filename:
- First run: `products_shopify_import.csv`
- Second run: `products_shopify_import_1.csv`
- Third run: `products_shopify_import_2.csv`

## 📊 JSON Input Format

The script expects JSON data in the following structure:

```json
{
  "products": [
    {
      "id": 9104106946811,
      "title": "Product Title",
      "handle": "product-handle",
      "body_html": "<p>Product description</p>",
      "vendor": "Brand Name",
      "product_type": "Category",
      "tags": ["tag1", "tag2", "tag3"],
      "published_at": "2025-09-11T18:34:37+05:30",
      "options": [
        {
          "name": "Size",
          "position": 1,
          "values": ["S", "M", "L", "XL"]
        }
      ],
      "variants": [
        {
          "id": 47515421966587,
          "title": "S",
          "option1": "S",
          "option2": null,
          "option3": null,
          "sku": "PROD-001-S",
          "price": "29.99",
          "compare_at_price": "39.99",
          "available": true,
          "grams": 200,
          "requires_shipping": true,
          "taxable": true
        }
      ],
      "images": [
        {
          "src": "https://cdn.example.com/image1.jpg",
          "position": 1
        }
      ]
    }
  ]
}
```

## 📤 CSV Output Format

The script generates a CSV with the following Shopify-standard columns:

- **Product Information**: Handle, Title, Body (HTML), Vendor, Type, Tags
- **Variants**: SKU, Price, Compare At Price, Inventory, Weight
- **Options**: Up to 3 product options with values
- **Images**: Image URLs with position and alt text
- **SEO**: Title and description for search engines
- **Settings**: Published status, taxable, shipping requirements

## 🔧 Advanced Features

### Smart Collection URL Detection

The script intelligently detects Shopify collection URLs and automatically converts them to the appropriate API endpoint:

```python
# Input: https://store.com/collections/shoes
# Converts to: https://store.com/collections/shoes/products.json

# Input: https://store.com/collections/new?page=2
# Converts to: https://store.com/collections/new/products.json?page=2
```

This feature works with:
- Standard Shopify collection URLs (`/collections/`)
- Alternative collection formats (`/collection/`)
- Product listing pages (`/products`)
- Preserves all query parameters for pagination and filtering

### Error Handling

The script includes comprehensive error handling for:
- Empty or malformed JSON files
- Network timeouts and HTTP errors
- Invalid URL formats
- Missing required fields
- 404 errors with automatic fallback attempts

### Performance

- Efficiently processes large product catalogs
- Streams data from URLs without loading entire response into memory
- Optimized CSV writing for large datasets

## 📝 Examples

### Example 1: E-commerce API Integration
```bash
# Fetch products from Shopify collection page (auto-converts URL)
python3 convert_to_shopify_csv.py "https://store.myshopify.com/collections/best-sellers"

# Fetch directly from products.json endpoint
python3 convert_to_shopify_csv.py "https://store.myshopify.com/products.json"

# Fetch from paginated collection
python3 convert_to_shopify_csv.py "https://store.com/collections/new-arrivals?page=3"
```

### Example 2: Batch Processing
```bash
# Process multiple files
for file in products*.json; do
    python3 convert_to_shopify_csv.py "$file"
done
```

### Example 3: Pagination Support
```bash
# Process multiple pages from a Shopify collection
for page in {1..10}; do
    python3 convert_to_shopify_csv.py "https://store.com/collections/all?page=$page" "products_page_${page}.csv"
done

# The script automatically converts to:
# https://store.com/collections/all/products.json?page=1
# https://store.com/collections/all/products.json?page=2
# etc.
```

## 🐛 Troubleshooting

### Common Issues

**"zsh: no matches found" error**
- **Solution**: Quote URLs containing special characters
```bash
# Wrong
python3 convert_to_shopify_csv.py https://api.com/products?page=1

# Correct
python3 convert_to_shopify_csv.py "https://api.com/products?page=1"
```

**Empty output file**
- Check JSON structure matches expected format
- Verify `products` key exists in JSON root
- Ensure products array is not empty

**Network errors with URLs**
- Verify URL is accessible
- Check for authentication requirements
- Ensure stable internet connection

## 📊 Output Statistics

The script provides detailed statistics after conversion:
```
✅ Successfully created products_shopify_import.csv with 284 rows
Products processed: 30
Total variants: 127
Total images: 187
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built for Shopify's CSV import format
- Inspired by the need for efficient bulk product management
- Thanks to all contributors and users

## 📞 Support

For issues, questions, or suggestions, please [open an issue](https://github.com/yourusername/shopify-csv-converter/issues) on GitHub.

---

**Made with ❤️ for e-commerce entrepreneurs**
