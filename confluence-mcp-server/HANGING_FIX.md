# Fix for Indexing Hanging After HTML Cleaning

## Problem
The indexing process was getting stuck after "✓ Cleaned HTML (5371 chars)" and not progressing to the chunking step.

## Root Causes

1. **Log Buffering**: Python was buffering log output, so we couldn't see if the chunking step was actually executing
2. **Potential Infinite Loop**: The `chunk_text()` function had a potential for infinite loops in edge cases
3. **Lack of Visibility**: No log message immediately before calling `chunk_text()`, so we couldn't tell if execution reached that point
4. **No Error Handling**: If chunking failed, there was no try-catch to log the error

## Fixes Applied

### 1. Added Explicit Log Flushing
```python
import sys
sys.stdout.flush()
sys.stderr.flush()
```
Forces immediate output of log messages so you can see progress in real-time.

### 2. Enhanced Logging Around Chunking
**Before:**
```python
# Clean HTML content
clean_content = utility.clean_html(page['content'])
logger.info(f"  ✓ Cleaned HTML ({len(clean_content)} chars)")

# Chunk the content
chunks = utility.chunk_text(clean_content, CHUNK_SIZE, CHUNK_OVERLAP)
```

**After:**
```python
# Clean HTML content
try:
    clean_content = utility.clean_html(page['content'])
    logger.info(f"  ✓ Cleaned HTML ({len(clean_content)} chars)")
except Exception as e:
    logger.error(f"  ✗ Failed to clean HTML: {e}")
    failed_pages.append(...)
    continue

# Chunk the content
try:
    logger.info(f"  → Chunking text (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
    sys.stdout.flush()
    
    chunks = utility.chunk_text(clean_content, CHUNK_SIZE, CHUNK_OVERLAP)
    
    logger.info(f"  ✓ Created {len(chunks)} chunks")
    sys.stdout.flush()
except Exception as e:
    logger.error(f"  ✗ Failed to chunk text: {e}")
    logger.error(f"  Traceback: {traceback.format_exc()}")
    failed_pages.append(...)
    continue
```

### 3. Infinite Loop Protection in chunk_text()
Added safeguards to prevent infinite loops:

```python
max_iterations = text_length // (chunk_size - overlap) + 10  # Safety limit
iteration = 0

while start < text_length and iteration < max_iterations:
    iteration += 1
    # ... chunking logic ...
    
    # Ensure we always advance at least 1 character
    new_start = max(start + 1, end - overlap)
    if new_start <= start:  # Safety check
        new_start = start + chunk_size // 2
    
    start = new_start
```

### 4. Better Edge Case Handling
- Check for empty or whitespace-only text at start
- Use `min()` to ensure `end` never exceeds `text_length`
- Always advance at least 1 character to prevent stalling
- Added iteration counter with max limit

## What You'll See Now

### Successful Chunking:
```
  ✓ Cleaned HTML (5371 chars)
  → Chunking text (size=1000, overlap=200)...
  ✓ Created 8 chunks
  → Generating embeddings (this may take 10-30 seconds)...
```

### If Chunking Fails:
```
  ✓ Cleaned HTML (5371 chars)
  → Chunking text (size=1000, overlap=200)...
  ✗ Failed to chunk text: <error message>
  Traceback: <full stack trace>
```

### If Chunking Hits Iteration Limit:
```
  ✓ Cleaned HTML (5371 chars)
  → Chunking text (size=1000, overlap=200)...
WARNING:utility:Chunk_text hit max iterations (50), stopping early
  ✓ Created 35 chunks
```

## Testing

To test the fixes:

1. **Restart the Confluence client**:
   ```bash
   # Stop current process (Ctrl+C)
   python3 client.py
   ```

2. **Watch for the new log messages**:
   - Look for "→ Chunking text" message
   - Should appear immediately after "✓ Cleaned HTML"
   - If it hangs, you'll now see exactly where

3. **Check for errors**:
   - Any errors during chunking will now be logged with full tracebacks
   - Failed pages will be listed in the summary

## Expected Behavior

For a typical Confluence page:
- HTML cleaning: < 1 second
- Chunking: < 1 second
- Embedding generation: 10-30 seconds (slowest step)
- Vector store addition: < 1 second

If chunking takes more than 5 seconds, something is wrong and the logs should now show what it is.

## Files Modified

1. **server.py**:
   - Added try-catch around HTML cleaning
   - Added try-catch around chunking with explicit logging
   - Added explicit stdout/stderr flushing
   - Added traceback logging for errors

2. **utility.py**:
   - Added infinite loop protection to `chunk_text()`
   - Added iteration counter with max limit
   - Improved progress guarantees (always advance at least 1 char)
   - Added warning if iteration limit is hit

---

**Created**: 2025-11-21
**Version**: 1.1
**Status**: ✅ Fixed - Ready for testing

