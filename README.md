# FitFindr: Multi-Tool AI Agent for Secondhand Fashion

A sophisticated agent that helps users find secondhand clothing pieces, evaluate fit against their existing wardrobe, and generate Instagram-ready outfit descriptions. The agent orchestrates multiple tools in a conditional planning loop that responds dynamically to search results and user intent.

## Table of Contents

- [Tool Inventory](#tool-inventory)
- [Planning Loop Architecture](#planning-loop-architecture)
- [State Management](#state-management)
- [Error Handling Strategy](#error-handling-strategy)
- [Specification Reflection](#specification-reflection)
- [AI Usage](#ai-usage)
- [Getting Started](#getting-started)
- [Demo](#demo)

---

## Tool Inventory

### 1. `search_listings(description, size, max_price)`

**Purpose:** Searches a mock secondhand clothing dataset and returns matching items that meet the user's criteria.

**Inputs:**

- `description` (str): Keywords describing the item to find (e.g., "denim jacket", "vintage blouse")
- `size` (str): Size filter—"S", "M", "L", "XL", etc., or "ANY" for no filter
- `max_price` (float): Maximum price budget in dollars

**Outputs:**

```python
{
    "success": bool,                    # Whether search executed successfully
    "matches": List[Dict],              # List of matching items
    "count": int,                       # Number of matches found
    "error": Optional[str],             # Error description if applicable
    "message": str,                     # Human-readable summary
    "suggestions": Optional[List[str]]  # Fallback suggestions if no matches
}
```

**Example Output:**

```python
{
    "success": True,
    "matches": [
        {
            "id": "L001",
            "name": "Vintage Denim Jacket",
            "category": "outerwear",
            "size": "M",
            "price": 35.00,
            "color": "medium blue",
            "condition": "excellent",
            "description": "Classic 90s denim jacket with minimal wear.",
            "style_tags": ["vintage", "casual", "minimalist"]
        }
    ],
    "count": 1,
    "error": None,
    "message": "Found 1 matching item(s) for 'denim jacket'."
}
```

---

### 2. `suggest_outfit(new_item, wardrobe)`

**Purpose:** Given a found item and the user's existing wardrobe, generates 1–3 outfit combinations that pair the new piece with items they already own.

**Inputs:**

- `new_item` (Dict): A complete clothing item dictionary (returned from `search_listings`)
- `wardrobe` (List[str]): User's existing wardrobe items as a list of item names (e.g., `["white t-shirt", "black jeans", "sneakers"]`)

**Outputs:**

```python
{
    "success": bool,               # Whether outfits were generated
    "outfits": List[Dict],         # List of outfit suggestions
    "error": Optional[str],        # Error message if applicable
    "message": str                 # Human-readable summary
}
```

Each outfit in the `outfits` list contains:

```python
{
    "name": str,                   # Outfit name (e.g., "Casual Day Look")
    "items": List[str],            # Combined list of wardrobe items + new item
    "occasion": str,               # When to wear it (e.g., "casual", "dinner/event")
    "vibe": str,                   # Overall aesthetic (e.g., "relaxed and effortless")
    "reasoning": str               # Why this combination works
}
```

**Example Output:**

```python
{
    "success": True,
    "outfits": [
        {
            "name": "Casual Day Look",
            "items": ["Vintage Denim Jacket", "white t-shirt", "black jeans"],
            "occasion": "casual",
            "vibe": "relaxed and effortless",
            "reasoning": "Pairs the Vintage Denim Jacket with basics for an everyday look."
        },
        {
            "name": "Elevated Look",
            "items": ["Vintage Denim Jacket", "gray sweater", "denim shorts", "brown belt"],
            "occasion": "dinner/event",
            "vibe": "polished and put-together",
            "reasoning": "The Vintage Denim Jacket elevated with layering and accessories."
        }
    ],
    "error": None,
    "message": "Generated 2 outfit suggestion(s) featuring the Vintage Denim Jacket."
}
```

---

### 3. `create_fit_card(outfit, new_item)`

**Purpose:** Generates a short, shareable Instagram-style description of a complete outfit with styling tips and hashtags.

**Inputs:**

- `outfit` (Dict): A complete outfit dictionary from `suggest_outfit`
- `new_item` (Dict): The new clothing item dictionary (for context and styling advice)

**Outputs:**

```python
{
    "success": bool,                   # Whether card was created
    "card": str,                       # The Instagram-ready caption/description
    "hashtags": List[str],             # Relevant hashtags
    "styling_tips": List[str],         # 2 specific styling recommendations
    "error": Optional[str],            # Error message if applicable
    "message": str                     # Human-readable summary
}
```

**Example Output:**

```python
{
    "success": True,
    "card": "Found this Vintage Denim Jacket at my local thrift store and had to share! 🎉\n\nPaired with my basics for that perfect balance.\n\nDrop your thrift finds below! 👇",
    "hashtags": ["#thriftfindr", "#secondhandfashion", "#casuallook", "#vintage", "#minimalist", "#sustainable", "#thriftwithme"],
    "styling_tips": [
        "Tuck the Vintage Denim Jacket for a more polished look",
        "The medium blue color pairs great with earth tones"
    ],
    "error": None,
    "message": "Fit card generated successfully! Ready to share 📸"
}
```

---

## Planning Loop Architecture

The agent uses a **conditional, dynamic planning loop** that decides which tools to call based on user intent and prior results. This is NOT a fixed sequence—each step depends on what came before.

### Loop Logic (Pseudocode)

```
1. PARSE USER INTENT from natural language query
   ├─ Detect keywords: "find/search" → search intent
   ├─ Detect keywords: "outfit/wear/pair" → suggest intent
   ├─ Detect keywords: "fit card/share" → generate intent
   └─ Default → full workflow

2. ROUTE CONDITIONALLY based on intent
   │
   ├─ IF intent == "search"
   │  └─ CALL search_listings(extracted_description, size, price)
   │     ├─ IF no matches found
   │     │  └─ TRY broader search with "ANY" size and higher budget
   │     └─ STORE selected item in session state
   │
   ├─ IF intent == "suggest"
   │  └─ FIRST search for item (if no item yet)
   │     └─ THEN call suggest_outfit(found_item, wardrobe)
   │        └─ STORE outfits in session state
   │
   ├─ IF intent == "generate_card"
   │  ├─ SEARCH for item
   │  ├─ SUGGEST outfits with found item
   │  └─ THEN call create_fit_card(outfit, new_item)
   │     └─ STORE final card in session state
   │
   └─ IF intent == "full_workflow" (default)
      ├─ EXECUTE search → suggest → generate_card sequentially
      └─ STORE results at each phase

3. HANDLE FAILURES at each phase
   ├─ Search fails → try broader parameters
   ├─ No results → inform user and suggest alternatives
   ├─ Suggest fails → use default wardrobe
   └─ Card generation fails → return error with guidance

4. RETURN formatted response containing:
   ├─ All workflow phases executed
   ├─ Results at each phase
   └─ Final shareable output
```

### Example: User Says "Find me a denim jacket under $40, suggest outfits, and make a fit card"

```
1. Parse: Detects "find" (search), "suggest" (outfit), "fit card" (generate)
   → Intent = "full_workflow"

2. Route to full workflow:

   Phase 1: SEARCH
   ├─ Extract: description="denim jacket", size="ANY", max_price=$40
   ├─ Call: search_listings("denim jacket", "ANY", 40.0)
   ├─ Result: Found 1 match
   └─ State update: selected_item = {id: L001, name: "Vintage Denim Jacket", ...}

   Phase 2: SUGGEST
   ├─ Call: suggest_outfit(selected_item, user_wardrobe)
   ├─ Result: Generated 2 outfits (Casual + Elevated)
   └─ State update: generated_outfits = [outfit1, outfit2]

   Phase 3: GENERATE
   ├─ Call: create_fit_card(generated_outfits[0], selected_item)
   ├─ Result: Instagram-ready caption with hashtags
   └─ State update: final_card = "Found this Vintage Denim Jacket..."

3. Return all three phases + final formatted result
```

---

## State Management

### Session State Object

Each agent execution creates an `AgentSession` that maintains context across all tool calls:

```python
@dataclass
class AgentSession:
    session_id: str              # Unique identifier for this conversation
    user_query: str              # Original user question
    wardrobe: List[str]          # User's existing wardrobe items
    search_results: List[Dict]   # All items returned from search
    selected_item: Dict          # The specific item chosen from search
    generated_outfits: List[Dict]# All outfit suggestions created
    final_card: str              # Final fit card description
    conversation_history: List   # Full conversation transcript
    current_phase: AgentPhase    # Current execution phase
```

### Data Flow Between Tools

```
User Query
    ↓
Agent parses intent & initializes session
    ↓
[PHASE 1] search_listings()
    ├─ Input: description, size, max_price (extracted from query)
    └─ Output: search_results[] → stored in session
    ↓
[PHASE 2] suggest_outfit()
    ├─ Input: selected_item (from session), wardrobe (from session)
    └─ Output: generated_outfits[] → stored in session
    ↓
[PHASE 3] create_fit_card()
    ├─ Input: outfit (from session), new_item (from session)
    └─ Output: final_card → stored in session
    ↓
Return formatted response with all phases
```

### State Persistence Example

```python
# Phase 1 - Search
session.selected_item = search_results[0]  # Store found item

# Phase 2 - Suggest
# ↓ Reuse: suggest_outfit(session.selected_item, session.wardrobe)
session.generated_outfits = suggestions

# Phase 3 - Generate
# ↓ Reuse: create_fit_card(session.generated_outfits[0], session.selected_item)
session.final_card = card_text
```

---

## Error Handling Strategy

Each tool implements specific error handling:

### 1. `search_listings` Error Handling

**Scenarios and Responses:**

| Error Scenario              | Trigger                   | Response                                                                           |
| --------------------------- | ------------------------- | ---------------------------------------------------------------------------------- |
| **Empty description**       | `len(description) < 2`    | Return error: "Please provide a more specific description (at least 2 characters)" |
| **Negative price**          | `max_price < 0`           | Return error: "Maximum price must be a positive number"                            |
| **No matches found**        | Search returns empty list | Agent triggers FALLBACK: retry with broader parameters ("ANY" size, $100 budget)   |
| **Exception during search** | Unexpected error          | Catch exception, return error with stack trace                                     |

**Concrete Example from Testing:**

```python
# Test case: No matching items
result = search_listings("holographic unicorn jacket", "M", 30.0)

# Response:
{
    "success": True,
    "matches": [],
    "count": 0,
    "error": None,
    "message": "No items found matching 'holographic unicorn jacket' in size M under $30. Try: broader keywords, different size, or higher budget.",
    "suggestions": ["Try searching 'vintage' or 'casual'", "Expand your budget", "Use size 'ANY'"]
}

# Agent's fallback:
# Informs user: "No results found. Let me try a broader search..."
# Calls: search_listings("holographic unicorn jacket", "ANY", 100.0)
```

### 2. `suggest_outfit` Error Handling

**Scenarios and Responses:**

| Error Scenario                  | Trigger                          | Response                                                          |
| ------------------------------- | -------------------------------- | ----------------------------------------------------------------- |
| **Invalid item format**         | `new_item` is None or not a dict | Return error: "New item must be a valid clothing item dictionary" |
| **Empty wardrobe**              | `wardrobe` is empty              | Use DEFAULT SAMPLE WARDROBE (predefined basic items)              |
| **Exception during generation** | Unexpected error                 | Catch and return error with message                               |

**Concrete Example from Testing:**

```python
# Test case: Empty wardrobe
suggest_outfit(item={"name": "Vintage Jacket", ...}, wardrobe=[])

# Logic:
if not wardrobe or len(wardrobe) == 0:
    wardrobe = SAMPLE_WARDROBE  # ["white sneakers", "black jeans", "white t-shirt", ...]

# Response:
{
    "success": True,
    "outfits": [
        {
            "name": "Casual Day Look",
            "items": ["Vintage Jacket", "white sneakers", "black jeans"],
            ...
        }
    ],
    "message": "Generated 2 outfit suggestion(s) featuring the Vintage Jacket. (Using default wardrobe items)"
}
```

### 3. `create_fit_card` Error Handling

**Scenarios and Responses:**

| Error Scenario                  | Trigger                          | Response                                            |
| ------------------------------- | -------------------------------- | --------------------------------------------------- |
| **Invalid outfit format**       | `outfit` is None or not a dict   | Return error: "Outfit must be a valid dictionary"   |
| **Invalid item format**         | `new_item` is None or not a dict | Return error: "New item must be a valid dictionary" |
| **Missing key data**            | outfit missing "name" or "vibe"  | Use default fallback values                         |
| **Exception during generation** | Unexpected error                 | Catch and return error                              |

**Concrete Example from Testing:**

```python
# Test case: Generated card is always unique
outfit1 = {"name": "Casual", "items": [...], "vibe": "relaxed", "occasion": "casual"}
outfit2 = {"name": "Casual", "items": [...], "vibe": "relaxed", "occasion": "casual"}

card1 = create_fit_card(outfit1, item)["card"]
card2 = create_fit_card(outfit2, item)["card"]

print(card1 == card2)  # False! (Each call randomizes phrases)

# Card1: "Found this Vintage Denim Jacket at my local thrift store and had to share! 🎉
#         Paired with my basics for an everyday look.
#         Drop your thrift finds below! 👇"

# Card2: "New thrift score! This Vintage Denim Jacket is now my favorite piece 💫
#         The medium blue color matches everything in my wardrobe!
#         Who else is obsessed with vintage fashion?"
```

---

## Specification Reflection

### ✅ One Way the Spec Helped

**What helped:** The three explicit tool signatures (`search_listings`, `suggest_outfit`, `create_fit_card`) with clear parameter names and return types provided a solid foundation. This eliminated ambiguity about what each tool should do and made implementation straightforward. The requirement to "handle the case where no matches are found" specifically guided the fallback logic design.

### ⚠️ One Way Implementation Diverged and Why

**Divergence:** The spec says tools "return matching items" (singular focused output), but the implementation uses structured objects (`ClothingItem` dataclass) with richer metadata (condition, style_tags, id) beyond the minimum requirement.

**Why:** This decision was made because:

1. **Real data needs context** — In a real thrift system, condition and price are critical to the user's decision
2. **Better outfit suggestions** — Style tags enable smarter pairing logic (e.g., recognizing "vintage" items that go together)
3. **Fit card uniqueness** — Rich metadata (color, tags) lets `create_fit_card` produce varied, contextual descriptions instead of generic ones

The richer data structure makes the agent more useful without violating the spec's core requirement.

---

## AI Usage

### Instance 1: Planning Loop Conditional Logic

**What I directed the AI to do:**  
I asked the AI to design a planning loop that makes conditional decisions about which tools to call, rather than calling them sequentially. I specifically requested that the loop "respond to what it receives" and show decision points.

**What I revised:**  
The initial implementation tried a simple if/else chain for intents. I revised it to:

- Add explicit phase tracking (`AgentPhase` enum) to show state transitions
- Implement fallback logic within `_handle_search_intent()` that retries with broader parameters
- Add parameter extraction (`_extract_description()`, `_extract_size()`) so the agent actually learns from the user query rather than just routing

**Result:**  
The planning loop now demonstrates clear conditional routing that adapts to search results (if no matches → try again with broader params).

### Instance 2: Error Handling Strategy

**What I directed the AI to do:**  
I asked for error handling that "communicates to the user and either tries a fallback strategy or asks for more information" — avoiding silent failures.

**What I revised:**  
The initial version had try/catch blocks but returned cryptic error messages. I revised it to:

- Return structured responses with both `success` bool and human-readable `message`
- Add `suggestions` field in `search_listings` to guide the user toward better queries
- Implement actual fallback logic (broader search when no matches) rather than just returning an error
- Add condition checks before tool execution (e.g., empty wardrobe in `suggest_outfit` uses `SAMPLE_WARDROBE` instead of failing)

**Result:**  
Each tool now gracefully handles its failure modes with either a fallback action or clear guidance to the user.

### Instance 3: State Management Across Tools

**What I directed the AI to do:**  
I asked the AI to design a session state system that persists information between tool calls so "information returned by one tool [is] available to subsequent tools."

**What I revised:**  
The initial approach used simple variable assignment. I revised it to:

- Create the `AgentSession` dataclass that holds ALL state in one place
- Make the session persist through all phases (not recreated for each tool call)
- Document data flow explicitly showing which tool outputs become inputs to the next tool
- Add `conversation_history` to enable future multi-turn interactions

**Result:**  
State management is now explicit and documentable—anyone reading the code can see exactly what gets passed between tools.

---

## Getting Started

### Prerequisites

- Python 3.7+
- No external dependencies (uses only standard library)

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/fitfindr.git
cd fitfindr

# No installation needed—ready to run!
```

### Running the Agent

```bash
# Run the demo (full workflow example)
python fitfindr_agent.py

# Use the agent in your own code
from fitfindr_agent import FitFindrAgent, SAMPLE_WARDROBE

agent = FitFindrAgent()
result = agent.execute_planning_loop(
    user_query="Find me a denim jacket under $40",
    wardrobe=SAMPLE_WARDROBE
)

# Access results
for phase in result["workflow_phases"]:
    print(f"Phase: {phase['phase']}")
    print(f"Result: {phase['result']}")
```

---

## Demo

### Running the Full Workflow Demo

```bash
python fitfindr_agent.py
```

**Output:**

```
======================================================================
FitFindr: Multi-Tool AI Agent for Secondhand Fashion Discovery
======================================================================

👤 USER: Find me a denim jacket in size M under $40, then suggest outfits and create a fit card

🤖 AGENT WORKFLOW:

--- Phase 1: SEARCH ---
Parameters: {'description': 'denim jacket', 'size': 'M', 'max_price': 40.0}
Items found: 1
Selected: Vintage Denim Jacket - $35.0 (excellent)

--- Phase 2: SUGGEST ---
Item: Vintage Denim Jacket
Outfits generated: 2
  • Casual Day Look: relaxed and effortless
  • Elevated Look: polished and put-together

--- Phase 3: GENERATE_CARD ---
Outfit: Casual Day Look
Fit Card Preview:
  Found this Vintage Denim Jacket at my local thrift store and had to share! 🎉

  Paired with my basics for that perfect balance.

  Drop your thrift finds below! 👇
  Hashtags: #thriftfindr #secondhandfashion #casuallook #vintage #minimalist #sustainable #thriftwithme

======================================================================
📋 FINAL RESULT:
======================================================================

✅ **Search Complete**
Found item: Vintage Denim Jacket
Price: $35.0
Condition: excellent

✅ **Outfits Suggested**
- Casual Day Look: Pairs the Vintage Denim Jacket with basics for an everyday look.
- Elevated Look: The Vintage Denim Jacket elevated with layering and accessories.

✅ **Fit Card Generated**
Found this Vintage Denim Jacket at my local thrift store and had to share! 🎉

Paired with my basics for that perfect balance.

Drop your thrift finds below! 👇
```

---

## Architecture Diagram

```
User Query
    ↓
┌─────────────────────────┐
│   Intent Parser         │  (Find keywords: search, outfit, fit card)
├─────────────────────────┤
│   Route to Handler      │  (Conditional logic selects path)
├─────────────────────────┤
│   Phase 1: Search       │
│  [search_listings()]    │  Input: description, size, price
│   Fallback: broader     │  Output: item list → session state
├─────────────────────────┤
│   Phase 2: Suggest      │
│  [suggest_outfit()]     │  Input: item + wardrobe from session
│   Fallback: default     │  Output: outfits → session state
├─────────────────────────┤
│   Phase 3: Generate     │
│  [create_fit_card()]    │  Input: outfit + item from session
│   Fallback: basic card  │  Output: shareable text → session state
├─────────────────────────┤
│ Format & Return Result  │
└─────────────────────────┘
```

---

## Files Included

- `fitfindr_agent.py` — Main agent implementation (tools, planning loop, state management)
- `planning.md` — Project planning document
- `README.md` — This file
- (Optional) `test_demo.py` — Test cases for each tool

---

## License

This project is part of the CodePath AI 201 curriculum.
