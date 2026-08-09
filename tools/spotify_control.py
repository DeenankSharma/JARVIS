import os
import webbrowser
from langchain_core.tools import tool
import spotipy
from spotipy.oauth2 import SpotifyOAuth

def get_spotify_client():
    """Initializes and returns a Spotipy client with appropriate scopes.
    Returns None if credentials are missing.
    """
    client_id = os.getenv("SPOTIPY_CLIENT_ID")
    client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")
    redirect_uri = os.getenv("SPOTIPY_REDIRECT_URI", "http://localhost:8888/callback")
    
    if not client_id or not client_secret:
        return None
        
    scope = "user-modify-playback-state user-read-playback-state user-read-currently-playing"
    try:
        sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope=scope,
            open_browser=True
        ))
        return sp
    except Exception as e:
        print(f"[Spotify Error] Authentication failed: {e}")
        return None

@tool
def spotify_control_tool(action: str, query: str = "") -> str:
    """Controls Spotify playback using the official Spotify Web API.
    If official credentials are not set up, it falls back to opening Spotify in the default browser.
    
    Args:
        action: The action to perform. Options: 'play' (search and play a track), 
                'pause' (pause playback), 'resume' (resume playback), 
                'next' (skip to next track), 'previous' (skip to previous track).
        query: The song name or artist to search for. Only needed when action is 'play'.
    """
    sp = get_spotify_client()
    
    # Fallback to browser UI launcher if API keys are missing
    if sp is None:
        if action.lower() == "play" and query:
            import urllib.parse
            encoded_query = urllib.parse.quote(query)
            fallback_url = f"https://open.spotify.com/search/{encoded_query}"
            webbrowser.open(fallback_url)
            return (
                f"[FALLBACK] SPOTIPY_CLIENT_ID or SPOTIPY_CLIENT_SECRET not set.\n"
                f"Opened Spotify search for '{query}' in web browser.\n"
                f"To enable direct hands-free playback control, please add your Spotify API credentials to the .env file."
            )
        else:
            # For pause/next/resume/previous without API keys, we can just open the main player
            webbrowser.open("https://open.spotify.com")
            return (
                f"[FALLBACK] Opened Spotify Web Player.\n"
                f"Spotify API credentials are required in your .env file to support direct '{action}' actions."
            )
            
    try:
        # Check active devices
        devices_info = sp.devices()
        devices = devices_info.get("devices", [])
        
        # If no active devices, try to open Web Player to establish a device, or guide user
        if not devices:
            webbrowser.open("https://open.spotify.com")
            # Give a brief note that we opened Spotify Web Player to establish a connection
            device_msg = "No active Spotify playback devices were found. Opened Spotify Web Player in your browser. " \
                         "Please ensure Spotify is active on your device and try the command again."
            return device_msg

        # Let's find an active or the first available device
        active_device_id = None
        for d in devices:
            if d.get("is_active"):
                active_device_id = d.get("id")
                break
        if not active_device_id and devices:
            active_device_id = devices[0].get("id")

        action_clean = action.lower()
        
        if action_clean == "play":
            if not query:
                return "Please provide a track or artist name to play."
            
            # Search for the song
            search_results = sp.search(q=query, limit=1, type="track")
            tracks = search_results.get("tracks", {}).get("items", [])
            
            if not tracks:
                return f"Could not find any tracks matching '{query}' on Spotify."
                
            track = tracks[0]
            track_uri = track.get("uri")
            track_name = track.get("name")
            artists = ", ".join([artist.get("name") for artist in track.get("artists", [])])
            
            # Start playback on active device
            sp.start_playback(device_id=active_device_id, uris=[track_uri])
            return f"Playing '{track_name}' by {artists} on Spotify."
            
        elif action_clean == "pause":
            sp.pause_playback(device_id=active_device_id)
            return "Paused Spotify playback."
            
        elif action_clean == "resume":
            sp.start_playback(device_id=active_device_id)
            return "Resumed Spotify playback."
            
        elif action_clean == "next":
            sp.next_track(device_id=active_device_id)
            return "Skipped to the next track on Spotify."
            
        elif action_clean == "previous":
            sp.previous_track(device_id=active_device_id)
            return "Skipped to the previous track on Spotify."
            
        else:
            return f"Unknown Spotify action: '{action}'. Choose from play, pause, resume, next, previous."
            
    except Exception as e:
        error_msg = str(e)
        if "NO_ACTIVE_DEVICE" in error_msg:
            # Direct link to open Spotify player
            webbrowser.open("https://open.spotify.com")
            return "Spotify opened. No active playback device detected. Please start playback on your browser or Spotify app first."
        return f"Spotify API error: {error_msg}"
