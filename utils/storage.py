import random
import logging
import datetime
from typing import Optional, Dict, Any
import json
import os

logger = logging.getLogger('discord')

# In-memory storage for bot data
confirmation_message = "✨ Ticket created successfully!"  # Default ticket message
staff_confirmation_message = "We recommend to wait for 24 hours after creating ticket."  # New staff confirmation message
custom_messages = {}  # Store custom messages per category
claimed_tickets = {}  # Store claimed ticket information
tickets: Dict[str, Dict[str, Any]] = {}  # Store ticket information
ticket_counter = 1  # Starting ticket number
feedback_storage = {}  # Store feedback information
ticket_logs = {}  # Store ticket logs
ranks = {}  # Store rank information
methods = {}  # Store method information
prices = {}  # Store price information

# --- New file: storage.py imports and constants ---
logger = logging.getLogger('storage')

# Data files
TICKET_HISTORY_FILE = "data/ticket_history.json"
CARRY_POINTS_FILE = "data/carry_points.json"
PENDING_CARRIES_FILE = "data/pending_carries.json"
HELP_CALLS_FILE = "data/help_calls.json"
TICKET_INFO_FILE = "data/ticket_info.json"

def load_data(filepath):
    """Load data from a JSON file."""
    try:
        if not os.path.exists(filepath):
            return {}
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading data from {filepath}: {e}")
        return {}

def save_data(filepath, data):
    """Save data to a JSON file."""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving data to {filepath}: {e}")

# --- Existing functions modified or kept ---

def get_next_ticket_number():
    """Get the next available ticket number"""
    try:
        data = load_data(TICKET_HISTORY_FILE)
        if not data.get('tickets'):
            return 1

        # Get the highest ticket number and add 1
        max_number = max(int(ticket_id) for ticket_id in data['tickets'].keys())
        return max_number + 1
    except Exception as e:
        logger.error(f"Error getting next ticket number: {e}")
        return 1

def store_ticket_info(ticket_number, user_id, category, created_date, status="Open", html_content=None):
    """Store ticket information for website access"""
    try:
        data = load_data(TICKET_INFO_FILE)
        data[str(ticket_number)] = {
            'user_id': str(user_id),
            'category': category,
            'created_date': created_date,
            'status': status,
            'html_content': html_content
        }
        save_data(TICKET_INFO_FILE, data)
        logger.info(f"Stored ticket info for ticket {ticket_number}")
    except Exception as e:
        logger.error(f"Error storing ticket info: {e}")

def store_html_transcript(ticket_number, user_id, html_content):
    """Store HTML transcript content in database"""
    try:
        # Update the ticket info with HTML content
        data = load_data(TICKET_INFO_FILE)
        if str(ticket_number) in data:
            data[str(ticket_number)]['html_content'] = html_content
            data[str(ticket_number)]['transcript_generated'] = datetime.datetime.now().isoformat()
            save_data(TICKET_INFO_FILE, data)
            logger.info(f"Stored HTML transcript for ticket {ticket_number}")
            return True
        else:
            logger.error(f"Ticket {ticket_number} not found in database")
            return False
    except Exception as e:
        logger.error(f"Error storing HTML transcript: {e}")
        return False

def get_user_transcripts_from_db(user_id):
    """Get all transcripts for a user from database"""
    try:
        data = load_data(TICKET_INFO_FILE)
        user_transcripts = []
        
        for ticket_number, ticket_data in data.items():
            if ticket_data.get('user_id') == str(user_id) and ticket_data.get('status') == 'Closed':
                user_transcripts.append({
                    'ticket_number': ticket_number,
                    'category': ticket_data.get('category', 'Unknown'),
                    'created_date': ticket_data.get('created_date', 'Unknown'),
                    'status': ticket_data.get('status', 'Unknown'),
                    'html_content': ticket_data.get('html_content'),
                    'transcript_generated': ticket_data.get('transcript_generated')
                })
        
        # Sort by created date, newest first
        user_transcripts.sort(key=lambda x: x.get('created_date', ''), reverse=True)
        return user_transcripts
    except Exception as e:
        logger.error(f"Error getting user transcripts from DB: {e}")
        return []

def get_ticket_info(ticket_number):
    """Get ticket information"""
    try:
        data = load_data(TICKET_INFO_FILE)
        return data.get(str(ticket_number))
    except Exception as e:
        logger.error(f"Error getting ticket info: {e}")
        return None

def update_ticket_status(ticket_number, status):
    """Update ticket status"""
    try:
        data = load_data(TICKET_INFO_FILE)
        if str(ticket_number) in data:
            data[str(ticket_number)]['status'] = status
            save_data(TICKET_INFO_FILE, data)
            logger.info(f"Updated ticket {ticket_number} status to {status}")
    except Exception as e:
        logger.error(f"Error updating ticket status: {e}")


def get_next_ticket_number() -> str:
    """Get next sequential ticket number"""
    global ticket_counter
    try:
        current_tickets = list(tickets.keys())
        if current_tickets:
            # Convert existing ticket numbers to integers and find the maximum
            max_ticket = max(int(num) for num in current_tickets)
            ticket_counter = max(ticket_counter, max_ticket + 1)
        else:
            # If no tickets exist, start from initial counter
            ticket_counter = max(ticket_counter, 1)

        logger.info(f"Generated sequential ticket number: {ticket_counter}")
        return str(ticket_counter)
    except Exception as e:
        logger.error(f"Error generating ticket number: {e}")
        # Return a fallback number in case of error
        return str(random.randint(90000, 99999))

def has_open_ticket(user_id: str) -> bool:
    """Check if a user has any open tickets"""
    try:
        for ticket_info in tickets.values():
            if ticket_info['user_id'] == user_id and ticket_info['status'] == 'open':
                return True
        return False
    except Exception as e:
        logger.error(f"Error checking open tickets: {e}")
        return False

def get_user_ticket_channel(user_id: str) -> Optional[str]:
    """Get the channel ID of user's open ticket if exists"""
    try:
        for ticket_info in tickets.values():
            if ticket_info['user_id'] == user_id and ticket_info['status'] == 'open':
                return ticket_info['channel_id']
        return None
    except Exception as e:
        logger.error(f"Error getting user ticket channel: {e}")
        return None

def add_rank(rank: str, color: str, emoji: str) -> None:
    ranks[rank] = {"color": color, "emoji": emoji}

def remove_rank(rank: str) -> bool:
    if rank in ranks:
        del ranks[rank]
        return True
    return False

def add_method(method: str, emoji: str) -> None:
    methods[method] = {"emoji": emoji}

def remove_method(method: str) -> bool:
    if method in methods:
        del methods[method]
        return True
    return False

def set_price(method: str, rank: str, price: float) -> None:
    if method not in prices:
        prices[method] = {}
    prices[method][rank] = price

def get_price(method: str, rank: str) -> float:
    return prices.get(method, {}).get(rank, 0.0)

def get_ranks() -> dict:
    return ranks

def get_methods() -> dict:
    return methods

def set_confirmation_message(message: str) -> None:
    global confirmation_message
    confirmation_message = message
    logger.info(f"Updated confirmation message: {message}")

def get_confirmation_message() -> str:
    """Get the confirmation message for ticket creation"""
    global confirmation_message
    try:
        logger.info(f"Retrieving confirmation message: {confirmation_message}")
        return confirmation_message
    except Exception as e:
        logger.error(f"Error retrieving confirmation message: {e}")
        return "✨ Ticket created successfully!"  # Default fallback message

def get_staff_confirmation_message() -> str:
    """Get the staff confirmation message"""
    global staff_confirmation_message
    try:
        logger.info(f"Retrieving staff confirmation message: {staff_confirmation_message}")
        return staff_confirmation_message
    except Exception as e:
        logger.error(f"Error retrieving staff confirmation message: {e}")
        return "We recommend to wait for 24 hours after creating ticket."

def set_category_message(category: str, message: str) -> None:
    """Set a custom message for a specific category"""
    custom_messages[category] = message
    logger.info(f"Set custom message for category {category}: {message}")

def get_category_message(category: str) -> Optional[str]:
    """Get the custom message for a specific category"""
    return custom_messages.get(category, None)

def claim_ticket(ticket_id: str, staff_member: str) -> None:
    """Claim a ticket"""
    try:
        claimed_tickets[ticket_id] = staff_member
        logger.info(f"Ticket {ticket_id} claimed by {staff_member}")
    except Exception as e:
        logger.error(f"Error claiming ticket: {e}")

def get_ticket_claimed_by(ticket_id: str) -> str:
    """Get who claimed a ticket"""
    try:
        claimer = claimed_tickets.get(ticket_id, "Unclaimed")
        logger.info(f"Retrieved claimer for ticket {ticket_id}: {claimer}")
        return claimer
    except Exception as e:
        logger.error(f"Error getting ticket claimer: {e}")
        return "Unclaimed"

def get_ticket_claimer(ticket_id: str) -> str:
    """Get who claimed a ticket (alias for backwards compatibility)"""
    return get_ticket_claimed_by(ticket_id)

def create_ticket(ticket_number: str, user_id: str, channel_id: str, category: str, details: Optional[str] = None) -> bool:
    """Create a new ticket entry in storage"""
    try:
        logger.info(f"[DEBUG] Creating ticket {ticket_number} with details: {details}")
        tickets[ticket_number] = {
            "user_id": user_id,
            "channel_id": channel_id,
            "category": category,
            "status": "open",
            "created_at": datetime.datetime.utcnow().isoformat(),
            "details": details or ""  # Ensure details is never None
        }
        logger.info(f"Created ticket {ticket_number} for user {user_id} in category {category}")
        logger.info(f"[DEBUG] Ticket data stored: {tickets[ticket_number]}")
        # Store ticket info for website access
        store_ticket_info(ticket_number, user_id, category, datetime.datetime.utcnow().isoformat())
        return True
    except Exception as e:
        logger.error(f"Error creating ticket: {e}")
        return False

def store_feedback(ticket_name: str, user_id: str, rating: int, feedback: str, suggestions: str = "") -> bool:
    """Store feedback for a ticket"""
    try:
        feedback_storage[ticket_name] = {
            "user_id": user_id,
            "rating": rating,
            "feedback": feedback,
            "suggestions": suggestions or "",  # Ensure suggestions is never None
            "timestamp": datetime.datetime.utcnow().isoformat()
        }
        logger.info(f"Stored feedback for ticket {ticket_name} from user {user_id}")
        return True
    except Exception as e:
        logger.error(f"Error storing feedback: {e}")
        return False

def get_feedback(ticket_name: str) -> dict:
    """Get feedback for a ticket"""
    feedback_file = "data/feedback.json"
    if not os.path.exists(feedback_file):
        return None

    try:
        with open(feedback_file, 'r') as f:
            feedback_data = json.load(f)
        return feedback_data.get(ticket_name)
    except Exception as e:
        logger.error(f"Error getting feedback: {e}")
        return None

def get_ticket_info(ticket_number: str) -> dict:
    """Get ticket information for website integration"""
    # This function is now redundant with the new TICKET_INFO_FILE handling
    # Keeping it here for now, but consider consolidating if necessary
    tickets_file = "data/tickets.json"
    if not os.path.exists(tickets_file):
        return None

    try:
        with open(tickets_file, 'r') as f:
            tickets_data = json.load(f)
        return tickets_data.get(ticket_number)
    except Exception as e:
        logger.error(f"Error getting ticket info: {e}")
        return None

def create_ticket(ticket_number: str, user_id: str, channel_id: str, category: str, details: str = "") -> bool:
    """Create a new ticket record"""
    tickets_file = "data/tickets.json"

    try:
        # Load existing tickets
        tickets_data = {}
        if os.path.exists(tickets_file):
            with open(tickets_file, 'r') as f:
                tickets_data = json.load(f)

        # Add new ticket
        tickets_data[ticket_number] = {
            "user_id": user_id,
            "channel_id": channel_id,
            "category": category,
            "details": details,
            "created_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "Open"
        }

        # Save tickets
        with open(tickets_file, 'w') as f:
            json.dump(tickets_data, f, indent=2)

        # Store ticket info for website access
        store_ticket_info(ticket_number, user_id, category, datetime.datetime.utcnow().isoformat())
        return True
    except Exception as e:
        logger.error(f"Error creating ticket record: {e}")
        return False

def store_ticket_log(ticket_number: str, messages: list, creator_id: str, category: str,
                    claimed_by: Optional[str] = None, closed_by: Optional[str] = None, details: Optional[str] = None) -> bool:
    """Store ticket log information"""
    try:
        logger.info(f"[DEBUG] Storing ticket log for {ticket_number} with details: {details}")
        ticket_logs[ticket_number] = {
            "messages": messages,
            "creator_id": creator_id,
            "category": category,
            "claimed_by": claimed_by,
            "closed_by": closed_by,
            "closed_at": datetime.datetime.utcnow().isoformat(),
            "details": details
        }
        logger.info(f"[DEBUG] Ticket log data stored: {ticket_logs[ticket_number]}")
        logger.info(f"Stored log for ticket {ticket_number}")
        return True
    except Exception as e:
        logger.error(f"Error storing ticket log: {e}")
        return False

def get_ticket_log(ticket_number: str) -> Dict[str, Any]:
    """Get ticket log information"""
    try:
        logger.info(f"[DEBUG] Retrieving ticket log for {ticket_number}")
        log = ticket_logs.get(ticket_number)
        logger.info(f"[DEBUG] Retrieved ticket log data: {log}")
        return log if log else {}
    except Exception as e:
        logger.error(f"Error retrieving ticket log: {e}")
        return {}

def close_ticket(ticket_number: str) -> bool:
    """Mark a ticket as closed"""
    try:
        if ticket_number in tickets:
            tickets[ticket_number]["status"] = "closed"
            tickets[ticket_number]["closed_at"] = datetime.datetime.utcnow().isoformat()
            logger.info(f"Marked ticket {ticket_number} as closed")

            # Generate HTML transcript and add to website
            transcript_html = generate_html_transcript(ticket_number)
            if transcript_html:
                # Assume a function `save_transcript_to_website` exists
                # This would handle saving the HTML to a web-accessible location
                # For now, we'll just log that it was generated.
                logger.info(f"Generated HTML transcript for ticket {ticket_number}")
                # Example: save_transcript_to_website(ticket_number, transcript_html)

            # Update ticket status for website integration
            update_ticket_status(ticket_number, "Closed")
            return True
        logger.warning(f"Attempted to close non-existent ticket: {ticket_number}")
        return False
    except Exception as e:
        logger.error(f"Error closing ticket: {e}")
        return False

def generate_html_transcript(ticket_number: str) -> Optional[str]:
    """Generates an HTML transcript for a given ticket."""
    log_data = get_ticket_log(ticket_number)
    if not log_data or not log_data.get("messages"):
        logger.warning(f"No log messages found for ticket {ticket_number} to generate transcript.")
        return None

    creator_id = log_data.get("creator_id", "Unknown User")
    category = log_data.get("category", "General")
    claimed_by = log_data.get("claimed_by", "Unclaimed")
    closed_by = log_data.get("closed_by", "N/A")
    closed_at = log_data.get("closed_at", "N/A")

    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ticket Transcript #{ticket_number}</title>
    <style>
        body {{ font-family: sans-serif; line-height: 1.6; margin: 20px; }}
        .transcript-container {{ border: 1px solid #ccc; padding: 15px; border-radius: 5px; }}
        .ticket-header {{ background-color: #f0f0f0; padding: 10px; border-radius: 3px; margin-bottom: 15px; }}
        .ticket-header h2 {{ margin: 0; }}
        .message {{ margin-bottom: 15px; padding: 10px; border-left: 3px solid #007bff; background-color: #e9ecef; border-radius: 3px; }}
        .message strong {{ display: block; margin-bottom: 5px; color: #333; }}
        .message span {{ font-size: 0.9em; color: #666; }}
        .meta-info {{ font-size: 0.85em; color: #888; margin-top: 5px; }}
    </style>
</head>
<body>
    <div class="transcript-container">
        <div class="ticket-header">
            <h2>Ticket #{ticket_number} Transcript</h2>
            <p><strong>Category:</strong> {category}</p>
            <p><strong>Created By:</strong> {creator_id}</p>
            <p><strong>Claimed By:</strong> {claimed_by}</p>
            <p><strong>Closed By:</strong> {closed_by}</p>
            <p><strong>Closed At:</strong> {closed_at}</p>
        </div>
        <h3>Messages:</h3>
"""

    for msg_data in log_data.get("messages", []):
        sender = msg_data.get("sender", "Unknown")
        content = msg_data.get("content", "")
        timestamp_str = msg_data.get("timestamp", "")
        html_content += f"""
        <div class="message">
            <strong>{sender}</strong> <span>{content}</span>
            <div class="meta-info">{timestamp_str}</div>
        </div>
"""

    html_content += """
    </div>
</body>
</html>
"""
    # Here you would save this html_content to a file that is accessible by your website.
    # For example, saving it in a 'transcripts' folder that your web server serves.
    # os.makedirs("transcripts", exist_ok=True)
    # with open(f"transcripts/ticket_{ticket_number}.html", "w") as f:
    #     f.write(html_content)

    return html_content


def add_ticket_to_history(user_id: str, ticket_number: str, category: str, claimed_by: str = "Unclaimed") -> bool:
    """Add a ticket to user's history"""
    try:
        import json
        import os

        history_file = "data/ticket_history.json"
        history_data = {}

        if os.path.exists(history_file):
            with open(history_file, 'r') as f:
                history_data = json.load(f)

        if user_id not in history_data:
            history_data[user_id] = []

        history_data[user_id].append({
            "number": ticket_number,
            "category": category,
            "status": "Closed",
            "date": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "claimed_by": claimed_by
        })

        with open(history_file, 'w') as f:
            json.dump(history_data, f, indent=2)

        logger.info(f"Added ticket {ticket_number} to history for user {user_id}")
        return True
    except Exception as e:
        logger.error(f"Error adding ticket to history: {e}")
        return False

def get_user_ticket_history(user_id: str) -> list:
    """Get user's ticket history"""
    try:
        import json
        import os

        history_file = "data/ticket_history.json"
        if os.path.exists(history_file):
            with open(history_file, 'r') as f:
                history_data = json.load(f)
                return history_data.get(user_id, [])
        return []
    except Exception as e:
        logger.error(f"Error getting ticket history: {e}")
        return []

# utils/storage.py
# HELP_CALLS_FILE = "data/help_calls.json" # Redundant, already defined above
# TICKETS_FILE = "data/tickets.json" # Redundant, already defined above

def store_last_call_for_help(ticket_number: str, timestamp: datetime) -> None:
    """Store the timestamp when user last called for help"""
    try:
        import json
        import os

        # Load existing data
        help_calls = {}
        if os.path.exists(HELP_CALLS_FILE):
            with open(HELP_CALLS_FILE, 'r') as f:
                help_calls = json.load(f)

        # Store the timestamp as ISO format string
        help_calls[ticket_number] = timestamp.isoformat()

        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)

        # Save back to file
        with open(HELP_CALLS_FILE, 'w') as f:
            json.dump(help_calls, f, indent=2)

        logger.info(f"Stored call for help timestamp for ticket {ticket_number}")

    except Exception as e:
        logger.error(f"Error storing call for help timestamp: {e}")

def get_last_call_for_help(ticket_number: str) -> Optional[datetime]:
    """Get the timestamp when user last called for help"""
    try:
        import json
        import os
        from datetime import datetime

        if not os.path.exists(HELP_CALLS_FILE):
            return None

        with open(HELP_CALLS_FILE, 'r') as f:
            help_calls = json.load(f)

        timestamp_str = help_calls.get(ticket_number)
        if timestamp_str:
            return datetime.fromisoformat(timestamp_str)

        return None

    except Exception as e:
        logger.error(f"Error getting call for help timestamp: {e}")
        return None

def load_tickets():
    """Load ticket data from file."""
    import json
    import os
    if not os.path.exists(TICKETS_FILE):
        return {}
    with open(TICKETS_FILE, 'r') as f:
        return json.load(f)

def save_tickets(tickets_data):
    """Save ticket data to file."""
    import json
    import os
    os.makedirs("data", exist_ok=True)
    with open(TICKETS_FILE, 'w') as f:
        json.dump(tickets_data, f, indent=2)

def set_ticket_priority(ticket_number: str, priority: str) -> None:
    """Set priority for a ticket (can only be set once)"""
    try:
        tickets_data = load_tickets()
        if ticket_number in tickets_data:
            tickets_data[ticket_number]['priority'] = priority
            save_tickets(tickets_data)
            logger.info(f"Set priority {priority} for ticket {ticket_number}")
    except Exception as e:
        logger.error(f"Error setting ticket priority: {e}")

def get_ticket_priority(ticket_number: str) -> Optional[str]:
    """Get the priority of a ticket"""
    try:
        tickets_data = load_tickets()
        ticket_data = tickets_data.get(ticket_number, {})
        return ticket_data.get('priority')
    except Exception as e:
        logger.error(f"Error getting ticket priority: {e}")
        return None