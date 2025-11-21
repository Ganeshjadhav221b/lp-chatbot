# Index Specific Confluence Pages

Instead of indexing entire Confluence spaces, you can now index only specific pages you care about!

## 🎯 Use Cases

- Index only important documentation pages
- Index pages from multiple spaces without indexing everything
- Create a curated knowledge base
- Faster indexing (only process what you need)
- Lower costs (fewer embeddings to generate)

---

## 📝 Method 1: Command Line (Quick - for 1-5 URLs)

Index specific pages directly from command line:

```bash
python3 client.py index-pages \
  "https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/1998290973/Core+BNPL+KT" \
  "https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/123456789/Another-Page"
```

**Pros:**
- ✅ Quick and simple
- ✅ Good for 1-5 URLs

**Cons:**
- ❌ Tedious for many URLs
- ❌ Hard to manage long URLs

---

## 📂 Method 2: Text File (Recommended - for 10+ URLs)

### Step 1: Create or edit `index_pages.txt`

Open the file and add your Confluence page URLs (one per line):

```txt
# Confluence Pages to Index
# Lines starting with # are comments

# Core BNPL Documentation
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/1998290973/Core+BNPL+KT
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/123456789/BNPL-API-Guide

# Payment Processing
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/987654321/Payment-Gateway
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/555666777/Refund-Process

# Security & Compliance
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/111222333/Security-Policy
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/444555666/Compliance-Guide

# Architecture
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/777888999/System-Architecture
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/222333444/Database-Schema

# Troubleshooting
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/888999000/Common-Issues
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/999000111/FAQ
```

### Step 2: Run the indexer

```bash
python3 index_pages.py
```

Or specify a custom file:

```bash
python3 index_pages.py my_urls.txt
```

**Pros:**
- ✅ Easy to manage many URLs
- ✅ Can add comments and organize
- ✅ Can version control the file
- ✅ Easy to share with team

---

## 🔍 Method 3: Using Page IDs (Advanced)

If you already have page IDs (extracted from URLs or API):

```bash
python3 client.py
```

Then in interactive mode:
```
> Index these specific pages using page IDs: ["1998290973", "123456789", "987654321"]
```

---

## 📖 How to Get Confluence Page URLs

### Option 1: From Browser
1. Open the page in Confluence
2. Copy the URL from address bar
3. Example: `https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/1998290973/Core+BNPL+KT`

### Option 2: From Confluence Search
1. Search for pages in Confluence
2. Right-click → "Copy link"
3. Paste into your `index_pages.txt`

### Option 3: Extract Page ID from URL
URL format: `https://domain.atlassian.net/wiki/spaces/SPACE/pages/PAGE_ID/Page-Title`

The PAGE_ID is the number after `/pages/`

---

## ⚡ Quick Examples

### Example 1: Index 10 important pages

**Create `index_pages.txt`:**
```txt
# Top 10 Most Important Pages
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/1998290973/Core+BNPL+KT
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/123456/API-Guide
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/234567/Setup-Guide
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/345678/Architecture
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/456789/Database
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/567890/Security
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/678901/Deployment
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/789012/Testing
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/890123/Troubleshooting
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/901234/FAQ
```

**Run:**
```bash
python3 index_pages.py
```

**Expected output:**
```
Found 10 URLs to index
  1. https://payufin.atlassian.net/...
  2. https://payufin.atlassian.net/...
  ...
✓ Indexing complete!
Pages indexed: 10
Total chunks: 45
```

---

### Example 2: Mix pages from different spaces

```txt
# Pages from multiple spaces

# From ALPHA space
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/123/BNPL

# From BETA space
https://payufin.atlassian.net/wiki/spaces/BETA/pages/456/Payments

# From DOCS space
https://payufin.atlassian.net/wiki/spaces/DOCS/pages/789/Guide
```

---

## 🔄 Re-indexing Pages

To update already-indexed pages (when content changes):

```bash
# The system automatically re-indexes if you run again
python3 index_pages.py

# Or with force_reindex flag in interactive mode:
python3 client.py
> Re-index these pages with force_reindex=true: [list of URLs]
```

---

## 📊 Verify What's Indexed

After indexing, check what's in your database:

```bash
python3 client.py
```

Then:
```
> stats

# Shows:
# - Total chunks: 45
# - Unique pages: 10
# - Spaces: ALPHA, BETA, DOCS
```

---

## 🆚 When to Use What?

| Scenario | Best Method |
|----------|-------------|
| Testing (1-2 pages) | Command line |
| Curated list (10-50 pages) | Text file |
| Entire space | `index SPACE` |
| Mix of both | Text file + space indexing |

---

## 💡 Pro Tips

1. **Organize by category** - Use comments in your text file
2. **Version control** - Commit `index_pages.txt` to git
3. **Team sharing** - Share the file with your team
4. **Update regularly** - Re-run when docs change
5. **Test first** - Try with 2-3 pages before indexing all

---

## ❓ Troubleshooting

**Problem:** "Could not extract page ID from URL"
- **Solution:** Check URL format, should contain `/pages/NUMBER/`

**Problem:** "Page not found"
- **Solution:** Ensure you have access to the page
- Check the URL is correct
- Verify your API token has permissions

**Problem:** "No content to index"
- **Solution:** Page might be empty
- Check the page has actual content

---

## 📚 Full Example Workflow

```bash
# 1. Create your list of important pages
cat > my_pages.txt << 'EOF'
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/1998290973/Core+BNPL+KT
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/123456/API-Docs
https://payufin.atlassian.net/wiki/spaces/ALPHA/pages/789012/Security
EOF

# 2. Index them
python3 index_pages.py my_pages.txt

# 3. Query your indexed pages
python3 client.py

# 4. Ask questions
> What is BNPL?
> How does the API work?
> What are the security requirements?
```

---

## 🎉 Summary

You now have 3 flexible ways to index Confluence pages:

1. ✅ **Entire space**: `python3 client.py index ALPHA 10`
2. ✅ **Specific pages (CLI)**: `python3 client.py index-pages URL1 URL2`
3. ✅ **Specific pages (file)**: `python3 index_pages.py` (reads `index_pages.txt`)

Choose the method that fits your workflow best!


