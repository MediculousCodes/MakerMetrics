import tkinter as tk
from tkinter import messagebox
import gspread
import os

# --- CONFIGURATION ---
# The name of your credentials JSON file.
# MUST be in the same folder as this script.
CREDS_FILE = 'credentials.json'

# The name of the Google Sheet you shared.
# The script will open this sheet by its name.
SHEET_NAME = 'MakerMetrics' 
# ---------------------

class DataEntryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MakerMetrics")
        self.root.geometry("400x250") # Set a nice default size

        # Initialize the gspread client
        self.sheet = self.setup_google_sheets()
        if not self.sheet:
            root.destroy() # Close the app if setup failed
            return

        # --- Create GUI Elements ---
        # Use a grid layout for a clean form
        self.frame = tk.Frame(root, padx=15, pady=15)
        self.frame.pack(expand=True)

        # 1. User Name
        tk.Label(self.frame, text="Your Name:", font=("Inter", 11)).grid(row=0, column=0, sticky="w", pady=5)
        self.name_entry = tk.Entry(self.frame, width=30, font=("Inter", 11))
        self.name_entry.grid(row=0, column=1, padx=10)

        # 2. Item Used
        tk.Label(self.frame, text="Item Used:", font=("Inter", 11)).grid(row=1, column=0, sticky="w", pady=5)
        self.item_entry = tk.Entry(self.frame, width=30, font=("Inter", 11))
        self.item_entry.grid(row=1, column=1, padx=10)

        # 3. Project Name
        tk.Label(self.frame, text="Project Name:", font=("Inter", 11)).grid(row=2, column=0, sticky="w", pady=5)
        self.project_entry = tk.Entry(self.frame, width=30, font=("Inter", 11))
        self.project_entry.grid(row=2, column=1, padx=10)

        # 4. Quantity/Time (as a string)
        tk.Label(self.frame, text="Quantity / Time (hrs):", font=("Inter", 11)).grid(row=3, column=0, sticky="w", pady=5)
        self.quantity_entry = tk.Entry(self.frame, width=30, font=("Inter", 11))
        self.quantity_entry.grid(row=3, column=1, padx=10)

        # Submit Button
        self.submit_button = tk.Button(
            self.frame, 
            text="Submit Data", 
            command=self.submit_data,
            font=("Inter", 12, "bold"),
            bg="#4CAF50", # Green
            fg="white",
            relief="raised",
            pady=5,
            padx=10
        )
        self.submit_button.grid(row=4, columnspan=2, pady=20)

        # Set focus to the first entry field
        self.name_entry.focus_set()

    def setup_google_sheets(self):
        """Authenticates with Google Sheets and returns the first worksheet."""
        if not os.path.exists(CREDS_FILE):
            messagebox.showerror("Error", f"Credentials file not found: {CREDS_FILE}\n\nPlease follow setup instructions.")
            return None
            
        try:
            # Authenticate using the service account
            gc = gspread.service_account(filename=CREDS_FILE)
            
            # Open the Google Sheet by name
            sh = gc.open(SHEET_NAME)
            
            # Return the first worksheet
            return sh.sheet1 
        except gspread.exceptions.SpreadsheetNotFound:
            messagebox.showerror("Error", f"Spreadsheet '{SHEET_NAME}' not found.\n\n- Did you spell it correctly?\n- Did you share it with the service account's email?")
            return None
        except gspread.exceptions.APIError as e:
            messagebox.showerror("Google API Error", f"An error occurred: {e}\n\n- Is the Google Sheets API enabled in your project?\n- Is the Google Drive API enabled?")
            return None
        except Exception as e:
            messagebox.showerror("An Unexpected Error Occurred", f"Error: {e}")
            return None

    def submit_data(self):
        """Collects data from entry fields and appends it to the Google Sheet."""
        
        # Get data from fields
        name = self.name_entry.get()
        item = self.item_entry.get()
        project = self.project_entry.get()
        quantity = self.quantity_entry.get()

        # Simple validation
        if not name or not item:
            messagebox.showwarning("Missing Data", "Please fill in at least 'Your Name' and 'Item Used'.")
            return

        # The data to be added as a new row
        # Note: The order must match your sheet's columns!
        row_data = [name, item, project, quantity]

        try:
            # Disable button to prevent double-click
            self.submit_button.config(text="Submitting...", state="disabled")
            self.root.update_idletasks() # Force UI update

            # Append the new row to the worksheet
            self.sheet.append_row(row_data)
            
            # Show success message
            messagebox.showinfo("Success", "Data has been added to the Google Sheet!")
            
            # Clear the entry fields for the next submission
            self.clear_fields()

        except gspread.exceptions.APIError as e:
            messagebox.showerror("Google API Error", f"An error occurred while writing: {e}\n\nPlease check your permissions and try again.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")
        finally:
            # Re-enable the button
            self.submit_button.config(text="Submit Data", state="normal")

    def clear_fields(self):
        """Clears all text entry boxes."""
        self.name_entry.delete(0, tk.END)
        self.item_entry.delete(0, tk.END)
        self.project_entry.delete(0, tk.END)
        self.quantity_entry.delete(0, tk.END)
        
        # Set focus back to the first field
        self.name_entry.focus_set()

# --- Main execution ---
if __name__ == "__main__":
    root = tk.Tk()
    app = DataEntryApp(root)
    root.mainloop()