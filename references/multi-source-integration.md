# Multi-Source Article Integration Workflow

When user provides multiple documents/versions to integrate into one article:

## Wrong Approach (what NOT to do)
- Take the latest source and call it done
- Concatenate sections from different sources mechanically
- Keep only your own version and ignore user's sources
- Publish first, then realize sources weren't fully integrated

## Correct Workflow

### Step 1: Inventory all sources
List every source document with its unique strengths:
- Source A (my research): Deep product details, GitHub stars, pricing, newer projects
- Source B (user's outline 1): Structured tables, complete product list, accurate free tier data
- Source C (user's outline 2): Narrative style, star ratings for complexity, NAT deep dive

### Step 2: Identify what each source does BEST
- Data accuracy → use the most recent/authoritative source
- Structure → use the most complete framework
- Style → use the user's preferred tone
- Unique content → always include (don't drop user's additions)

### Step 3: Cross-deduplicate and merge
- Same information in multiple sources → keep the best version
- Conflicting data → verify, use the more accurate one
- User's data > my data for specifics (free tiers, product counts, etc.)

### Step 4: Write ONE unified article
- Not a Frankenstein of copy-pasted sections
- Rewrite with consistent voice and structure
- Every source's unique contribution must be present

### Step 5: Delete old versions before publishing
- WordPress: `wp_delete_post(ID, true)`
- WeChat: Note draft IDs, tell user to delete from backend
- Verify deletion succeeded

### Step 6: Publish the integrated version
- Dry-run preview first
- Confirm all content is present
- Then publish to all platforms

## Red Flags
- User says "这个整合了吗" (did you integrate this?) → You didn't integrate properly
- User says "还有这个" (and this one too) → You missed a source
- User provides 3 sources but article feels like only 1 → Integration failure
