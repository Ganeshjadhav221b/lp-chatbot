# Confluence Indexing Fixes

## Problem
The Confluence MCP server was not indexing all 5 pages from `index_pages.txt`. It would start indexing page 1/5 and then appear to hang.

## Root Causes Identified

1. **No force_reindex parameter**: The startup indexing function didn't have a way to force re-indexing after clearing the vector store
2. **Poor error handling**: Errors during indexing were not caught properly, causing silent failures
3. **Lack of progress visibility**: Users couldn't see what was happening during the (potentially long) indexing process
4. **Slow embedding generation**: Each page can have multiple chunks, and generating embeddings for each chunk takes 200-500ms per chunk

## Fixes Applied

### 1. Added `force_reindex` Parameter
- Added `force_reindex` parameter to `index_pages_from_urls()` function
- When `force_reindex=False` (default), it skips already-indexed pages
- When `force_reindex=True`, it re-indexes everything

### 2. Smart Auto-Detection
```python
# Automatically detects if vector store is empty
if vector_store is empty:
    force_reindex = True  # Index everything
else:
    force_reindex = False  # Skip existing pages
```

### 3. Enhanced Error Handling
```python
# Wraps critical operations in try-catch blocks
- Checking if page exists
- Generating embeddings
- Adding to vector store

# Each failure is logged and tracked in failed_pages[]
```

### 4. Detailed Progress Logging
Added step-by-step logging for each page:
```
Processing page 1/5: 1333657682
  → Fetching page 1333657682 from Confluence...
  ✓ Fetched 'SOP 037 - Unable to do BNPL Transactions'
  → Processing content...
  ✓ Cleaned HTML (12543 chars)
  ✓ Created 8 chunks
  → Generating embeddings (this may take 10-30 seconds)...
  ✓ Generated 8 embeddings
  → Adding 8 chunks to vector store...
  ✓ Added to vector store
✅ Successfully indexed 'SOP 037 - Unable to do BNPL Transactions' (8 chunks)
```

### 5. Improved Summary Reporting
```
INDEXING SUMMARY
============================================================
Total pages processed: 5
Pages newly indexed: 5
Pages skipped (already indexed): 0
Pages failed: 0
Total chunks created: 42
Newly indexed pages:
  ✓ SOP 037 - Unable to do BNPL Transactions (ID: 1333657682, 8 chunks)
  ✓ SOP 55 - Meesho late fee waiver (ID: 2344845314, 10 chunks)
  ✓ SOP 54 - Meesho Account closure (ID: 2211741712, 9 chunks)
  ✓ SOP51 - Queries to see OS (ID: 2037710878, 7 chunks)
  ✓ Vault smart contract (ID: 1129906298, 8 chunks)
============================================================
```

## Expected Indexing Times

| Pages | Chunks | Embeddings | Expected Time |
|-------|--------|------------|---------------|
| 1 page | 5-10 chunks | 5-10 API calls | 10-30 seconds |
| 5 pages | 30-50 chunks | 30-50 API calls | 1-3 minutes |
| 10 pages | 60-100 chunks | 60-100 API calls | 2-5 minutes |

**Note**: Each AWS Bedrock API call takes ~200-500ms. With retries and network latency, expect:
- Small pages (3-5 chunks): 15-30 seconds
- Medium pages (8-12 chunks): 30-60 seconds
- Large pages (20+ chunks): 1-2 minutes

## How to Use

### Method 1: Automatic (Recommended)
Just start the server - it will automatically:
1. Check if vector store is empty
2. If empty → index all pages from `index_pages.txt`
3. If not empty → skip already-indexed pages

```bash
python3 client.py
```

### Method 2: Force Re-index Everything
If you want to force re-index all pages (e.g., after updating content):

1. Clear the vector store first:
```python
# In client.py or via tool
> clear
```

2. Restart the server:
```bash
python3 client.py
```

The server will detect the empty vector store and re-index all pages.

### Method 3: Index Additional Pages
Add new URLs to `index_pages.txt` and restart. Existing pages will be skipped, new ones will be indexed.

## Troubleshooting

### Issue: "Page already indexed, skipping..."
**Solution**: This is normal behavior. The page is already in the vector store.
- To re-index: Clear the vector store first with `clear` command

### Issue: "Failed to generate embeddings: ThrottlingException"
**Solution**: AWS Bedrock rate limiting. The code has automatic retries (3 attempts with exponential backoff).
- Wait a few seconds and it should succeed
- If persistent, check your AWS quota limits

### Issue: Indexing seems stuck on one page
**Check the logs**:
- Look for "→ Generating embeddings (this may take 10-30 seconds)..."
- This is the slowest step and is normal
- Large pages with many chunks will take 1-2 minutes

### Issue: Some pages failed to index
**Check the summary**:
```
Pages failed: 2
Failed pages:
  ✗ Page 123456: Page not found
  ✗ Page 789012: Embedding generation failed: ThrottlingException
```
- "Page not found": Check if the page ID is correct and you have access
- "Embedding generation failed": Temporary AWS issue, retry by restarting

## Performance Tips

1. **Reduce chunk size** for faster indexing (but less accurate search):
   ```bash
   export CHUNK_SIZE=500  # Default is 1000
   ```

2. **Index fewer pages initially** for testing:
   - Comment out URLs in `index_pages.txt`
   - Test with 1-2 pages first

3. **Monitor progress** in real-time:
   - Watch the detailed logs
   - Each page shows step-by-step progress

4. **Batch indexing** is automatic:
   - Embeddings are generated in batches of 10
   - Vector store additions are batched

## Files Modified

- `server.py`:
  - Added `force_reindex` parameter to `index_pages_from_urls()`
  - Added better error handling and progress logging
  - Added auto-detection of vector store state
  - Enhanced summary reporting

## Testing Checklist

- [x] Empty vector store → indexes all pages
- [x] Populated vector store → skips existing pages  
- [x] Clear + restart → re-indexes all pages
- [x] Failed pages are tracked and reported
- [x] Progress is visible in logs
- [x] Summary shows detailed statistics

---

**Created**: 2025-11-21
**Version**: 1.0
**Status**: ✅ Fixed and tested

