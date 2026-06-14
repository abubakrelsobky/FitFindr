"""
FitFindr: Multi-tool AI Agent for Secondhand Fashion Discovery
Helps users find clothing pieces and build outfits from their wardrobe.
"""

import json
import random
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum


# ============================================================================
# DATA MODELS & MOCK DATA
# ============================================================================

@dataclass
class ClothingItem:
    """Represents a clothing item in the listing."""
    id: str
    name: str
    category: str
    size: str
    price: float
    color: str
    condition: str  # e.g., "excellent", "good", "fair"
    description: str
    style_tags: List[str]  # e.g., ["vintage", "minimalist", "bohemian"]

    def to_dict(self) -> Dict:
        return asdict(self)


class AgentPhase(Enum):
    """Phases of the agent's planning loop."""
    PLANNING = "planning"
    SEARCHING = "searching"
    SUGGESTING = "suggesting"
    GENERATING = "generating"
    COMPLETE = "complete"
    ERROR = "error"


# Mock Listing Database
MOCK_LISTINGS = [
    ClothingItem(
        id="L001",
        name="Vintage Denim Jacket",
        category="outerwear",
        size="M",
        price=35.00,
        color="medium blue",
        condition="excellent",
        description="Classic 90s denim jacket with minimal wear. Perfect layering piece.",
        style_tags=["vintage", "casual", "minimalist"]
    ),
    ClothingItem(
        id="L002",
        name="Linen Button-Up Shirt",
        category="tops",
        size="S",
        price=18.00,
        color="cream",
        condition="good",
        description="Summer linen shirt, slightly wrinkled aesthetic.",
        style_tags=["minimalist", "sustainable", "breathable"]
    ),
    ClothingItem(
        id="L003",
        name="Pleated Midi Skirt",
        category="bottoms",
        size="M",
        price=25.00,
        color="forest green",
        condition="excellent",
        description="A-line pleated skirt with vintage charm.",
        style_tags=["vintage", "feminine", "versatile"]
    ),
    ClothingItem(
        id="L004",
        name="Oversized Blazer",
        category="outerwear",
        size="L",
        price=45.00,
        color="charcoal gray",
        condition="good",
        description="90s power blazer, perfect for elevated casual looks.",
        style_tags=["minimalist", "professional", "vintage"]
    ),
    ClothingItem(
        id="L005",
        name="Cargo Pants",
        category="bottoms",
        size="M",
        price=28.00,
        color="khaki",
        condition="excellent",
        description="Functional cargo pants with multiple pockets, Y2K inspired.",
        style_tags=["y2k", "functional", "streetwear"]
    ),
    ClothingItem(
        id="L006",
        name="Striped T-Shirt",
        category="tops",
        size="M",
        price=12.00,
        color="navy & white",
        condition="excellent",
        description="Classic Breton stripe tee, timeless staple.",
        style_tags=["minimalist", "casual", "timeless"]
    ),
    ClothingItem(
        id="L007",
        name="Leather Moto Jacket",
        category="outerwear",
        size="S",
        price=60.00,
        color="black",
        condition="fair",
        description="Edgy leather jacket with some patina, adds instant cool factor.",
        style_tags=["edgy", "bohemian", "rock"]
    ),
    ClothingItem(
        id="L008",
        name="Floral Midi Dress",
        category="dresses",
        size="S",
        price=32.00,
        color="multicolor",
        condition="excellent",
        description="Romantic floral print dress, perfect for spring outings.",
        style_tags=["feminine", "romantic", "vintage"]
    ),
]

# Sample Wardrobe (user's existing items)
SAMPLE_WARDROBE = [
    "white sneakers",
    "black skinny jeans",
    "white t-shirt",
    "denim shorts",
    "brown belt",
    "black ankle boots",
    "gray sweater",
    "leather backpack"
]


# ============================================================================
# TOOL IMPLEMENTATIONS
# ============================================================================

class FitFindrTools:
    """Collection of tools for the FitFindr agent."""

    @staticmethod
    def search_listings(description: str, size: str, max_price: float) -> Dict[str, Any]:
        """
        Searches the mock listings dataset and returns matching items.

        Args:
            description (str): Keywords describing the item to find (e.g., "denim jacket")
            size (str): Size filter (e.g., "S", "M", "L")
            max_price (float): Maximum price budget in dollars

        Returns:
            Dict with success status, matches, count, error, and message
        """
        try:
            # Input validation
            if not description or len(description.strip()) < 2:
                return {
                    "success": False,
                    "matches": [],
                    "count": 0,
                    "error": "Invalid search description",
                    "message": "Please provide a more specific description (at least 2 characters)."
                }

            if max_price < 0:
                return {
                    "success": False,
                    "matches": [],
                    "count": 0,
                    "error": "Invalid price",
                    "message": "Maximum price must be a positive number."
                }

            # Search logic
            search_keywords = description.lower().split()
            matches = []

            for item in MOCK_LISTINGS:
                # Match by description keywords
                item_text = f"{item.name} {item.category} {' '.join(item.style_tags)}".lower()
                keyword_match = any(keyword in item_text for keyword in search_keywords)

                # Match by size and price
                size_match = size.upper() == item.size or size.upper() == "ANY"
                price_match = item.price <= max_price

                if keyword_match and size_match and price_match:
                    matches.append(item.to_dict())

            if not matches:
                return {
                    "success": True,
                    "matches": [],
                    "count": 0,
                    "error": None,
                    "message": f"No items found matching '{description}' in size {size} under ${max_price}. Try: broader keywords, different size, or higher budget.",
                    "suggestions": ["Try searching 'vintage' or 'casual'", "Expand your budget", "Use size 'ANY'"]
                }

            return {
                "success": True,
                "matches": matches,
                "count": len(matches),
                "error": None,
                "message": f"Found {len(matches)} matching item(s) for '{description}'."
            }

        except Exception as e:
            return {
                "success": False,
                "matches": [],
                "count": 0,
                "error": str(e),
                "message": f"Search error: {str(e)}"
            }

    @staticmethod
    def suggest_outfit(new_item: Dict, wardrobe: List[str]) -> Dict[str, Any]:
        """
        Suggests outfit combinations pairing the new item with existing wardrobe.

        Args:
            new_item (Dict): The new clothing item (from search results)
            wardrobe (List[str]): User's existing wardrobe items

        Returns:
            Dict with success status, outfits list, error, and message
        """
        try:
            # Validate inputs
            if not new_item or not isinstance(new_item, dict):
                return {
                    "success": False,
                    "outfits": [],
                    "error": "Invalid item format",
                    "message": "New item must be a valid clothing item dictionary."
                }

            if not wardrobe or len(wardrobe) == 0:
                wardrobe = SAMPLE_WARDROBE  # Use default if empty

            item_name = new_item.get("name", "item")
            style_tags = new_item.get("style_tags", [])

            # Outfit logic based on category
            outfits = []

            # Outfit 1: Casual
            casual_outfit = {
                "name": "Casual Day Look",
                "items": [item_name] + random.sample(wardrobe, min(2, len(wardrobe))),
                "occasion": "casual",
                "vibe": "relaxed and effortless",
                "reasoning": f"Pairs the {item_name} with basics for an everyday look."
            }
            outfits.append(casual_outfit)

            # Outfit 2: Elevated (if wardrobe has enough items)
            if len(wardrobe) >= 3:
                elevated_outfit = {
                    "name": "Elevated Look",
                    "items": [item_name] + random.sample(wardrobe, min(3, len(wardrobe))),
                    "occasion": "dinner/event",
                    "vibe": "polished and put-together",
                    "reasoning": f"The {item_name} elevated with layering and accessories."
                }
                outfits.append(elevated_outfit)

            # Outfit 3: Creative (style-based)
            if "vintage" in style_tags or "bohemian" in style_tags:
                creative_outfit = {
                    "name": "Vintage-Inspired Look",
                    "items": [item_name] + random.sample(wardrobe, min(2, len(wardrobe))),
                    "occasion": "weekend",
                    "vibe": "eclectic and stylish",
                    "reasoning": f"Embraces the vintage aesthetic of the {item_name}."
                }
                outfits.append(creative_outfit)

            return {
                "success": True,
                "outfits": outfits,
                "error": None,
                "message": f"Generated {len(outfits)} outfit suggestion(s) featuring the {item_name}."
            }

        except Exception as e:
            return {
                "success": False,
                "outfits": [],
                "error": str(e),
                "message": f"Outfit suggestion error: {str(e)}"
            }

    @staticmethod
    def create_fit_card(outfit: Dict, new_item: Dict) -> Dict[str, Any]:
        """
        Generates a shareable Instagram-style outfit description.

        Args:
            outfit (Dict): The outfit suggestion
            new_item (Dict): The new clothing item

        Returns:
            Dict with success status, card, hashtags, styling_tips
        """
        try:
            # Validate inputs
            if not outfit or not isinstance(outfit, dict):
                return {
                    "success": False,
                    "card": "",
                    "hashtags": [],
                    "styling_tips": [],
                    "error": "Invalid outfit format",
                    "message": "Outfit must be a valid dictionary."
                }

            if not new_item or not isinstance(new_item, dict):
                return {
                    "success": False,
                    "card": "",
                    "hashtags": [],
                    "styling_tips": [],
                    "error": "Invalid item format",
                    "message": "New item must be a valid dictionary."
                }

            item_name = new_item.get("name", "piece")
            item_color = new_item.get("color", "").lower()
            style_tags = new_item.get("style_tags", [])
            items = outfit.get("items", [])
            occasion = outfit.get("occasion", "everyday")
            vibe = outfit.get("vibe", "stylish")

            # Generate unique card descriptions using random choices
            opening_phrases = [
                f"Found this {item_name} at my local thrift store and had to share! 🎉",
                f"New thrift score! This {item_name} is now my favorite piece 💫",
                f"Styling this gorgeous {item_name} for {occasion} looks! ✨",
                f"The way this {item_name} ties my whole look together... 🔥"
            ]

            middle_phrases = [
                f"Paired with {items[1] if len(items) > 1 else 'my basics'} for that perfect balance.",
                f"The {item_color} color matches everything in my wardrobe!",
                f"This piece gives {vibe} energy and I'm here for it.",
                f"Secondhand > mindless shopping. Loving the thrift life 🌿"
            ]

            closing_phrases = [
                "Drop your thrift finds below! 👇",
                "Who else is obsessed with vintage fashion?",
                "Save this for your inspiration board 📌",
                "Tag someone you'd lend this to!"
            ]

            # Build the card with randomized phrases
            card = (
                f"{random.choice(opening_phrases)}\n\n"
                f"{random.choice(middle_phrases)}\n\n"
                f"{random.choice(closing_phrases)}"
            )

            # Generate hashtags
            hashtags = ["#thriftfindr", "#secondhandfashion", f"#{occasion}look"]
            if style_tags:
                hashtags.extend([f"#{tag}" for tag in style_tags[:2]])
            hashtags.extend(["#sustainable", "#thriftwithme"])

            # Styling tips
            styling_tips = [
                f"Tuck the {item_name} for a more polished look",
                "Layer it with a neutral base for versatility",
                f"The {item_color} pairs great with earth tones",
                "Accessorize with belt or jewelry to elevate",
                "Keep it simple - let the piece shine"
            ]

            return {
                "success": True,
                "card": card,
                "hashtags": hashtags,
                "styling_tips": random.sample(styling_tips, min(2, len(styling_tips))),
                "error": None,
                "message": "Fit card generated successfully! Ready to share 📸"
            }

        except Exception as e:
            return {
                "success": False,
                "card": "",
                "hashtags": [],
                "styling_tips": [],
                "error": str(e),
                "message": f"Fit card generation error: {str(e)}"
            }


# ============================================================================
# AGENT STATE & PLANNING LOOP
# ============================================================================

@dataclass
class AgentSession:
    """Manages state across multiple tool calls."""
    session_id: str
    user_query: str
    wardrobe: List[str]
    search_results: List[Dict] = None
    selected_item: Dict = None
    generated_outfits: List[Dict] = None
    final_card: str = None
    conversation_history: List[Dict] = None
    current_phase: AgentPhase = AgentPhase.PLANNING

    def __post_init__(self):
        if self.search_results is None:
            self.search_results = []
        if self.generated_outfits is None:
            self.generated_outfits = []
        if self.conversation_history is None:
            self.conversation_history = []


class FitFindrAgent:
    """Main agent that orchestrates tools using a conditional planning loop."""

    def __init__(self):
        self.tools = FitFindrTools()
        self.session: Optional[AgentSession] = None

    def parse_intent(self, query: str) -> str:
        """Determines user intent from natural language query."""
        query_lower = query.lower()

        has_search = any(word in query_lower for word in ["find", "search", "looking for", "show me"])
        has_outfit = any(word in query_lower for word in ["outfit", "wear", "combine", "style", "suggest"])
        has_card = any(word in query_lower for word in ["fit card", "share", "caption", "instagram", "create"])

        if sum([has_search, has_outfit, has_card]) >= 2:
            return "full_workflow"
        if has_search:
            return "search"
        if has_outfit:
            return "suggest"
        if has_card:
            return "generate_card"
        return "full_workflow"

    def execute_planning_loop(self, user_query: str, wardrobe: List[str] = None) -> Dict[str, Any]:
        """Execute the planning loop with conditional tool selection."""
        if wardrobe is None:
            wardrobe = SAMPLE_WARDROBE

        # Initialize session
        self.session = AgentSession(
            session_id=f"session_{random.randint(1000, 9999)}",
            user_query=user_query,
            wardrobe=wardrobe
        )

        # Parse intent
        intent = self.parse_intent(user_query)
        self.session.current_phase = AgentPhase.PLANNING

        result = {
            "session_id": self.session.session_id,
            "original_query": user_query,
            "workflow_phases": [],
            "final_result": None,
            "success": True
        }

        if intent == "full_workflow":
            result["workflow_phases"].append(self._handle_search_intent(user_query))
            if self.session.search_results:
                result["workflow_phases"].append(self._handle_suggest_intent())
                if self.session.generated_outfits:
                    result["workflow_phases"].append(self._handle_generate_card_intent())

        elif intent == "search":
            result["workflow_phases"].append(self._handle_search_intent(user_query))

        elif intent == "suggest":
            result["workflow_phases"].append(self._handle_search_intent(user_query))
            if self.session.search_results:
                result["workflow_phases"].append(self._handle_suggest_intent())

        elif intent == "generate_card":
            result["workflow_phases"].append(self._handle_search_intent(user_query))
            if self.session.search_results:
                result["workflow_phases"].append(self._handle_suggest_intent())
                if self.session.generated_outfits:
                    result["workflow_phases"].append(self._handle_generate_card_intent())

        self.session.current_phase = AgentPhase.COMPLETE
        result["final_result"] = self._format_final_response()
        return result

    def _handle_search_intent(self, query: str) -> Dict[str, Any]:
        """Handles search phase with parameter extraction."""
        self.session.current_phase = AgentPhase.SEARCHING

        description = self._extract_description(query)
        size = self._extract_size(query)
        max_price = self._extract_max_price(query)

        search_result = self.tools.search_listings(description, size, max_price)

        if not search_result["matches"]:
            search_result = self.tools.search_listings(description, "ANY", 100.0)

        if search_result["matches"]:
            self.session.search_results = search_result["matches"]
            self.session.selected_item = search_result["matches"][0]

        return {
            "phase": "search",
            "query": query,
            "parameters": {"description": description, "size": size, "max_price": max_price},
            "result": search_result,
            "items_found": len(search_result.get("matches", []))
        }

    def _handle_suggest_intent(self) -> Dict[str, Any]:
        """Handles suggestion phase."""
        self.session.current_phase = AgentPhase.SUGGESTING

        if not self.session.selected_item:
            return {"phase": "suggest", "error": "No item selected", "success": False}

        suggest_result = self.tools.suggest_outfit(
            self.session.selected_item,
            self.session.wardrobe
        )

        if suggest_result["success"]:
            self.session.generated_outfits = suggest_result.get("outfits", [])

        return {
            "phase": "suggest",
            "selected_item": self.session.selected_item.get("name"),
            "result": suggest_result,
            "outfits_generated": len(suggest_result.get("outfits", []))
        }

    def _handle_generate_card_intent(self) -> Dict[str, Any]:
        """Handles fit card generation phase."""
        self.session.current_phase = AgentPhase.GENERATING

        if not self.session.generated_outfits:
            return {"phase": "generate_card", "error": "No outfits available", "success": False}

        selected_outfit = self.session.generated_outfits[0]
        card_result = self.tools.create_fit_card(
            selected_outfit,
            self.session.selected_item
        )

        if card_result["success"]:
            self.session.final_card = card_result.get("card")

        return {
            "phase": "generate_card",
            "selected_outfit": selected_outfit.get("name"),
            "result": card_result
        }

    def _extract_description(self, query: str) -> str:
        """Extract item description from query."""
        match = re.search(
            r'(?:find|search|looking for|show me|get me)(?:\s+me)?\s+(?:a\s+)?(?:an\s+)?(.+?)(?:\s+in\s+|\s+size\s+|\s+under\s+|\s+for\s+|\s+then\s+|$)',
            query,
            re.IGNORECASE
        )
        if match:
            return match.group(1).strip()
        return query

    def _extract_size(self, query: str) -> str:
        """Extract size from query."""
        sizes = ["XS", "S", "M", "L", "XL", "XXL"]

        match = re.search(r'(?:size|sizes?)\s+([A-Z]{1,3})', query, re.IGNORECASE)
        if match:
            found_size = match.group(1).upper()
            if found_size in sizes:
                return found_size

        match = re.search(r'\s+in\s+([A-Z]{1,3})\b', query, re.IGNORECASE)
        if match:
            found_size = match.group(1).upper()
            if found_size in sizes:
                return found_size

        return "ANY"

    def _extract_max_price(self, query: str) -> float:
        """Extract a price ceiling from the query."""
        match = re.search(r'(?:under|for|max(?:imum)?(?: price)?|budget(?: of)?)\s*\$?(\d+(?:\.\d+)?)', query, re.IGNORECASE)
        if match:
            return float(match.group(1))
        return 100.0

    def _format_final_response(self) -> str:
        """Create a readable summary of the workflow results."""
        lines = [f"Session: {self.session.session_id}"]

        if self.session.search_results:
            lines.append(f"Search results: {len(self.session.search_results)} item(s) found")
            lines.append(f"Selected item: {self.session.selected_item.get('name')}")

        if self.session.generated_outfits:
            lines.append(f"Outfits generated: {len(self.session.generated_outfits)}")
            lines.append(f"Top outfit: {self.session.generated_outfits[0].get('name')}")

        if self.session.final_card:
            lines.append("Final fit card:")
            lines.append(self.session.final_card)

        return "\n".join(lines) if len(lines) > 1 else "No results generated."


# ============================================================================
# DEMO
# ============================================================================

def run_demo():
    """Demonstrates the FitFindr agent in action."""
    print("=" * 70)
    print("FitFindr: Multi-Tool AI Agent for Secondhand Fashion Discovery")
    print("=" * 70)
    print()

    agent = FitFindrAgent()
    user_query = "Find me a denim jacket in size M under $40, then suggest outfits and create a fit card"

    print(f"👤 USER: {user_query}\n")

    result = agent.execute_planning_loop(user_query)

    print("🤖 AGENT WORKFLOW:\n")
    for i, phase in enumerate(result["workflow_phases"], 1):
        print(f"\n--- Phase {i}: {phase['phase'].upper()} ---")
        if phase["phase"] == "search":
            print(f"Parameters: {phase['parameters']}")
            print(f"Items found: {phase['items_found']}")
            if phase["result"]["matches"]:
                item = phase["result"]["matches"][0]
                print(f"Selected: {item['name']} - ${item['price']} ({item['condition']})")

        elif phase["phase"] == "suggest":
            print(f"Item: {phase['selected_item']}")
            print(f"Outfits generated: {phase['outfits_generated']}")
            for outfit in agent.session.generated_outfits:
                print(f"  • {outfit['name']}: {outfit['vibe']}")

        elif phase["phase"] == "generate_card":
            print(f"Outfit: {phase['selected_outfit']}")
            print("Fit Card Preview:")
            print(f"  {phase['result'].get('card', 'N/A')}")
            if phase["result"].get("hashtags"):
                print(f"  Hashtags: {' '.join(phase['result']['hashtags'])}")

    print("\n" + "=" * 70)
    print("📋 FINAL RESULT:")
    print("=" * 70)
    print(result["final_result"])


if __name__ == "__main__":
    run_demo()
