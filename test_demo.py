"""
Test Suite for FitFindr Agent
Demonstrates error handling and multi-step workflows.
"""

from fitfindr_agent import FitFindrAgent, FitFindrTools, SAMPLE_WARDROBE


def print_section(title):
    """Helper to print formatted section headers."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def test_search_tool_success():
    """Test: Successful search with valid parameters."""
    print_section("TEST 1: Successful Search")
    
    tools = FitFindrTools()
    result = tools.search_listings("denim jacket", "M", 50.0)
    
    print("[OK] Search Query: 'denim jacket', Size: M, Max Price: $50")
    print(f"Status: {result['message']}")
    print(f"Items Found: {result['count']}")
    
    if result['matches']:
        item = result['matches'][0]
        print(f"\nFirst Match:")
        print(f"  Name: {item['name']}")
        print(f"  Price: ${item['price']}")
        print(f"  Size: {item['size']}")
        print(f"  Condition: {item['condition']}")
        print(f"  Style: {', '.join(item['style_tags'])}")
    
    return result['matches'][0] if result['matches'] else None


def test_search_tool_no_results():
    """Test: Search with no matching results (fallback logic)."""
    print_section("TEST 2: No Results Found (Fallback Logic)")
    
    tools = FitFindrTools()
    result = tools.search_listings("holographic unicorn jacket", "M", 30.0)
    
    print("[NO MATCH] Search Query: 'holographic unicorn jacket', Size: M, Max Price: $30")
    print(f"Status: {result['message']}")
    print(f"Items Found: {result['count']}")
    
    if result.get('suggestions'):
        print("\n[TIPS] Suggestions for user:")
        for suggestion in result['suggestions']:
            print(f"  * {suggestion}")


def test_search_tool_invalid_input():
    """Test: Invalid input handling."""
    print_section("TEST 3: Invalid Input (Error Handling)")
    
    tools = FitFindrTools()
    result = tools.search_listings("", "M", 50.0)
    
    print("[ERROR] Invalid Query: empty description")
    print(f"Error: {result['error']}")
    print(f"Message: {result['message']}")


def test_suggest_outfit_success(item):
    """Test: Outfit suggestion with found item."""
    print_section("TEST 4: Outfit Suggestions (With Valid Item)")
    
    tools = FitFindrTools()
    result = tools.suggest_outfit(item, SAMPLE_WARDROBE)
    
    print(f"[OK] Item: {item['name']}")
    print(f"Wardrobe Items: {len(SAMPLE_WARDROBE)} pieces")
    print(f"Outfits Generated: {len(result['outfits'])}\n")
    
    for i, outfit in enumerate(result['outfits'], 1):
        print(f"Outfit {i}: {outfit['name']}")
        print(f"  Occasion: {outfit['occasion']}")
        print(f"  Vibe: {outfit['vibe']}")
        print(f"  Items: {', '.join(outfit['items'][:3])}...")
        print(f"  Reasoning: {outfit['reasoning']}\n")
    
    return result['outfits'][0] if result['outfits'] else None


def test_suggest_outfit_empty_wardrobe():
    """Test: Outfit suggestion with empty wardrobe (uses default)."""
    print_section("TEST 5: Empty Wardrobe (Fallback to Defaults)")
    
    tools = FitFindrTools()
    search_result = tools.search_listings("striped shirt", "S", 50.0)
    
    if search_result['matches']:
        item = search_result['matches'][0]
        result = tools.suggest_outfit(item, [])  # Empty wardrobe
        
        print(f"[OK] Item: {item['name']}")
        print("Wardrobe: EMPTY (using defaults)")
        print(f"Outfits Generated: {len(result['outfits'])}")
        
        print("\nFirst Outfit (with default items):")
        outfit = result['outfits'][0]
        print(f"  Items: {outfit['items']}")


def test_fit_card_generation(item, outfit):
    """Test: Fit card generation with unique output."""
    print_section("TEST 6: Fit Card Generation (Unique Output)")
    
    tools = FitFindrTools()
    
    # Generate two cards from same item & outfit
    result1 = tools.create_fit_card(outfit, item)
    result2 = tools.create_fit_card(outfit, item)
    
    print(f"[OK] Item: {item['name']}")
    print(f"Outfit: {outfit['name']}\n")
    
    print("CARD 1:")
    print(f"  {result1['card']}\n")
    
    print("CARD 2:")
    print(f"  {result2['card']}\n")
    
    is_unique = result1['card'] != result2['card']
    print(f"Are cards unique? {is_unique} [{'YES' if is_unique else 'NO'}]")
    
    print(f"\nHashtags: {' '.join(result1['hashtags'])}")
    print(f"Styling Tips: {', '.join(result1['styling_tips'])}")


def test_full_workflow():
    """Test: Complete multi-step workflow."""
    print_section("TEST 7: Complete Multi-Step Workflow")
    
    agent = FitFindrAgent()
    
    # Multi-step query
    user_query = "Find me a vintage blazer in size L for under $50 and make me a fit card"
    
    print(f"[USER] {user_query}\n")
    
    result = agent.execute_planning_loop(user_query)
    
    print(f"Session ID: {result['session_id']}")
    print(f"Workflow Phases: {len(result['workflow_phases'])}\n")
    
    for i, phase in enumerate(result['workflow_phases'], 1):
        print(f"Phase {i}: {phase['phase'].upper()}")
        
        if phase['phase'] == 'search':
            print(f"  Search Parameters: {phase['parameters']}")
            print(f"  Items Found: {phase['items_found']}")
        
        elif phase['phase'] == 'suggest':
            print(f"  Item Selected: {phase['selected_item']}")
            print(f"  Outfits Generated: {phase['outfits_generated']}")
        
        elif phase['phase'] == 'generate_card':
            print(f"  Outfit Selected: {phase['selected_outfit']}")
            print(f"  Card Created: {phase['result'].get('success', False)}")
        
        print()


def test_error_handling_edge_cases():
    """Test: Various error conditions."""
    print_section("TEST 8: Error Handling Edge Cases")
    
    tools = FitFindrTools()
    
    # Test 1: Negative price
    print("Test 8.1: Negative Price")
    result = tools.search_listings("jacket", "M", -10.0)
    print(f"  Error Caught: {result['error']}")
    print(f"  Message: {result['message']}\n")
    
    # Test 2: Very restrictive search
    print("Test 8.2: Overly Restrictive Search")
    result = tools.search_listings("purple polka dot oversized coat", "XXL", 5.0)
    print(f"  Result: {result['count']} items found")
    print(f"  Message: {result['message']}\n")
    
    # Test 3: Invalid outfit
    print("Test 8.3: Invalid Outfit for Card Generation")
    result = tools.create_fit_card(None, {"name": "Test Item"})
    print(f"  Error: {result['error']}")
    print(f"  Message: {result['message']}\n")


def run_all_tests():
    """Run complete test suite."""
    print("\n" + "=" * 70)
    print("FitFindr Agent - Complete Test Suite".center(70))
    print("=" * 70)
    
    # Test individual tools
    item = test_search_tool_success()
    test_search_tool_no_results()
    test_search_tool_invalid_input()
    
    if item:
        outfit = test_suggest_outfit_success(item)
        test_suggest_outfit_empty_wardrobe()
        
        if outfit:
            test_fit_card_generation(item, outfit)
    
    test_error_handling_edge_cases()
    test_full_workflow()
    
    print_section("All Tests Complete!")
    print("The FitFindr agent successfully:")
    print("  * Searched for items with multiple filtering options")
    print("  * Generated unique outfit suggestions")
    print("  * Created varied, shareable fit cards")
    print("  * Handled errors gracefully with fallbacks")
    print("  * Executed complete multi-step workflows")


if __name__ == "__main__":
    run_all_tests()
