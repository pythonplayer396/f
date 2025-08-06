
from flask import Flask, render_template, request, redirect, url_for, session, abort, send_file
import requests
import os
import json
from datetime import datetime
import logging
from utils import storage

app = Flask(__name__)
app.secret_key = "2ec6e8492a9fad6ffc3da5603c70714d677c5732d3b4d12f74abf973a4cd6a6c"

# Discord OAuth2 settings
DISCORD_CLIENT_ID = "1401262869752057966"
DISCORD_CLIENT_SECRET = "KYXaugyy_9uNYA0DNetMi0oSP7jD0a6o"
# This will be dynamically set in the login route
DISCORD_API_ENDPOINT = 'https://discord.com/api/v10'

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    if 'user' not in session:
        return render_template('login.html')
    
    user = session['user']
    # Get user's transcripts
    transcripts = get_user_transcripts(user['id'])
    # Get categories from bot data
    categories = get_ticket_categories()
    
    return render_template('dashboard.html', user=user, transcripts=transcripts, categories=categories)

@app.route('/login')
def login():
    # Get current domain dynamically
    current_domain = request.headers.get('Host', 'localhost:5000')
    redirect_uri = f"https://{current_domain}/callback"
    
    # Properly encode the redirect URI
    from urllib.parse import quote
    encoded_redirect_uri = quote(redirect_uri, safe='')
    
    discord_login_url = (
        f"{DISCORD_API_ENDPOINT}/oauth2/authorize"
        f"?client_id={DISCORD_CLIENT_ID}"
        f"&redirect_uri={encoded_redirect_uri}"
        f"&response_type=code"
        f"&scope=identify"
    )
    
    logger.info(f"Redirecting to Discord OAuth with URI: {redirect_uri}")
    return redirect(discord_login_url)

@app.route('/callback')
def callback():
    code = request.args.get('code')
    error = request.args.get('error')
    
    if error:
        logger.error(f"Discord OAuth error: {error}")
        return f"OAuth Error: {error}", 400
    
    if not code:
        logger.error("No authorization code received")
        return "No authorization code received", 400
    
    # Exchange code for access token
    current_domain = request.headers.get('Host', 'localhost:5000')
    redirect_uri = f"https://{current_domain}/callback"
    
    data = {
        'client_id': DISCORD_CLIENT_ID,
        'client_secret': DISCORD_CLIENT_SECRET,
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': redirect_uri
    }
    
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    
    try:
        logger.info(f"Exchanging code for token with redirect_uri: {redirect_uri}")
        logger.info(f"Request data: client_id={DISCORD_CLIENT_ID}, redirect_uri={redirect_uri}")
        
        response = requests.post(f"{DISCORD_API_ENDPOINT}/oauth2/token", data=data, headers=headers)
        
        logger.info(f"Token response status: {response.status_code}")
        logger.info(f"Token response headers: {dict(response.headers)}")
        
        if response.status_code != 200:
            logger.error(f"Token exchange failed: {response.status_code} - {response.text}")
            try:
                error_json = response.json()
                logger.error(f"Error JSON: {error_json}")
            except:
                pass
            return f"Token exchange failed: Status {response.status_code} - {response.text}", 400
        
        token_data = response.json()
        logger.info("Successfully obtained access token")
        
        # Get user info
        user_headers = {'Authorization': f"Bearer {token_data['access_token']}"}
        user_response = requests.get(f"{DISCORD_API_ENDPOINT}/users/@me", headers=user_headers)
        
        if user_response.status_code != 200:
            logger.error(f"User info request failed: {user_response.status_code} - {user_response.text}")
            return f"Failed to get user info: {user_response.text}", 400
        
        user_data = user_response.json()
        logger.info(f"Successfully authenticated user: {user_data['username']}")
        
        # Store user in session
        session['user'] = {
            'id': user_data['id'],
            'username': user_data['username'],
            'discriminator': user_data.get('discriminator', '0'),
            'avatar': user_data['avatar']
        }
        
        return redirect(url_for('index'))
        
    except requests.RequestException as e:
        logger.error(f"OAuth request error: {e}")
        return f"OAuth request error: {str(e)}", 500
    except Exception as e:
        logger.error(f"Unexpected OAuth error: {e}")
        return f"Unexpected error: {str(e)}", 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/transcript/<ticket_number>')
def view_transcript(ticket_number):
    if 'user' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user']['id']
    
    # Check if user owns this transcript
    if not user_owns_transcript(user_id, ticket_number):
        abort(403)
    
    # Get transcript HTML content from database
    ticket_info = storage.get_ticket_info(ticket_number)
    if ticket_info and ticket_info.get('html_content'):
        logger.info(f"Serving transcript from database for ticket {ticket_number}")
        from flask import Response
        return Response(ticket_info['html_content'], mimetype='text/html')
    
    # Fallback to file system if not in database
    transcript_paths = [
        f"transcripts/html/{user_id}/ticket_{ticket_number}.html",
        f"static/transcripts/{user_id}/ticket_{ticket_number}.html"
    ]
    
    for transcript_path in transcript_paths:
        if os.path.exists(transcript_path):
            logger.info(f"Serving transcript from file: {transcript_path}")
            return send_file(transcript_path)
    
    logger.error(f"Transcript not found for ticket {ticket_number}, user {user_id}")
    abort(404)

def get_user_transcripts(user_id):
    """Get all transcripts for a specific user from database"""
    return storage.get_user_transcripts_from_db(user_id)

def get_ticket_categories():
    """Get available ticket categories"""
    return ['Dungeon Carry', 'Slayer Carry', 'General Support']

def user_owns_transcript(user_id, ticket_number):
    """Check if user owns the transcript"""
    ticket_info = storage.get_ticket_info(ticket_number)
    return ticket_info and ticket_info.get('user_id') == str(user_id)

@app.route('/static/transcripts/<user_id>/<filename>')
def serve_transcript(user_id, filename):
    """Serve transcript files directly"""
    if 'user' not in session:
        abort(403)
    
    # Only allow users to access their own transcripts
    if session['user']['id'] != user_id:
        abort(403)
    
    transcript_path = f"static/transcripts/{user_id}/{filename}"
    if os.path.exists(transcript_path):
        return send_file(transcript_path)
    else:
        abort(404)

if __name__ == '__main__':
    import socket
    
    # Find an available port starting from 5000
    port = 5000
    while True:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(('0.0.0.0', port))
            sock.close()
            break
        except OSError:
            port += 1
            if port > 5010:  # Prevent infinite loop
                port = 8080
                break
    
    print(f"Starting Flask app on port {port}")
    app.run(host='0.0.0.0', port=port, debug=True)



@app.route('/view-transcript/<ticket_number>')
def view_transcript_content(ticket_number):
    """Display transcript content directly in browser"""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user']['id']
    
    # Check if user owns this transcript
    if not user_owns_transcript(user_id, ticket_number):
        abort(403)
    
    # Get transcript from database
    ticket_info = storage.get_ticket_info(ticket_number)
    if ticket_info and ticket_info.get('html_content'):
        # Add a back button to return to dashboard
        html_content = ticket_info['html_content']
        # Replace the close button with a back to dashboard button
        html_content = html_content.replace(
            'href="javascript:window.close();"',
            f'href="{url_for("index")}"'
        ).replace(
            '← Close Transcript',
            '← Back to Dashboard'
        )
        
        from flask import Response
        return Response(html_content, mimetype='text/html')
    
    abort(404)

