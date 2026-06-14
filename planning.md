# FitFindr Planning Document

## Project Overview

FitFindr is an AI agent that helps users find secondhand clothing pieces and determine how to wear them. The agent orchestrates multiple tools to search listings, evaluate fit, and generate outfit suggestions.

## Core Architecture

### Agent Loop Strategy

The FitFindr agent uses a **conditional planning loop** that:

1. **Parses the user request** to understand their intent (search for item, get outfit suggestions, create fit card, etc.)
2. **Decides which tools to call** based on context and prior results
3. **Manages state** between tool calls to maintain context
4. **Handles errors gracefully** with fallback strategies
5. **Continues until** the user's goal is met or all options are exhausted

### Tools (Required)

1. **search_listings(description, size, max_price)**
   - Returns list of clothing items matching criteria
   - Handles empty results with alternative suggestions
   - Mock data includes thrift store listings

2. **suggest_outfit(new_item, wardrobe)**
   - Takes a found item and existing wardrobe
   - Generates 1-3 outfit combinations
   - Handles empty/minimal wardrobes with generic combinations

3. **create_fit_card(outfit, new_item)**
   - Generates Instagram-ready outfit description
   - Unique output for each input
   - Includes styling tips and pairing details

## State Management Approach

- **Session state object** maintains:
  - Current user query
  - Previously searched items
  - Wardrobe inventory
  - Generated outfits
  - Conversation history
- State flows between tools via function parameters
- Session persists across multiple tool calls until user ends interaction

## Error Handling Strategy

- Each tool validates inputs and returns structured error responses
- Agent catches tool exceptions and implements fallback logic
- User always receives feedback about what went wrong
- Examples:
  - No search results → suggest broader search parameters
  - Minimal wardrobe → generate generic outfit combinations
  - Invalid size/price → ask for clarification

## Workflow Sequence

1. **User provides natural language request**
2. **Agent interprets intent** (search/suggest/generate)
3. **Search phase**: Call search_listings if looking for items
4. **Suggestion phase**: Call suggest_outfit with found item
5. **Generation phase**: Call create_fit_card with selected outfit
6. **Delivery**: Present results to user with explanations

## Success Criteria

- [x] Three distinct tools with clear interfaces
- [x] Conditional planning loop (not sequential)
- [x] State persists across tool calls
- [x] Error handling with fallbacks for each tool
- [x] Multi-step workflow in demo
- [x] Comprehensive documentation
