import tkinter as tk
from tkinter import ttk, scrolledtext
import json

class MainWindow(tk.Tk):
    def __init__(self, send_request_callback, save_history_callback, load_history_callback):
        super().__init__()
        self.title("Python Project - API Testing Tool")
        self.geometry("1000x700")
        
        # Callbacks from main.py
        self.send_request_callback = send_request_callback
        self.save_history_callback = save_history_callback
        self.load_history_callback = load_history_callback

        self.setup_ui()
        self.load_request_history()

    def setup_ui(self):
        # --- 1. Top Input Frame (URL, Method, Send Button) ---
        input_frame = ttk.Frame(self, padding="10")
        input_frame.pack(fill='x', pady=5)
        
        # URL Input
        ttk.Label(input_frame, text="URL:").pack(side='left', padx=(0, 5))
        self.url_var = tk.StringVar(value="https://jsonplaceholder.typicode.com/posts/1")
        self.url_entry = ttk.Entry(input_frame, textvariable=self.url_var)
        self.url_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))

        # Method Dropdown
        ttk.Label(input_frame, text="Method:").pack(side='left', padx=(0, 5))
        self.method_var = tk.StringVar(value='GET')
        methods = ['GET', 'POST', 'PUT', 'DELETE']
        self.method_dropdown = ttk.Combobox(input_frame, textvariable=self.method_var, values=methods, state='readonly', width=7)
        self.method_dropdown.pack(side='left', padx=(0, 10))
        
        # Send Button
        self.send_button = ttk.Button(input_frame, text="Send Request", command=self.handle_send_request)
        self.send_button.pack(side='left', padx=(0, 5))

        # Clear Button
        clear_button = ttk.Button(input_frame, text="Clear Fields", command=self.clear_fields)
        clear_button.pack(side='left')

        # --- 2. Request Details Tabs (Headers, Body) ---
        self.request_tabs = ttk.Notebook(self)
        self.request_tabs.pack(fill='x', padx=10, pady=5, expand=False)
        
        # Headers Tab
        headers_frame = ttk.Frame(self.request_tabs, padding="10")
        self.request_tabs.add(headers_frame, text='Headers (JSON Format)')
        self.headers_text = scrolledtext.ScrolledText(headers_frame, wrap=tk.WORD, height=8)
        self.headers_text.insert(tk.END, '{\n  "Content-Type": "application/json"\n}')
        self.headers_text.pack(fill='both', expand=True)

        # Body Tab
        body_frame = ttk.Frame(self.request_tabs, padding="10")
        self.request_tabs.add(body_frame, text='Body (JSON/Text)')
        self.body_text = scrolledtext.ScrolledText(body_frame, wrap=tk.WORD, height=8)
        self.body_text.insert(tk.END, '{\n  "title": "foo",\n  "body": "bar",\n  "userId": 1\n}')
        self.body_text.pack(fill='both', expand=True)

        # --- 3. Response Display Tabs ---
        response_tab_group = ttk.Notebook(self)
        response_tab_group.pack(fill='both', padx=10, pady=5, expand=True)
        
        # Status/Info Frame
        info_frame = ttk.Frame(response_tab_group, padding="10")
        response_tab_group.add(info_frame, text='Status & Info')
        
        self.status_label = ttk.Label(info_frame, text="Status: N/A", font=("Arial", 12, "bold"))
        self.status_label.pack(anchor='w', pady=(0, 5))
        
        self.time_label = ttk.Label(info_frame, text="Time: N/A")
        self.time_label.pack(anchor='w', pady=(0, 5))
        
        ttk.Label(info_frame, text="Response Headers:", font=("Arial", 10, "underline")).pack(anchor='w', pady=(5, 0))
        self.response_headers_text = scrolledtext.ScrolledText(info_frame, wrap=tk.WORD, height=5)
        self.response_headers_text.pack(fill='x', expand=False, pady=(0, 10))

        # Body Display Tab
        body_display_frame = ttk.Frame(response_tab_group, padding="10")
        response_tab_group.add(body_display_frame, text='Response Body')
        self.response_body_text = scrolledtext.ScrolledText(body_display_frame, wrap=tk.WORD)
        self.response_body_text.pack(fill='both', expand=True)
        
        # --- 4. History/Save Frame ---
        history_frame = ttk.Frame(self, padding="10")
        history_frame.pack(fill='x', pady=5)
        
        ttk.Label(history_frame, text="History:").pack(side='left', padx=(0, 5))
        self.history_listbox = tk.Listbox(history_frame, height=1, width=40)
        self.history_listbox.pack(side='left', fill='x', expand=True, padx=(0, 10))
        self.history_listbox.bind('<<ListboxSelect>>', self.load_selected_request)

        save_response_button = ttk.Button(history_frame, text="Export Response (.json)", command=self.export_response)
        save_response_button.pack(side='right')

    # --- Core Functions ---

    def clear_fields(self):
        """Clears all request input fields."""
        self.url_var.set("")
        self.method_var.set("GET")
        self.headers_text.delete(1.0, tk.END)
        self.body_text.delete(1.0, tk.END)
        self.response_headers_text.delete(1.0, tk.END)
        self.response_body_text.delete(1.0, tk.END)
        self.status_label.config(text="Status: N/A")
        self.time_label.config(text="Time: N/A")

    def export_response(self):
        """Exports the current response body to a JSON file."""
        from tkinter import filedialog
        
        response_body = self.response_body_text.get(1.0, tk.END).strip()
        if not response_body:
            return # Don't save if response is empty

        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt")],
            title="Export API Response"
        )
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(response_body)
            print(f"Response exported to: {file_path}")

    def load_request_history(self):
        """Loads history from the backend and populates the listbox."""
        self.history_listbox.delete(0, tk.END)
        self.history = self.load_history_callback()
        
        for i, req in enumerate(self.history):
            # Display format: [METHOD] URL...
            display_text = f"[{req['method']}] {req['url']}"
            self.history_listbox.insert(tk.END, display_text)

    def load_selected_request(self, event):
        """Loads the selected request from the history list into the input fields."""
        try:
            selected_index = self.history_listbox.curselection()[0]
            request = self.history[selected_index]
            
            self.url_var.set(request.get('url', ''))
            self.method_var.set(request.get('method', 'GET'))
            
            # Load Headers
            self.headers_text.delete(1.0, tk.END)
            headers_str = json.dumps(request.get('headers', {}), indent=2)
            self.headers_text.insert(tk.END, headers_str)
            
            # Load Body
            self.body_text.delete(1.0, tk.END)
            body = request.get('body', '')
            if isinstance(body, dict):
                body = json.dumps(body, indent=2)
            self.body_text.insert(tk.END, body)

        except IndexError:
            pass # Ignore if no item is selected

    def update_response_display(self, result):
        """Updates the status and response body fields."""
        response = result['response']
        
        # 1. Update Status & Time
        self.status_label.config(text=f"Status: {response['status_code']} - {response['reason']}")
        self.time_label.config(text=f"Time: {response['elapsed_time']:.3f} seconds")
        
        # 2. Update Response Headers
        self.response_headers_text.delete(1.0, tk.END)
        headers_str = "\n".join([f"{k}: {v}" for k, v in response['headers'].items()])
        self.response_headers_text.insert(tk.END, headers_str)

        # 3. Update Response Body
        self.response_body_text.delete(1.0, tk.END)
        try:
            # Try to pretty print JSON response
            pretty_json = json.dumps(response['body'], indent=4)
            self.response_body_text.insert(tk.END, pretty_json)
        except (TypeError, json.JSONDecodeError):
            # Fallback for plain text/HTML
            self.response_body_text.insert(tk.END, response['body'])
        
        # 4. Save to History (if successful)
        if response['status_code'] and response['status_code'] < 400:
            self.save_history_callback(result['request'])
            self.load_request_history() # Reload listbox


    def handle_send_request(self):
        """Gathers request data and calls the backend request function."""
        url = self.url_var.get()
        method = self.method_var.get()
        
        # Parse Headers
        headers = {}
        try:
            headers_str = self.headers_text.get(1.0, tk.END).strip()
            if headers_str:
                headers = json.loads(headers_str)
        except json.JSONDecodeError:
            self.status_label.config(text="Error: Invalid Headers JSON")
            return

        # Parse Body
        body = self.body_text.get(1.0, tk.END).strip()
        
        # Call the backend (main.py) to execute the request
        request_data = {
            'url': url,
            'method': method,
            'headers': headers,
            'body': body
        }
        
        # Call the function in main.py
        response_result = self.send_request_callback(request_data)

        # Update the UI with the result
        self.update_response_display(response_result)

if __name__ == '__main__':
    # Simple dummy functions for testing the UI component alone
    def dummy_send(req):
        print(f"Simulating request: {req}")
        return {
            'request': req,
            'response': {
                'status_code': 200,
                'reason': 'OK',
                'elapsed_time': 0.12345,
                'headers': {'Content-Type': 'application/json', 'Server': 'dummy'},
                'body': {'message': 'Hello from Dummy API', 'time': 'now'}
            }
        }
    def dummy_save(req):
        print(f"Simulating save: {req['url']}")
    def dummy_load():
        return [
            {'url': 'https://example.com/api/v1', 'method': 'GET', 'headers': {}, 'body': ''}
        ]

    app = MainWindow(dummy_send, dummy_save, dummy_load)
    app.mainloop()