import json
import os
import requests
import time

from ui.main_window import MainWindow

# --- Configuration ---
HISTORY_FILE = 'data/history.json'
MAX_HISTORY_ITEMS = 10

def load_history():
    """Loads request history from the JSON file."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []

def save_history(request_data):
    """Saves a new request to history, keeping only the most recent N items."""
    history = load_history()
    
    # Check for duplicates before adding
    is_duplicate = any(
        r['url'] == request_data['url'] and 
        r['method'] == request_data['method'] and 
        r.get('body', '') == request_data.get('body', '')
        for r in history
    )
    
    if not is_duplicate:
        # Add the new request to the top of the list
        history.insert(0, request_data)
        
        # Truncate the history list
        if len(history) > MAX_HISTORY_ITEMS:
            history = history[:MAX_HISTORY_ITEMS]
        
        try:
            with open(HISTORY_FILE, 'w') as f:
                json.dump(history, f, indent=2)
        except IOError as e:
            print(f"Error saving history: {e}")

def send_api_request(request_data):
    """
    Sends the API request using the Python 'requests' library.
    
    Args:
        request_data (dict): Contains 'url', 'method', 'headers', 'body'.
        
    Returns:
        dict: A dictionary containing the original request and the response details.
    """
    url = request_data['url']
    method = request_data['method'].upper()
    headers = request_data['headers']
    body = request_data['body']
    
    response_details = {
        'status_code': None,
        'reason': 'N/A',
        'elapsed_time': 0.0,
        'headers': {},
        'body': 'Request Failed: Check console for details.'
    }

    try:
        # Attempt to parse body as JSON if method is POST/PUT/DELETE
        json_body = None
        data_body = None
        if method in ['POST', 'PUT', 'DELETE'] and body:
            try:
                json_body = json.loads(body)
            except json.JSONDecodeError:
                # If it's not JSON, send it as raw data/text
                data_body = body

        start_time = time.time()
        
        if json_body:
            response = requests.request(method, url, headers=headers, json=json_body)
        else:
            response = requests.request(method, url, headers=headers, data=data_body or None)
            
        end_time = time.time()

        # Update response details
        response_details['status_code'] = response.status_code
        response_details['reason'] = response.reason
        response_details['elapsed_time'] = end_time - start_time
        response_details['headers'] = dict(response.headers)
        
        try:
            response_details['body'] = response.json()
        except requests.exceptions.JSONDecodeError:
            response_details['body'] = response.text

    except requests.exceptions.ConnectionError:
        response_details['reason'] = 'Connection Error'
        response_details['body'] = 'Could not connect to the host URL.'
    except requests.exceptions.Timeout:
        response_details['reason'] = 'Timeout Error'
        response_details['body'] = 'Request timed out.'
    except Exception as e:
        response_details['reason'] = 'Unexpected Error'
        response_details['body'] = f'An unexpected error occurred: {e}'
        print(f"Error executing request: {e}")

    # Return the result back to the UI
    return {
        'request': request_data,
        'response': response_details
    }


if __name__ == '__main__':
    # Initialize and run the Tkinter application
    app = MainWindow(
        send_request_callback=send_api_request,
        save_history_callback=save_history,
        load_history_callback=load_history
    )
    app.mainloop()