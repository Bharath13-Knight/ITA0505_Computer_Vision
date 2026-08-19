"""
🤖 Personal AI Agent — 100% Free
Powered by Google Gemini (free tier) + DuckDuckGo search
Run: python agent.py
"""

import os
import json
import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path

import google.generativeai as genai
from duckduckgo_search import DDGS
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()

# ──────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────

CONFIG_DIR = Path.home() / ".my_ai_agent"
CONFIG_DIR.mkdir(exist_ok=True)
MEMORY_DB = CONFIG_DIR / "memory.db"
CONFIG_FILE = CONFIG_DIR / "config.json"

# ──────────────────────────────────────────────
# DATABASE (Memory)
# ──────────────────────────────────────────────

class Memory:
    """Persistent memory using SQLite — remembers conversations across sessions."""

    def __init__(self):
        self.conn = sqlite3.connect(str(MEMORY_DB))
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                role TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE,
                value TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()
        self.session_id = datetime.now().strftime("%Y%m%d-%H%M%S")

    def add_message(self, role: str, content: str):
        self.conn.execute(
            "INSERT INTO memory (session_id, role, content) VALUES (?, ?, ?)",
            (self.session_id, role, content)
        )
        self.conn.commit()

    def get_recent(self, limit: int = 20) -> list:
        rows = self.conn.execute(
            "SELECT role, content FROM memory WHERE session_id = ? ORDER BY id DESC LIMIT ?",
            (self.session_id, limit)
        ).fetchall()
        return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

    def remember_fact(self, key: str, value: str):
        self.conn.execute(
            "INSERT OR REPLACE INTO facts (key, value) VALUES (?, ?)",
            (key, value)
        )
        self.conn.commit()

    def recall_fact(self, key: str) -> str | None:
        row = self.conn.execute(
            "SELECT value FROM facts WHERE key = ?", (key,)
        ).fetchone()
        return row[0] if row else None

    def all_facts(self) -> dict:
        rows = self.conn.execute("SELECT key, value FROM facts").fetchall()
        return {r[0]: r[1] for r in rows}


# ──────────────────────────────────────────────
# TOOLS
# ──────────────────────────────────────────────

class WebSearch:
    """Search the web using DuckDuckGo (completely free, no API key)."""

    @staticmethod
    def search(query: str, max_results: int = 5) -> str:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
            if not results:
                return "No results found."

            formatted = []
            for i, r in enumerate(results, 1):
                title = r.get("title", "No title")
                href = r.get("href", "")
                body = r.get("body", "")[:300]
                formatted.append(f"{i}. **{title}**\n   {body}\n   🔗 {href}")

            return "\n\n".join(formatted)
        except Exception as e:
            return f"Search error: {e}"

    @staticmethod
    def search_news(query: str, max_results: int = 5) -> str:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.news(query, max_results=max_results))
            if not results:
                return "No news found."

            formatted = []
            for i, r in enumerate(results, 1):
                title = r.get("title", "No title")
                date = r.get("date", "")
                body = r.get("body", "")[:300]
                url = r.get("url", "")
                formatted.append(f"{i}. **{title}** ({date})\n   {body}\n   🔗 {url}")

            return "\n\n".join(formatted)
        except Exception as e:
            return f"News search error: {e}"


# ──────────────────────────────────────────────
# AGENT CORE
# ──────────────────────────────────────────────

SYSTEM_PROMPT = """You are a capable, friendly AI assistant. You have access to web search results that are provided to you. Here are important instructions:

1. **Use search results**: When search results are provided, use them to give accurate, up-to-date answers. Cite sources when you use them (e.g., "[Source: ...]").

2. **Be honest**: If you don't know something and no search results are available, say so. Never fabricate information.

3. **Current date**: Today is {current_date}. Use this for context about timeliness.

4. **Memory**: You have access to stored facts about the user. Use them to personalize responses.

5. **Formatting**: Use Markdown for clear, well-structured responses. Use headings, bullet points, code blocks, and bold text where appropriate.

6. **Modes**: If the user asks to "research" something, be thorough and analytical. If they ask for "code", provide well-commented, working code. If they ask for "writing", be creative and polished.

{memory_context}"""


class AIAgent:
    """The main AI Agent — orchestrates LLM, tools, and memory."""

    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            generation_config={
                "temperature": 0.7,
                "top_p": 0.95,
                "max_output_tokens": 4096,
            }
        )
        self.memory = Memory()
        self.search_tool = WebSearch()
        self.chat = self.model.start_chat(history=[])

    def _build_prompt(self, user_message: str, search_results: str = "") -> str:
        facts = self.memory.all_facts()
        memory_context = ""
        if facts:
            memory_context = "\n**Stored facts about the user:**\n" + "\n".join(
                f"- {k}: {v}" for k, v in facts.items()
            )

        system = SYSTEM_PROMPT.format(
            current_date=datetime.now().strftime("%B %d, %Y"),
            memory_context=memory_context
        )

        prompt_parts = [system]

        if search_results:
            prompt_parts.append(f"\n\n--- WEB SEARCH RESULTS ---\n{search_results}\n--- END SEARCH RESULTS ---\n")

        prompt_parts.append(f"\n\nUser: {user_message}")

        return "\n".join(prompt_parts)

    def _should_search(self, message: str) -> bool:
        """Decide if web search is needed."""
        triggers = [
            "search", "find", "look up", "latest", "news", "current",
            "today", "recent", "what is", "who is", "tell me about",
            "research", "information about", "price of", "weather",
            "stock", "happening", "update", "2024", "2025", "2026"
        ]
        msg_lower = message.lower()
        return any(t in msg_lower for t in triggers)

    def chat_message(self, message: str) -> str:
        """Process a user message and return the agent's response."""

        # Store user message
        self.memory.add_message("user", message)

        # Check for special commands
        if message.lower().startswith("/remember "):
            return self._handle_remember(message)
        if message.lower().startswith("/forget "):
            return self._handle_forget(message)
        if message.lower().startswith("/facts"):
            return self._handle_list_facts()
        if message.lower().startswith("/search "):
            query = message[8:].strip()
            return self._handle_direct_search(query)

        # Decide if web search is needed
        search_results = ""
        if self._should_search(message):
            with console.status("[bold yellow]🔍 Searching the web...[/bold yellow]"):
                search_results = self.search_tool.search(message, max_results=5)

        # Build prompt and get response
        full_prompt = self._build_prompt(message, search_results)

        with console.status("[bold green]🤔 Thinking...[/bold green]"):
            try:
                response = self.chat.send_message(full_prompt)
                reply = response.text
            except Exception as e:
                reply = f"❌ Error: {e}. Please check your API key or try again."

        # Store assistant response
        self.memory.add_message("assistant", reply)

        # Auto-extract facts (simple heuristic)
        self._auto_extract_facts(message, reply)

        return reply

    def _auto_extract_facts(self, user_msg: str, reply: str):
        """Simple fact extraction — store key user info."""
        indicators = [
            ("my name is", "name"),
            ("i am", "name"),
            ("i'm", "name"),
            ("i live in", "location"),
            ("i work as", "job"),
            ("i'm a", "job"),
            ("my email is", "email"),
            ("my favorite", "preference"),
        ]
        msg_lower = user_msg.lower()
        for phrase, key in indicators:
            if phrase in msg_lower:
                idx = msg_lower.index(phrase) + len(phrase)
                value = user_msg[idx:].strip().rstrip(".").strip()
                if value and len(value) < 100:
                    self.memory.remember_fact(key, value)

    def _handle_remember(self, message: str) -> str:
        """/remember key: value — store a fact."""
        content = message[10:].strip()
        if ":" in content:
            key, value = content.split(":", 1)
            key, value = key.strip(), value.strip()
            self.memory.remember_fact(key, value)
            return f"✅ Remembered: **{key}** = {value}"
        return "Usage: `/remember key: value`"

    def _handle_forget(self, message: str) -> str:
        """/forget key — delete a fact."""
        key = message[8:].strip()
        self.memory.conn.execute("DELETE FROM facts WHERE key = ?", (key,))
        self.memory.conn.commit()
        return f"🗑️ Forgotten: **{key}**"

    def _handle_list_facts(self) -> str:
        """List all stored facts."""
        facts = self.memory.all_facts()
        if not facts:
            return "📭 No facts stored yet. Use `/remember key: value` to store one."
        lines = [f"- **{k}**: {v}" for k, v in facts.items()]
        return "📋 **Stored facts:**\n\n" + "\n".join(lines)

    def _handle_direct_search(self, query: str) -> str:
        """Direct web search command."""
        with console.status("[bold yellow]🔍 Searching the web...[/bold yellow]"):
            results = self.search_tool.search(query, max_results=8)
        return f"## 🔍 Web Search: {query}\n\n{results}"


# ──────────────────────────────────────────────
# CLI INTERFACE
# ──────────────────────────────────────────────

def setup_api_key() -> str:
    """Load or prompt for API key."""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE) as f:
            config = json.load(f)
        if config.get("api_key"):
            return config["api_key"]

    console.print(Panel.fit(
        "[bold cyan]🔑 First-Time Setup[/bold cyan]\n\n"
        "To use this agent, you need a [bold]free Google Gemini API key[/bold].\n\n"
        "1. Go to: [link]https://aistudio.google.com/apikey[/link]\n"
        "2. Click 'Create API Key'\n"
        "3. Copy the key and paste it below\n\n"
        "[dim]This is 100% free — no credit card required. 1,500 requests/day.[/dim]",
        border_style="cyan"
    ))

    api_key = Prompt.ask("[bold green]Enter your Gemini API key[/bold green]")
    api_key = api_key.strip()

    with open(CONFIG_FILE, "w") as f:
        json.dump({"api_key": api_key}, f)

    return api_key


def show_help():
    console.print(Panel.fit(
        """[bold]Available Commands:[/bold]

🔹 [cyan]/search <query>[/cyan] — Direct web search
🔹 [cyan]/remember key: value[/cyan] — Store a fact about yourself
🔹 [cyan]/forget <key>[/cyan] — Delete a stored fact
🔹 [cyan]/facts[/cyan] — List all stored facts
🔹 [cyan]/help[/cyan] — Show this menu
🔹 [cyan]/clear[/cyan] — Clear the screen
🔹 [cyan]/exit[/cyan] or [cyan]/quit[/cyan] — Exit

[bold]Tips:[/bold]
• Ask me to [bold]research[/bold] any topic — I'll search the web automatically
• Ask me to [bold]write code[/bold] — I'll generate working examples
• I remember facts you tell me across sessions!""",
        title="🤖 AI Agent Help",
        border_style="blue"
    ))


def main():
    console.clear()
    console.print(Panel.fit(
        "[bold cyan]🤖 Your Personal AI Agent[/bold cyan]\n"
        "[dim]Powered by Google Gemini (free) + Web Search | Type /help for commands[/dim]",
        border_style="cyan"
    ))

    # Setup
    try:
        api_key = setup_api_key()
    except (KeyboardInterrupt, EOFError):
        console.print("\n[yellow]Setup cancelled. Goodbye![/yellow]")
        return

    # Initialize agent
    try:
        agent = AIAgent(api_key)
    except Exception as e:
        console.print(f"[red]❌ Failed to initialize agent: {e}[/red]")
        console.print("[yellow]Please check your API key and try again.[/yellow]")
        CONFIG_FILE.unlink(missing_ok=True)
        return

    console.print("[green]✅ Agent ready![/green]\n")

    # Chat loop
    while True:
        try:
            user_input = Prompt.ask("\n[bold blue]You[/bold blue]")
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Goodbye! 👋[/yellow]")
            break

        if not user_input.strip():
            continue

        # Handle commands
        cmd = user_input.lower().strip()
        if cmd in ("/exit", "/quit"):
            console.print("[yellow]Goodbye! 👋[/yellow]")
            break
        elif cmd == "/help":
            show_help()
            continue
        elif cmd == "/clear":
            console.clear()
            continue

        # Get response
        try:
            reply = agent.chat_message(user_input)
        except Exception as e:
            console.print(f"[red]❌ Error: {e}[/red]")
            continue

        # Display response
        console.print()
        console.print(Panel(
            Markdown(reply),
            title="🤖 Agent",
            border_style="green"
        ))


if __name__ == "__main__":
    main()
